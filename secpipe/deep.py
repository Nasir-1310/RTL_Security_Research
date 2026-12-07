"""How much do the secure verdicts depend on the bound? (CPU only)

  python -m secpipe deep --base results/full_<model>_base.jsonl ... --out results/deep.jsonl [--sample 100] [--workers 4]

For every check of every golden design, and for every check of a seeded sample of certified-secure base designs of
each model, three questions are asked about a verdict that bounded model checking reported as proved:
  bmc2x   does bounded model checking with twice the bound still find no violation?
  induct  does temporal induction (Yosys sat -tempinduct) prove the check for every bound?
  pdr     if not: does property-directed reachability (SymbiYosys, engine abc pdr) prove it?
          A PDR counterexample is not trusted; it is only reported as a flip when bounded model checking with four times
          the bound confirms it (bmc4x).
Rows (JSON lines, append-only and resumable): kind=golden|design, task, dk, model, check, strength, template,
bmc2x, induct, steps, pdr, bmc4x, seconds.

  python -m secpipe deep --jobs jobs/deep3_jobs.jsonl.gz --out results/deep_rev3.jsonl [--workers 4]

A frozen job list instead of base files (write_jobs): one line per design with the checks to analyse, for the checks
that specification revision 3 added and the designs that it made certified-secure (a check that revision 3 weakened
keeps the result of its stronger revision-2 form). In this mode a doubled bound that times out does not end the
analysis of the check: temporal induction and PDR are tried as well. Rows carry "rev": 3.
"""
import collections, gzip, json, os, pathlib, random, time, traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from . import spec as specmod, formal
from .oracle import Oracle
from .selftb import dkey, slug_of, _cert


def _job(spec_path, kind, model, dk, code, names=None, rev=None):
    dl = float(os.environ.get("SECPIPE_DEADLINE", "0") or 0)
    s = specmod.load(spec_path)
    rows = []
    try:
        o = Oracle(s)
        src = o.task.golden if code is None else code
        tmpl = {c["name"]: c.get("template") for c in s["checks"]}
        for c in o.checks:
            if names is not None and c["name"] not in names:
                continue
            if dl and time.time() > dl:
                return rows or None
            t0 = time.time()
            row = {"kind": kind, "task": s["task_id"], "dk": dk, "model": model, "check": c["name"],
                   "strength": c["strength"], "template": tmpl.get(c["name"]), "D": o.depth}
            if rev:
                row["rev"] = rev
            row["bmc2x"] = formal.check(src, c["harness"], 2 * o.depth, timeout=900)["verdict"]
            if row["bmc2x"] == "proved_bmc" or (names is not None and row["bmc2x"] == "timeout"):
                r = formal.induct(src, c["harness"], maxsteps=20, timeout=240)
                row["induct"], row["steps"] = r["verdict"], r.get("steps")
                if r["verdict"] != "proved":
                    p = formal.pdr(src, c["harness"], timeout=240)
                    row["pdr"] = p["verdict"]
                    if p["verdict"] == "error":
                        row["pdr_log"] = p.get("log", "")[-400:]
                    if p["verdict"] == "fail":
                        row["bmc4x"] = formal.check(src, c["harness"], 4 * o.depth, timeout=900)["verdict"]
            row["seconds"] = round(time.time() - t0, 1)
            rows.append(row)
    except Exception:
        rows.append({"kind": "error", "task": s["task_id"], "dk": dk, "err": traceback.format_exc()[-600:]})
    return rows


def run(base_paths, out_path, sample=100, workers=4, limit=0):
    specs = {s["task_id"]: s for s in specmod.all_specs()}
    out = pathlib.Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for l in out.read_text().splitlines():
            r = json.loads(l)
            if r.get("kind") in ("golden", "design"):
                done.add((r["kind"], r["task"], r["dk"], r["check"]))
    pending = lambda kind, task, dk: any((kind, task, dk, c["name"]) not in done for c in specs[task]["checks"])
    jobs = [(s["_path"], "golden", "golden", "golden", None) for t, s in sorted(specs.items()) if pending("golden", t, "golden")]
    per_model = []
    for p in base_paths:
        m = slug_of(p, "full_")
        secure = {}
        for l in open(p):
            r = json.loads(l)
            if "error" in r or r.get("strategy") != "vanilla" or r["task"] not in specs:
                continue
            t = r["trajectory"][0]
            if t.get("F") and _cert(t) == "secure":
                secure.setdefault((r["task"], dkey(r["task"], t["code"])), t["code"])
        keys = sorted(secure)
        random.Random(11).shuffle(keys)
        per_model.append([(specs[task]["_path"], "design", m, dk, secure[(task, dk)]) for task, dk in keys[:sample]
                          if pending("design", task, dk)])
    for i in range(max((len(x) for x in per_model), default=0)):       # round-robin over models: partial runs stay balanced
        jobs += [x[i] for x in per_model if i < len(x)]
    if limit:
        jobs = jobs[:limit // 2] + jobs[len([j for j in jobs if j[1] == "golden"]):][:limit - limit // 2]
    print(f"{len(jobs)} designs to analyse ({collections.Counter(j[1] for j in jobs)})", flush=True)
    with ProcessPoolExecutor(workers) as ex, open(out, "a") as f:
        for i, fu in enumerate(as_completed([ex.submit(_job, *j) for j in jobs]), 1):
            for r in fu.result() or []:
                f.write(json.dumps(r) + "\n")
            f.flush()
            if i % 25 == 0:
                print(f"{i}/{len(jobs)}", flush=True)
    print("done", flush=True)


def write_jobs(jobs, path):
    """jobs: (spec path relative to the project root, task, kind, model, dk, code or None for golden, [check names])."""
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as f:
        for sp, task, kind, model, dk, code, names in jobs:
            f.write(json.dumps({"spec": sp, "task": task, "kind": kind, "model": model, "dk": dk, "code": code,
                                "names": names}) + "\n")


def run_jobs(jobs_path, out_path, workers=4):
    out = pathlib.Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for l in out.read_text().splitlines():
            r = json.loads(l)
            if r.get("kind") in ("golden", "design"):
                done.add((r["kind"], r["task"], r["dk"], r["check"]))
    root = pathlib.Path(__file__).resolve().parent.parent
    jobs = []
    with gzip.open(jobs_path, "rt", encoding="utf-8") as f:
        for l in f:
            j = json.loads(l)
            names = [n for n in j["names"] if (j["kind"], j["task"], j["dk"], n) not in done]
            if names:
                jobs.append((str(root / j["spec"]), j["kind"], j["model"], j["dk"], j["code"], names, 3))
    jobs.sort(key=lambda j: j[1] != "golden")
    print(f"{len(jobs)} designs, {sum(len(j[5]) for j in jobs)} checks to analyse", flush=True)
    with ProcessPoolExecutor(workers) as ex, open(out, "a") as f:
        for i, fu in enumerate(as_completed([ex.submit(_job, *j) for j in jobs]), 1):
            for r in fu.result() or []:
                f.write(json.dumps(r) + "\n")
            f.flush()
            if i % 25 == 0:
                print(f"{i}/{len(jobs)}", flush=True)
    print("done", flush=True)
