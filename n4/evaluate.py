"""N4, the second specification set: import it, gate it with the repository's oracle, and evaluate the panel's designs
under it (CPU only; the evaluation is append-only and resumable).

  python n4/evaluate.py import D:/RTL_N4_workspace n4/pilot --tasks D:/RTL_N4_workspace/PILOT.txt
                               [--author "model=Gemini 4 Hydrogen" --author "app=Google Antigravity" ...]
  python n4/evaluate.py gate --specs n4/pilot/specs --out n4/pilot/regate.json
  python n4/evaluate.py jobs --specs n4/pilot/specs --out jobs/n4_pilot_jobs.jsonl.gz
  python n4/evaluate.py run --jobs jobs/n4_pilot_jobs.jsonl.gz --out results/n4_pilot_checks.jsonl [--workers 3]
                            [--shard i/n] [--limit k]

import: copies the second author's specs/<TASK>.json (and specs/custom/) for the listed tasks, LOG.md and
logs/gate_runs.jsonl byte for byte, and writes provenance.json: the sha256 of every copied file, of the brief, the guide
and the gate tool, and the comparison of the workspace with a fresh build (n4/make_workspace.py), which shows whether
any file outside the author's own (specs/, LOG.md, logs/) was changed. The workspace is only read.

gate: gates G1-G3 of every specification with secpipe.oracle.Oracle.validate (the workspace tool is a copy of it).

jobs: the base samples of every panel model (analysis/panel.MODELS, revision-3 state) of the tasks that have a
second-set specification: functionally correct (F), past gate G4 in its strict form, with at least one check verdict
that is not a tool error; one job per distinct design (task, dkey).

run: every narrow and broad check of the second-set specification, with the oracle's own evaluation (replay-confirmed
counterexamples, candidate non-vacuity), without testbenches and without gate G4, which the design has already passed
(as in secpipe/patch3.py). Rows: {"task", "dk", "check", "strength", "verdict", "formal", "seconds"} plus the input
trace of a counterexample; a design whose run ended in a tool error is retried by the next run.
"""
import argparse, functools, gzip, hashlib, json, os, pathlib, re, shutil, sys, tempfile, time, traceback
from concurrent.futures import ProcessPoolExecutor, as_completed

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
OWN = ("specs/", "logs/", "LOG.md")          # the author's own files in the workspace


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def _tree(root):
    return {p.relative_to(root).as_posix(): sha(p) for p in root.rglob("*") if p.is_file()}


def do_import(ws, dest, tasks_file, author=None):
    ws, dest = pathlib.Path(ws).resolve(), (ROOT / dest).resolve()
    listed = [l.strip() for l in pathlib.Path(tasks_file).read_text(encoding="utf-8").splitlines() if l.strip()]
    skp = ws / "specs" / "SKIPPED.md"
    skipped_text = skp.read_text(encoding="utf-8") if skp.is_file() else ""
    # a task the author skipped (named in specs/SKIPPED.md, as tools/check.py --status reads it) has no specification
    named = lambda t: re.search(rf"(?<![\w-]){re.escape(t)}(?![\w-])", skipped_text)
    skipped = [t for t in listed if named(t) and not (ws / "specs" / f"{t}.json").is_file()]
    tasks = [t for t in listed if t not in skipped]
    missing = [t for t in tasks if not (ws / "specs" / f"{t}.json").is_file()]
    if missing:
        raise SystemExit(f"no spec in the workspace for {len(missing)} task(s): {missing[:5]}")
    (dest / "specs").mkdir(parents=True, exist_ok=True)
    copied = {}
    if skipped_text:
        shutil.copy2(skp, dest / "specs" / "SKIPPED.md")
        copied["specs/SKIPPED.md"] = sha(dest / "specs" / "SKIPPED.md")
    for t in tasks:
        shutil.copy2(ws / "specs" / f"{t}.json", dest / "specs" / f"{t}.json")
        copied[f"specs/{t}.json"] = sha(dest / "specs" / f"{t}.json")
    cust = ws / "specs" / "custom"
    for p in sorted(cust.glob("*")) if cust.is_dir() else []:
        if p.is_file() and p.name.split("__")[0] in tasks:
            (dest / "specs" / "custom").mkdir(exist_ok=True)
            shutil.copy2(p, dest / "specs" / "custom" / p.name)
            copied[f"specs/custom/{p.name}"] = sha(p)
    for rel in ("LOG.md", "logs/gate_runs.jsonl"):
        shutil.copy2(ws / rel, dest / pathlib.Path(rel).name)
        copied[pathlib.Path(rel).name] = sha(dest / pathlib.Path(rel).name)
    # the workspace against a fresh build: every file outside the author's own must be unchanged
    sys.path.insert(0, str(ROOT / "n4"))
    import make_workspace
    with tempfile.TemporaryDirectory() as tmp:
        fresh = pathlib.Path(tmp) / "ws"
        make_workspace.build(fresh, False)
        F, W = _tree(fresh), _tree(ws)
    pyc = lambda r: "__pycache__/" in r
    mine = lambda r: r.startswith(OWN) or r == "LOG.md"
    changed = sorted(r for r in F if r in W and F[r] != W[r] and not mine(r) and not pyc(r))
    gone = sorted(r for r in F if r not in W and not mine(r) and not pyc(r))
    extra = sorted(r for r in W if r not in F and not mine(r) and not pyc(r))
    runs = [json.loads(l) for l in (ws / "logs" / "gate_runs.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    last = {}
    for r in runs:
        last[r["spec"]] = r
    final = {t: bool(last.get(f"specs/{t}.json")) and last[f"specs/{t}.json"]["pass"]
             and last[f"specs/{t}.json"].get("only") is None and last[f"specs/{t}.json"]["sha256"] == copied[f"specs/{t}.json"]
             for t in tasks}
    prov = {"imported": time.strftime("%Y-%m-%d %H:%M:%S"), "workspace": str(ws), "author": author or {},
            "tasks": tasks, "skipped": skipped, "files": copied,
            "workspace_tools": {r: sha(ws / r) for r in ("START_HERE.md", "GUIDE.md", "tools/check.py")},
            "untouched_outside_own_files": not (changed or gone or extra),
            "changed": changed, "missing": gone, "extra": extra,
            "gate_runs": len(runs), "final_spec_is_last_full_pass": final}
    (dest / "provenance.json").write_text(json.dumps(prov, indent=1) + "\n", encoding="utf-8")
    print(f"{len(tasks)} specs, LOG.md and gate_runs.jsonl ({len(runs)} runs) -> {dest}"
          + (f"; skipped by the author: {skipped}" if skipped else ""))
    print(f"workspace outside the author's files unchanged: {prov['untouched_outside_own_files']}"
          + (f" (changed {changed[:5]}, missing {gone[:5]}, extra {extra[:5]})" if changed or gone or extra else ""))
    print(f"final spec = last full passing gate run: {sum(final.values())}/{len(final)}")


def _gate_one(path):
    from secpipe.oracle import Oracle
    sp = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    sp["_path"] = str(pathlib.Path(path).resolve())   # a custom check names its harness relative to the spec
    t0 = time.time()
    try:
        rep = Oracle(sp).validate()
    except Exception as e:  # noqa: BLE001
        return {"file": pathlib.Path(path).name, "error": f"{type(e).__name__}: {e}"}
    rep["file"] = pathlib.Path(path).name
    rep["seconds"] = round(time.time() - t0)
    for c in rep["checks"]:
        if c["G2_proves"] and c["G3_non_vacuous"]:
            c.pop("log", None)
    return rep


def do_gate(spec_dir, out, workers):
    files = sorted((ROOT / spec_dir).glob("*.json"))
    res = []
    with ProcessPoolExecutor(workers) as ex:
        for fu in as_completed([ex.submit(_gate_one, str(f)) for f in files]):
            r = fu.result()
            res.append(r)
            bad = [c["name"] for c in r.get("checks", []) if not (c["G2_proves"] and c["G3_non_vacuous"])]
            print(f'{r["file"]:32s} ' + (f'ERROR {r["error"]}' if "error" in r else
                  f'G1={r["G1_golden_tbs"]} valid={r["valid"]} checks={len(r["checks"])} {r["seconds"]}s'
                  + (f' BAD: {", ".join(bad)}' if bad else "")), flush=True)
    res.sort(key=lambda r: r["file"])
    (ROOT / out).write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    ok = sum(1 for r in res if r.get("valid") and r.get("G1_golden_tbs"))
    print(f"G1-G3 hold: {ok}/{len(res)} specifications, {sum(len(r.get('checks', [])) for r in res)} checks")


def do_jobs(spec_dir, out):
    sys.path.insert(0, str(ROOT / "analysis"))
    import panel
    from secpipe.selftb import dkey
    specs = {}
    for p in sorted((ROOT / spec_dir).glob("*.json")):
        specs[json.loads(p.read_text(encoding="utf-8"))["task_id"]] = p.relative_to(ROOT).as_posix()
    jobs, seen = [], set()
    for m in panel.MODELS:
        for r in panel.load(m[4]):
            if r["task"] not in specs:
                continue
            for t in r["trajectory"][:1]:
                if not t.get("code") or not t.get("F") or t.get("synth") is False or not t.get("checks"):
                    continue
                if all(c["verdict"] == "error" for c in t["checks"]):
                    continue
                k = (r["task"], dkey(r["task"], t["code"]))
                if k in seen:
                    continue
                seen.add(k)
                jobs.append({"task": k[0], "dk": k[1], "spec": specs[r["task"]], "code": t["code"]})
    outp = ROOT / out
    outp.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(outp, "wt", encoding="utf-8") as f:
        for j in jobs:
            f.write(json.dumps(j) + "\n")
    print(f"{len(jobs)} designs of {len({j['task'] for j in jobs})} tasks -> {outp}")


@functools.lru_cache(None)
def _oracle(spec_rel):
    from secpipe.oracle import Oracle
    sp = json.loads((ROOT / spec_rel).read_text(encoding="utf-8"))
    sp["_path"] = str((ROOT / spec_rel).resolve())
    return Oracle(sp)


def _late():
    """SECPIPE_DEADLINE (epoch seconds, set by the Kaggle kernels): start no new design after it."""
    dl = float(os.environ.get("SECPIPE_DEADLINE", "0") or 0)
    return bool(dl) and time.time() > dl


def _run(job):
    if _late():
        return None
    t0 = time.time()
    base = {"task": job["task"], "dk": job["dk"]}
    try:
        ev = _oracle(job["spec"]).evaluate(job["code"], strengths=("narrow", "broad"), run_tbs=False, synth_gate=False)
        if not ev.get("compiles", True):
            return [{**base, "check": "*", "verdict": "error", "err": "does not compile"}]
        rows = []
        for c in ev["checks"]:
            row = {**base, "check": c["name"], "strength": c["strength"], "verdict": c["verdict"], "formal": c["formal"],
                   "seconds": round(time.time() - t0, 1)}
            if c["verdict"] in ("insecure", "unconfirmed"):
                row["trace"], row["violation_cycles"] = c.get("trace"), c.get("violation_cycles")
            if c["verdict"] == "error":
                row["log"] = c.get("log", "")[-300:]
            rows.append(row)
        return rows
    except Exception:  # noqa: BLE001
        return [{**base, "check": "*", "verdict": "error", "err": traceback.format_exc()[-600:]}]


def do_run(jobs_path, out, workers, shard, limit):
    jobs = [json.loads(l) for l in gzip.open(ROOT / jobs_path, "rt", encoding="utf-8")]
    if shard:
        i, n = map(int, shard.split("/"))
        jobs = [j for j in jobs if int(j["dk"], 16) % n == i]
    outp = ROOT / out
    outp.parent.mkdir(parents=True, exist_ok=True)
    rows = {}
    if outp.exists():
        for l in outp.read_text(encoding="utf-8").splitlines():
            d = json.loads(l)
            rows.setdefault((d["task"], d["dk"]), []).append(d["verdict"])
    done = {k for k, vs in rows.items() if "error" not in vs}
    work = [j for j in jobs if (j["task"], j["dk"]) not in done]
    if limit:
        work = work[:limit]
    print(f"{len(jobs)} designs in the job list; {len(work)} still to do", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(workers) as ex, open(outp, "a", encoding="utf-8") as f:
        futs = [ex.submit(_run, j) for j in work]
        for i, fu in enumerate(as_completed(futs), 1):
            for r in fu.result() or []:
                f.write(json.dumps(r) + "\n")
            f.flush()
            if i % 50 == 0 or i == len(work):
                print(f"{i}/{len(work)} designs, {time.time() - t0:.0f}s", flush=True)
    print("done", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("import"); a.add_argument("workspace"); a.add_argument("dest"); a.add_argument("--tasks", required=True)
    a.add_argument("--author", action="append", default=[], metavar="KEY=VALUE",
                   help='who wrote the set, as confirmed by the person who ran it, e.g. --author "model=Gemini 4 Hydrogen"')
    g = sub.add_parser("gate"); g.add_argument("--specs", required=True); g.add_argument("--out", required=True)
    g.add_argument("--workers", type=int, default=3)
    j = sub.add_parser("jobs"); j.add_argument("--specs", required=True); j.add_argument("--out", required=True)
    r = sub.add_parser("run"); r.add_argument("--jobs", required=True); r.add_argument("--out", required=True)
    r.add_argument("--workers", type=int, default=3); r.add_argument("--shard"); r.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    if a.cmd == "import":
        do_import(a.workspace, a.dest, a.tasks, dict(kv.split("=", 1) for kv in a.author))
    elif a.cmd == "gate":
        do_gate(a.specs, a.out, a.workers)
    elif a.cmd == "jobs":
        do_jobs(a.specs, a.out)
    else:
        do_run(a.jobs, a.out, a.workers, a.shard, a.limit)


if __name__ == "__main__":
    main()
