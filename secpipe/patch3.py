"""Patch evaluation for specification revision 3 (CPU only; append-only and resumable).

  python -m secpipe patch3 --files <full_*.jsonl ...> --out results/rev3_checks.jsonl [--workers 4] [--shard i/n]
  python -m secpipe patch3 --files jobs/rev3_jobs.jsonl.gz --out ...     # a frozen job list (patch3.write_jobs)

Every design in the result files already has revision-2 verdicts for every check. Revision 3 (secpipe/revise3.py,
specs/rev3_changes.json) weakens checks (a weakened check holds wherever its revision-2 form holds: it is checked in
fewer cycles, under more assumptions or with a later observation start), adds checks and drops checks. So a weakened
check is re-run only on designs whose revision-2 verdict of that check is not secure or vacuous, an added check is run
on every design that has verdicts (synthesis gate G4 passed), and every other verdict carries over unchanged. Only
functionally correct designs are evaluated, because every analysis conditions on F; a revision-2 tool error carries
over (it comes from the design, e.g. a module that is not named topmodule).
Rows: {"task", "dk", "check", "strength", "family", "verdict", "how": "rerun"|"added", "seconds"}; error rows are retried
by the next run. analysis/panel.py applies the rows on top of the revision-2 records.

The jobs of one design are evaluated together (one Oracle.evaluate call restricted to the selected checks, without
testbenches and without gate G4, which the design has already passed). --shard i/n keeps the designs whose key falls in
shard i of n, so several CPU kernels can share the work.
"""
import json, os, pathlib, time, traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from . import spec as specmod
from .selftb import dkey

CARRY = ("secure", "vacuous")


def changes():
    return json.loads((specmod.SPECS / "rev3_changes.json").read_text())


def jobs(files, shard=None):
    """{(task, dk): (spec_path, code, {check: how})} for every design of the files that needs a revision-3 run."""
    specs = {s["task_id"]: s for s in specmod.all_specs()}
    ch = changes()
    out = {}
    for p in files:
        for l in open(p, encoding="utf-8"):
            r = json.loads(l)
            if "error" in r or r.get("task") not in ch or specs[r["task"]].get("rev") != 3:
                continue
            spec, cw = specs[r["task"]], ch[r["task"]]
            live = {c["name"] for c in spec["checks"] if c.get("strength") != "behaviour"}
            for t in r.get("trajectory", []):
                # only functionally correct designs (every analysis conditions on F); a design whose every revision-2
                # check ended in a tool error (e.g. no module named topmodule) would end in the same error again
                if not t.get("code") or not t.get("checks") or t.get("synth") is False or not t.get("F"):
                    continue
                v2 = {c["name"]: c["verdict"] for c in t["checks"]}
                if all(v == "error" for v in v2.values()):
                    continue
                k = (r["task"], dkey(r["task"], t["code"]))
                if shard and int(k[1], 16) % shard[1] != shard[0]:
                    continue
                need = {}
                for n, how in cw.items():
                    if n not in live:
                        continue
                    if how == "added" or (how == "weaker" and v2.get(n) not in CARRY + ("error",)):
                        need[n] = "added" if how == "added" else "rerun"
                if need:
                    prev = out.get(k)
                    out[k] = (spec["_path"], t["code"], {**(prev[2] if prev else {}), **need})
    return out


LAG_TEMPLATES = ("deny_unchanged", "integrity", "next_implies", "always")


def lag_jobs(files, n_rejected=2000, seed=2026):
    """Latency sensitivity (the reviewer's suggestion): the latency-tolerant variant (secpipe.spec, lag) of every
    next-cycle check that a functionally correct design violated under revision 2, and of the next-cycle checks that
    revision 3 adds, on every design the benchmark testbenches accept and on a seeded random sample of the others.
    -> (jobs, accepted designs, rejected designs before sampling)"""
    import random
    specs = {s["task_id"]: s for s in specmod.all_specs()}
    ch = changes()
    tpl = {(t, c["name"]): c["template"] for t, s in specs.items() for c in s["checks"] if c.get("strength") != "behaviour"}
    acc, rej = {}, {}
    for p in files:
        for l in open(p, encoding="utf-8"):
            r = json.loads(l)
            if "error" in r or r.get("task") not in specs:
                continue
            for t in r.get("trajectory", []):
                if not t.get("code") or not t.get("checks") or t.get("synth") is False or not t.get("F"):
                    continue
                need = {c["name"] for c in t["checks"] if c["verdict"] in ("insecure", "unconfirmed")
                        and tpl.get((r["task"], c["name"])) in LAG_TEMPLATES}
                need |= {n for n, h in ch.get(r["task"], {}).items() if h == "added" and tpl.get((r["task"], n)) in LAG_TEMPLATES}
                if not need:
                    continue
                k = (r["task"], dkey(r["task"], t["code"]))
                d = acc if t.get("S") else rej
                d.setdefault(k, (specs[r["task"]]["_path"], t["code"], {}))[2].update({n: "lag" for n in need})
    rej = {k: v for k, v in rej.items() if k not in acc}
    keep = sorted(rej)
    random.Random(seed).shuffle(keep)
    return {**acc, **{k: rej[k] for k in keep[:n_rejected]}}, len(acc), len(rej)


def write_jobs(files, path, todo=None, lag=0):
    """Freeze the job list (with the design code) into a gzipped JSON-lines file, so a remote kernel needs no inputs."""
    import gzip
    todo = jobs(files) if todo is None else todo
    with gzip.open(path, "wt", encoding="utf-8") as f:
        for (task, dk), (sp, code, need) in sorted(todo.items()):
            f.write(json.dumps({"task": task, "dk": dk, "code": code, "need": need, **({"lag": lag} if lag else {})}) + "\n")
    print(f"{len(todo)} designs, {sum(len(v[2]) for v in todo.values())} checks -> {path}")


def read_jobs(path, shard=None):
    import gzip
    specs = {s["task_id"]: s["_path"] for s in specmod.all_specs()}
    out = {}
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for l in f:
            d = json.loads(l)
            if shard and int(d["dk"], 16) % shard[1] != shard[0]:
                continue
            out[(d["task"], d["dk"])] = (specs[d["task"]], d["code"], d["need"], d.get("lag", 0))
    return out


def _late():
    dl = float(os.environ.get("SECPIPE_DEADLINE", "0") or 0)
    return bool(dl) and time.time() > dl


def _run(task, dk, spec_path, code, need, lag=0):
    if _late():
        return None
    from .oracle import Oracle
    t0 = time.time()
    try:
        ev = Oracle(specmod.load(spec_path), lag=lag).evaluate(code, run_tbs=False, synth_gate=False,
                                                               select=lambda c: c["name"] in need)
        rows = []
        for c in ev.get("checks", []):
            rows.append({"task": task, "dk": dk, "check": c["name"], "strength": c["strength"], "family": c.get("family"),
                         "verdict": c["verdict"], "how": need[c["name"]], "seconds": round(time.time() - t0, 1),
                         **({"lag": lag} if lag else {}), **({"log": c.get("log", "")[-300:]} if c["verdict"] == "error" else {})})
        if not ev.get("compiles", True):
            rows = [{"task": task, "dk": dk, "check": n, "verdict": "error", "how": h, "err": "does not compile"} for n, h in need.items()]
        return rows
    except Exception:
        return [{"task": task, "dk": dk, "check": n, "verdict": "error", "how": h, "err": traceback.format_exc()[-600:]}
                for n, h in need.items()]


def run(files, out, workers=4, shard=None, limit=0):
    """files: result files, or one frozen job list (*.jsonl.gz, see write_jobs)."""
    todo = (read_jobs(files[0], shard) if files[0].endswith(".jsonl.gz")
            else {k: (*v, 0) for k, v in jobs(files, shard).items()})
    outp = pathlib.Path(out)
    done = set()
    if outp.exists():
        for l in outp.read_text(encoding="utf-8").splitlines():
            d = json.loads(l)
            if d.get("verdict") != "error":
                done.add((d["task"], d["dk"], d["check"]))
    work = []
    for (task, dk), (sp, code, need, lag) in todo.items():
        need = {n: h for n, h in need.items() if (task, dk, n) not in done}
        if need:
            work.append((task, dk, sp, code, need, lag))
    if limit:
        work = work[:limit]
    njobs = sum(len(w[4]) for w in work)
    print(f"{len(todo)} designs in the job list; {len(work)} designs ({njobs} checks) still to do", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(workers) as ex, open(outp, "a", encoding="utf-8") as f:
        futs = [ex.submit(_run, *w) for w in work]
        for i, fu in enumerate(as_completed(futs), 1):
            rows = fu.result()
            if rows is None:
                continue
            for r in rows:
                f.write(json.dumps(r) + "\n")
            f.flush()
            if i % 100 == 0:
                print(f"{i}/{len(work)} designs, {time.time() - t0:.0f}s", flush=True)
    print("done", flush=True)
