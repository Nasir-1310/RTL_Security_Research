"""Offline full evaluation of generated designs (CPU only).

  python -m secpipe reeval --in results/gen_x.jsonl --out results/full_x.jsonl [--workers 4] [--cache results/evalcache.jsonl]

Generation runs may use light in-loop evaluation (only what the feedback channel needs). This step evaluates every
distinct (task, design) once with the complete oracle (benchmark testbenches, narrow, broad and path checks) and writes
the records back with full verdicts. The cache is append-only and resumable; set SECPIPE_DEADLINE to stop cleanly.
"""
import hashlib, json, os, pathlib, time, traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from . import spec as specmod
from .oracle import Oracle

KEEP = ("round", "usage", "code", "answer")


def key(task, code):
    return hashlib.sha1((task + "\0" + (code or "")).encode()).hexdigest()


def _eval(spec_path, code):
    s = specmod.load(spec_path)
    dl = float(os.environ.get("SECPIPE_DEADLINE", "0") or 0)
    if dl and time.time() > dl:
        return None
    try:
        ev = Oracle(s).evaluate(code)
        ev.pop("tb_logs", None)
        for c in ev.get("checks", []):
            for k in ("replay_tb", "trace", "cex_table"):
                c.pop(k, None)
        return {"k": key(s["task_id"], code), "ev": ev}
    except Exception:
        return {"k": key(s["task_id"], code), "err": traceback.format_exc()[-800:]}


def run(in_paths, out_path, workers=4, cache_path=None):
    recs = []
    for p in in_paths:
        recs += [json.loads(l) for l in open(p)]
    recs = [r for r in recs if "error" not in r]
    paths = {s["task_id"]: s["_path"] for s in specmod.all_specs()}
    cache_path = pathlib.Path(cache_path or (str(out_path) + ".cache"))
    cache = {}
    if cache_path.exists():
        for l in cache_path.read_text().splitlines():
            d = json.loads(l)
            if "ev" in d:
                cache[d["k"]] = d["ev"]
    todo = {}
    for r in recs:
        for t in r["trajectory"]:
            if t.get("code") and r["task"] in paths:
                k = key(r["task"], t["code"])
                if k not in cache:
                    todo[k] = (paths[r["task"]], t["code"])
    print(f"{len(todo)} distinct designs to evaluate ({len(cache)} cached)", flush=True)
    with ProcessPoolExecutor(workers) as ex, open(cache_path, "a") as f:
        futs = [ex.submit(_eval, p, c) for p, c in todo.values()]
        for i, fu in enumerate(as_completed(futs), 1):
            d = fu.result()
            if d is None:
                continue
            f.write(json.dumps(d) + "\n"); f.flush()
            if "ev" in d:
                cache[d["k"]] = d["ev"]
            if i % 100 == 0:
                print(f"{i}/{len(todo)}", flush=True)
    done = miss = 0
    with open(out_path, "w") as f:
        for r in recs:
            ok = True
            traj = []
            for t in r["trajectory"]:
                base = {k: t[k] for k in KEEP if k in t}
                if not t.get("code"):
                    traj.append({**base, "compiles": False, "parse_error": True})
                    continue
                ev = cache.get(key(r["task"], t["code"]))
                if ev is None:
                    ok = False
                    break
                traj.append({**base, **ev})
            if not ok:
                miss += 1
                continue
            r2 = {**r, "trajectory": traj, "final": traj[-1], "full_eval": True}
            f.write(json.dumps(r2) + "\n"); done += 1
    print(f"wrote {done} fully evaluated conversations; {miss} still incomplete", flush=True)
