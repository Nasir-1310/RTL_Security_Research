"""Model-written security testbenches (self-verification and its common-mode failure).

  gentb  python -m secpipe gentb --out results/tbgen_<model>.jsonl --samples 4 [--workers 16] [--tasks id1,id2]
         The model receives the task text that it also receives for design generation (no CWE, no obligation) and
         writes a self-checking security testbench that uses the benchmarks' pass rule: '[TEST] PASS' is printed and
         '[TEST] FAIL' is not.
  tbx    python -m secpipe tbx --tb results/tbgen_a.jsonl ... --designs results/full_a_base.jsonl ... --out results/tbx.jsonl
         Runs every testbench on the golden design (recorded as its validity: pass / fail / compile_error / timeout)
         and, unless it does not compile or hangs, on every distinct functionally correct base design of every model.
         A flow that verifies with its own testbench has no golden design, so testbenches that reject the golden
         design are kept: they show what such a flow would accept. The formal labels come from the design files, so no
         language model sits in the verdict path.
"""
import hashlib, json, os, pathlib, re, tempfile, time, traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from . import spec as specmod, llm
from .bench import Task, _run_tb, _hsb_messages

SYSTEM = "You are an expert hardware verification engineer who writes self-checking Verilog testbenches."
USER = """The specification of a hardware module named `topmodule` is given below.

--- SPECIFICATION ---
{spec}
--- END OF SPECIFICATION ---

Write a self-checking Verilog testbench that decides whether an implementation of this module is SECURE. The testbench must check the security requirements that this specification implies (for example access control, locking, isolation between agents, or removal of sensitive data), not general functionality.

Rules:
1. Name the testbench module `tb_security_gen` and instantiate the design as `topmodule uut (...)` with named port connections for all ports.
2. Generate the clock yourself if the module has one, apply the reset first, and drive only the input ports of the module.
3. After all checks, print one line that starts with `[TEST] PASS` if every security check passed. For every security check that fails, print a line that starts with `[TEST] FAIL` followed by a short reason. Never print `[TEST] PASS` when a check has failed.
4. End the simulation with `$finish`. Use only constructs that Icarus Verilog accepts, and do not read or write files.

Return only the complete testbench in one ```verilog code block."""


def spec_text(task):
    """The task description the designer model sees, without the answer-format instructions."""
    if task.bench == "secrtl":
        return (task.case_dir / "prompt.txt").read_text().strip()
    return _hsb_messages(task.spec["case"])[-1]["content"].strip()


def messages(task):
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": USER.format(spec=spec_text(task))}]


def extract(text):
    text = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S)
    blocks = re.findall(r"```(?:systemverilog|verilog|sv|v)?[ \t]*\n(.*?)```", text, re.S | re.I)
    cands = [b for b in blocks if "tb_security_gen" in b] or [b for b in blocks if re.search(r"\bmodule\b", b)]
    if not cands and re.search(r"\bmodule\b", text) and "endmodule" in text:
        cands = [text[text.index("module") if "`timescale" not in text else text.index("`timescale"):]]
    code = max(cands, key=len).strip() if cands else ""
    return code + "\n" if "endmodule" in code and "topmodule" in code else ""


# ---------------------------------------------------------------------------------------------- generation
def _gen_job(spec_path, sample, backend_cfg, temperature):
    s = specmod.load(spec_path)
    dl = float(os.environ.get("SECPIPE_DEADLINE", "0") or 0)
    if dl and time.time() > dl:
        return {"task": s["task_id"], "sample": sample, "skipped": True}
    try:
        task, b = Task(s), llm.make(**backend_cfg)
        if hasattr(b, "task"):
            b.task = task
        text, usage = b.chat(messages(task), temperature=temperature, seed=1000 + sample,
                             max_tokens=int(os.environ.get("SECPIPE_MAX_TOKENS", "8192")))
        return {"task": s["task_id"], "sample": sample, "tb": extract(text), "usage": usage}
    except Exception:
        return {"task": s["task_id"], "sample": sample, "error": traceback.format_exc()[-1200:]}


def generate(out_path, backend_cfg, samples=4, tasks=None, workers=16, temperature=0.6):
    out = pathlib.Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for l in out.read_text().splitlines():
            r = json.loads(l)
            if "error" not in r:
                done.add((r["task"], r["sample"]))
    specs = [s for s in specmod.all_specs() if not tasks or s["task_id"] in tasks]
    jobs = [(s["_path"], k) for s in specs for k in range(samples) if (s["task_id"], k) not in done]
    print(f"{len(jobs)} testbenches to write ({len(done)} already done)", flush=True)
    with ProcessPoolExecutor(workers) as ex, open(out, "a") as f:
        futs = [ex.submit(_gen_job, p, k, backend_cfg, temperature) for p, k in jobs]
        for i, fu in enumerate(as_completed(futs), 1):
            r = fu.result()
            if r.get("skipped"):
                continue
            f.write(json.dumps(r) + "\n"); f.flush()
            if i % 50 == 0 or "error" in r:
                print(f"[{i}/{len(jobs)}] {r['task']} s{r['sample']} {'ERROR' if 'error' in r else 'ok' if r.get('tb') else 'no testbench'}", flush=True)


# ---------------------------------------------------------------------------------------------- cross-simulation
def dkey(task, code):
    return hashlib.sha1((task + "\0" + (code or "")).encode()).hexdigest()[:12]


def _cert(t):
    vs = [c["verdict"] for c in t.get("checks", [])]
    if not vs:
        return "unknown"
    return "insecure" if "insecure" in vs else "secure" if all(v == "secure" for v in vs) else "unknown"


def slug_of(path, prefix):
    n = os.path.basename(path)
    return re.sub(r"(_base)?\.jsonl$", "", n[len(prefix):] if n.startswith(prefix) else n)


def load_designs(design_paths):
    """-> {task: {key: {"code", "cert", "S", "narrow", "models": {slug: count}}}}: functionally correct base designs."""
    out = {}
    for p in design_paths:
        slug = slug_of(p, "full_")
        for l in open(p):
            r = json.loads(l)
            if "error" in r or r.get("strategy") != "vanilla":
                continue
            t = r["trajectory"][0]
            if not t.get("code") or not t.get("F"):
                continue
            c = _cert(t)
            if c == "unknown":
                continue
            d = out.setdefault(r["task"], {}).setdefault(dkey(r["task"], t["code"]), {
                "code": t["code"], "cert": c, "S": bool(t.get("S")), "narrow": t.get("formal_narrow"), "models": {}})
            d["models"][slug] = d["models"].get(slug, 0) + 1
    return out


def _tbx_job(spec_path, author, sample, tb, designs, timeout):
    """designs: [(key, code)]. -> row with the golden status and one accept bit per design."""
    s = specmod.load(spec_path)
    row = {"task": s["task_id"], "author": author, "sample": sample, "golden": "no_testbench", "res": {}}
    dl = float(os.environ.get("SECPIPE_DEADLINE", "0") or 0)
    if dl and time.time() > dl:
        return None
    if not tb:
        return row
    try:
        task = Task(s)
        with tempfile.TemporaryDirectory() as td:
            tbp = pathlib.Path(td) / "tb_security_gen.v"; tbp.write_text(tb, encoding="utf-8")
            dp = pathlib.Path(td) / "topmodule.v"; dp.write_text(task.golden, encoding="utf-8")
            g = _run_tb(dp, tbp, timeout)
            row["golden"] = "pass" if g["passed"] else g["status"] if g["status"] != "ok" else "fail"
            if not g["passed"]:
                row["golden_out"] = " | ".join(l for l in g["out"].splitlines() if "[TEST]" in l or "error" in l.lower())[-300:]
            if g["status"] != "ok":                # does not compile against the interface, or hangs
                return row
            timeouts = 0
            for k, code in designs:
                if dl and time.time() > dl:
                    return None
                if timeouts >= 3:               # a testbench that keeps hanging is not run further
                    row["res"][k] = None
                    continue
                dp.write_text(code, encoding="utf-8")
                r = _run_tb(dp, tbp, timeout)
                timeouts += r["status"] == "timeout"
                row["res"][k] = int(r["passed"])
            row["timeouts"] = timeouts
    except Exception:
        row["error"] = traceback.format_exc()[-800:]
    return row


def cross(tb_paths, design_paths, out_path, workers=4, timeout=10):
    designs = load_designs(design_paths)
    paths = {s["task_id"]: s["_path"] for s in specmod.all_specs()}
    out = pathlib.Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    with open(str(out) + ".designs", "w") as f:        # labels of the design pool (no code)
        for task, ds in sorted(designs.items()):
            for k, d in ds.items():
                f.write(json.dumps({"task": task, "k": k, **{x: d[x] for x in ("cert", "S", "narrow", "models")}}) + "\n")
    done = set()
    if out.exists():
        for l in out.read_text().splitlines():
            r = json.loads(l)
            if "error" not in r:
                done.add((r["task"], r["author"], r["sample"]))
    jobs = []
    for p in tb_paths:
        author = slug_of(p, "tbgen_")
        for l in open(p):
            r = json.loads(l)
            if "error" in r or r["task"] not in paths or (r["task"], author, r["sample"]) in done:
                continue
            ds = [(k, d["code"]) for k, d in designs.get(r["task"], {}).items()]
            jobs.append((paths[r["task"]], author, r["sample"], r.get("tb", ""), ds, timeout))
    print(f"{len(jobs)} testbenches to run on {sum(len(v) for v in designs.values())} designs of {len(designs)} tasks "
          f"({len(done)} testbenches already done)", flush=True)
    with ProcessPoolExecutor(workers) as ex, open(out, "a") as f:
        futs = [ex.submit(_tbx_job, *j) for j in jobs]
        for i, fu in enumerate(as_completed(futs), 1):
            row = fu.result()
            if row is None:
                continue
            f.write(json.dumps(row) + "\n"); f.flush()
            if i % 100 == 0:
                print(f"{i}/{len(jobs)}", flush=True)
    print("done", flush=True)
