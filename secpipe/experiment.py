"""Grid runner: specs x strategies x samples -> results JSONL (resumable)."""
import json, os, pathlib, time, traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from . import spec as specmod, llm, loops
from .oracle import Oracle


def _job(spec_path, strategy, sample, backend_cfg, max_rounds, temperature, init_text=None):
    s = specmod.load(spec_path)
    dl = float(os.environ.get("SECPIPE_DEADLINE", "0") or 0)      # epoch seconds; jobs not started by then are skipped
    if dl and time.time() > dl:
        return {"task": s["task_id"], "strategy": strategy, "sample": sample, "skipped": True}
    try:
        o = Oracle(s)
        b = llm.make(**backend_cfg)
        r = loops.run(o, b, strategy, max_rounds=max_rounds, temperature=temperature, seed=sample, init_text=init_text,
                      light=os.environ.get("SECPIPE_LIGHT") == "1")
        r["sample"] = sample
        if init_text is not None:
            r["branched"] = True
        return r
    except Exception:
        return {"task": s["task_id"], "strategy": strategy, "sample": sample, "error": traceback.format_exc()[-1500:]}


def run(out_path, backend_cfg, strategies, samples=1, bench=None, tasks=None, workers=3, max_rounds=4, temperature=0.6,
        branch_from=None):
    """branch_from: results JSONL of a 'vanilla' run. Each (task, sample) conversation then starts from the saved
    round-0 answer of that run instead of sampling a new one."""
    init = {}
    if branch_from:
        for l in pathlib.Path(branch_from).read_text().splitlines():
            r = json.loads(l)
            if r.get("strategy") == "vanilla" and "error" not in r and r["trajectory"][0].get("answer"):
                init[(r["task"], r["sample"])] = r["trajectory"][0]["answer"]
    out = pathlib.Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for l in out.read_text().splitlines():
            r = json.loads(l)
            if "error" not in r:
                done.add((r["task"], r["strategy"], r["sample"]))
    specs = [s for s in specmod.all_specs(bench) if (not tasks or s["task_id"] in tasks)]
    jobs = [(s["_path"], st, k) for s in specs for st in strategies for k in range(samples)
            if (s["task_id"], st, k) not in done and (not branch_from or (s["task_id"], k) in init)
            and (loops.kind(st) != "cex_pa" or {"A", "B"} <= {c.get("family") for c in s["checks"]})
            and (loops.kind(st) != "tb_amp" or loops.witnesses(s["task_id"]))]
    print(f"{len(jobs)} conversations to run ({len(done)} already done)", flush=True)
    with ProcessPoolExecutor(workers) as ex, open(out, "a") as f:
        tid = {s["_path"]: s["task_id"] for s in specs}
        futs = [ex.submit(_job, p, st, k, backend_cfg, max_rounds, temperature, init.get((tid[p], k)) if branch_from else None)
                for p, st, k in jobs]
        for i, fu in enumerate(as_completed(futs), 1):
            r = fu.result()
            if r.get("skipped"):
                continue
            f.write(json.dumps(r) + "\n"); f.flush()
            fin = r.get("final", {})
            print(f"[{i}/{len(jobs)}] {r['task']} {r['strategy']} s{r.get('sample')} "
                  f"F={fin.get('F')} S={fin.get('S')} formal={fin.get('formal_narrow')} {'ERROR' if 'error' in r else ''}", flush=True)
