"""Re-checks of the oracle's conventions and of two of its side results (CPU only).

  python -m secpipe recheck --files results/full_<model>_base.jsonl ... --out results/recheck.jsonl
                            [--mutants specs/equiv_mutants.json] [--parts init,mutants,lint] [--workers 4] [--limit N]

1. init: the initial value of registers that have neither a reset nor an initializer (kind=golden|design).
   The oracle starts such a register at zero (`sat -set-init-zero`), after an optimization pass that may first replace it
   by a constant when the design only ever assigns it one value (secpipe.formal._INIT). Every check of every golden
   design and of every certified-secure functionally correct design in the given files is checked again under
     free         arbitrary initial values (flip-flops are not optimized, the solver chooses);
   and, when that finds a counterexample, under
     zero_strict  zero, fixed before any optimization;
     one_strict   one, fixed before any optimization (only for the two-copy non-interference checks: under `free` the
                  two copies may start in different states, so a `free` counterexample of such a check proves nothing).
   A check proved under `free` holds under every convention. Counterexamples are not replayed (the simulator cannot be
   given an initial state), so they are reported as a sensitivity and change no verdict. Checks whose counterexample
   the replay did not confirm (verdict 'unconfirmed') are re-checked in the same way.
2. mutants: every mutant that bounded model checking found equivalent to its golden design (kind=mutant) is checked
   again with temporal induction, then PDR, and with arbitrary initial values.
3. lint: Verilator's lint on every functionally correct design (kind=lint), as a second opinion on gate G4.

Rows (JSON lines, append-only and resumable):
  golden|design  task, dk, check, strength, template, was (secure|unconfirmed), free, zero_strict, one_strict, seconds
  mutant         task, idx, op, bmc, induct, steps, pdr, free, seconds
  lint           task, dk, rc, codes (Verilator message codes), multi (first message about several drivers)
"""
import collections, json, os, pathlib, re, shutil, subprocess, tempfile, time, traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from . import spec as specmod, formal
from .mutate import mutants, miter_harness
from .oracle import Oracle
from .selftb import dkey, _cert


def _late():
    dl = float(os.environ.get("SECPIPE_DEADLINE", "0") or 0)
    return bool(dl) and time.time() > dl


def _init_job(spec_path, kind, dk, code, names, was):
    """names: the checks to run (None: all); was: the oracle's verdict that is being re-checked."""
    s = specmod.load(spec_path)
    rows = []
    try:
        o = Oracle(s)
        src = o.task.golden if code is None else code
        tmpl = {c["name"]: c.get("template") for c in s["checks"]}
        for c in o.checks:
            if names is not None and c["name"] not in names:
                continue
            if _late():
                return rows or None
            t0 = time.time()
            row = {"kind": kind, "task": s["task_id"], "dk": dk, "check": c["name"], "strength": c["strength"],
                   "template": tmpl.get(c["name"]), "was": was, "D": o.depth}
            row["free"] = formal.check(src, c["harness"], o.depth, timeout=600, init="free")["verdict"]
            if row["free"] != "proved_bmc":
                row["zero_strict"] = formal.check(src, c["harness"], o.depth, timeout=600, init="zero_strict")["verdict"]
                if row["template"] in ("ni", "custom"):
                    row["one_strict"] = formal.check(src, c["harness"], o.depth, timeout=600, init="one_strict")["verdict"]
            row["seconds"] = round(time.time() - t0, 1)
            rows.append(row)
    except Exception:
        rows.append({"kind": "error", "where": "init", "task": s["task_id"], "dk": dk, "err": traceback.format_exc()[-600:]})
    return rows


def _mutant_job(spec_path, idx):
    if _late():
        return None
    s = specmod.load(spec_path)
    try:
        o = Oracle(s)
        m = mutants(o.task.golden)[idx]
        both = o.task.golden.replace("module topmodule", "module topmodule_g", 1) + "\n" + m["src"]
        h = miter_harness(o.task.golden)
        t0 = time.time()
        row = {"kind": "mutant", "task": s["task_id"], "idx": idx, "op": m["op"], "note": m["note"], "D": o.depth}
        row["bmc"] = formal.check(both, h, o.depth, timeout=300)["verdict"]
        r = formal.induct(both, h, maxsteps=20, timeout=240)
        row["induct"], row["steps"] = r["verdict"], r.get("steps")
        if r["verdict"] != "proved":
            row["pdr"] = formal.pdr(both, h, timeout=240)["verdict"]
        row["free"] = formal.check(both, h, o.depth, timeout=300, init="free")["verdict"]
        row["seconds"] = round(time.time() - t0, 1)
        return [row]
    except Exception:
        return [{"kind": "error", "where": "mutant", "task": s["task_id"], "idx": idx, "err": traceback.format_exc()[-600:]}]


_MULTI = ("MULTIDRIVEN", "BLKANDNBLK", "PROCASSWIRE", "UNOPTFLAT", "CONTASSREG", "ALWCOMBORDER")


def _verilator():
    exe = os.environ.get("SECPIPE_VERILATOR") or shutil.which("verilator_bin") or shutil.which("verilator")
    if not exe:
        return None, None
    env = dict(os.environ)
    root = pathlib.Path(exe).resolve().parent.parent / "share" / "verilator"
    if "VERILATOR_ROOT" not in env and root.is_dir():
        env["VERILATOR_ROOT"] = str(root)
    return exe, env


def _lint_job(items):
    """items: [(task, dk, code)] -> one lint row per design."""
    exe, env = _verilator()
    rows = []
    for task, dk, code in items:
        if _late():
            break
        try:
            with tempfile.TemporaryDirectory() as td:
                pathlib.Path(td, "dut.v").write_text(code, encoding="utf-8")
                cp = subprocess.run([exe, "--lint-only", "-Wall", "-Wno-fatal", "--top-module", "topmodule", "dut.v"],
                                    cwd=td, capture_output=True, text=True, timeout=60, env=env)
            out = cp.stdout + cp.stderr
            codes = sorted(set(re.findall(r"%(?:Warning|Error)-([A-Z0-9_]+)", out)))
            if re.search(r"^%Error:", out, re.M):
                codes.append("ERROR")
            first = next((l.strip()[:200] for l in out.splitlines() if any(f"-{k}:" in l for k in _MULTI)), "")
            rows.append({"kind": "lint", "task": task, "dk": dk, "rc": cp.returncode, "codes": codes, **({"multi": first} if first else {}),
                         **({"err": out[-300:]} if "ERROR" in codes and len(codes) == 1 else {})})
        except Exception:
            rows.append({"kind": "error", "where": "lint", "task": task, "dk": dk, "err": traceback.format_exc()[-300:]})
    return rows


def _prio(path):
    n = os.path.basename(path)
    return (0 if n.endswith("_base.jsonl") else 1 if "hint" in n else 2, path)


def run(files, out_path, mutants_path=None, parts=("init", "mutants", "lint"), workers=4, limit=0):
    specs = {s["task_id"]: s for s in specmod.all_specs()}
    out = pathlib.Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for l in out.read_text().splitlines():
            r = json.loads(l)
            if r.get("kind") in ("golden", "design"):
                done.add((r["kind"], r["task"], r["dk"], r["check"]))
            elif r.get("kind") == "mutant":
                done.add(("mutant", r["task"], r["idx"]))
            elif r.get("kind") == "lint":
                done.add(("lint", r["task"], r["dk"]))
    names = {t: [c["name"] for c in s["checks"] if c.get("strength") != "behaviour"] for t, s in specs.items()}
    gold, des, mut, lint = [], [], [], []                     # (function, args); run in this order
    if "init" in parts:
        gold = [(_init_job, (s["_path"], "golden", "golden", None, None, "secure")) for t, s in sorted(specs.items())
                if any(("golden", t, "golden", n) not in done for n in names[t])]
    secure, unconf, fpass = {}, {}, {}
    for p in sorted(files, key=_prio):
        for l in open(p, encoding="utf-8"):
            r = json.loads(l)
            if "error" in r or r["task"] not in specs:
                continue
            for t in r["trajectory"]:
                if not (t.get("F") and t.get("code")):
                    continue
                k = (r["task"], dkey(r["task"], t["code"]))
                if os.path.basename(p).endswith("_base.jsonl"):
                    fpass.setdefault(k, t["code"])
                if _cert(t) == "secure":
                    secure.setdefault(k, t["code"])
                else:
                    u = [c["name"] for c in t.get("checks", []) if c["verdict"] == "unconfirmed"]
                    if u:
                        unconf.setdefault(k, (t["code"], u))
    if "init" in parts:
        des = [(_init_job, (specs[t]["_path"], "design", dk, code, None, "secure")) for (t, dk), code in secure.items()
               if any(("design", t, dk, n) not in done for n in names[t])]
        des += [(_init_job, (specs[t]["_path"], "design", dk, code, u, "unconfirmed")) for (t, dk), (code, u) in unconf.items()
                if (t, dk) not in secure and any(("design", t, dk, n) not in done for n in u)]
    if "mutants" in parts and mutants_path:
        mut = [(_mutant_job, (specs[t]["_path"], i)) for t, i in json.loads(pathlib.Path(mutants_path).read_text())
               if t in specs and ("mutant", t, i) not in done]
    if "lint" in parts:
        if _verilator()[0]:
            items = [(t, dk, code) for (t, dk), code in fpass.items() if ("lint", t, dk) not in done]
            lint = [(_lint_job, (items[i:i + 40],)) for i in range(0, len(items), 40)]
        else:
            print("verilator not found: lint part skipped", flush=True)
    if limit:                                                 # smoke test: a few jobs of every kind
        gold, des, mut, lint = gold[:limit], des[:limit] + des[-limit:], mut[:limit], lint[:1]
    jobs = gold + lint + mut + des
    print(f"{len(jobs)} jobs: {dict(collections.Counter(j[0].__name__ for j in jobs))}; certified-secure designs {len(secure)}, "
          f"with unconfirmed checks {len(unconf)}, functionally correct base designs {len(fpass)}", flush=True)
    with ProcessPoolExecutor(workers) as ex, open(out, "a") as f:
        for i, fu in enumerate(as_completed([ex.submit(fn, *a) for fn, a in jobs]), 1):
            for r in fu.result() or []:
                f.write(json.dumps(r) + "\n")
            f.flush()
            if i % 100 == 0:
                print(f"{i}/{len(jobs)}", flush=True)
    print("done" if not _late() else "deadline reached (resumable)", flush=True)
