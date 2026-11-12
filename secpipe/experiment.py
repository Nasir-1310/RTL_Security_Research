"""Grid runner: specs x strategies x samples -> results JSONL (resumable)."""
import json, pathlib, traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from . import spec as specmod, llm, loops
from .oracle import Oracle


def _job(spec_path, strategy, sample, backend_cfg, max_rounds, temperature):
    s = specmod.load(spec_path)
    try:
        o = Oracle(s)
        b = llm.make(**backend_cfg)
        r = loops.run(o, b, strategy, max_rounds=max_rounds, temperature=temperature, seed=sample)
        r["sample"] = sample
        return r
    except Exception:
        return {"task": s["task_id"], "strategy": strategy, "sample": sample, "error": traceback.format_exc()[-1500:]}


def run(out_path, backend_cfg, strategies, samples=1, bench=None, tasks=None, workers=3, max_rounds=4, temperature=0.6):
    out = pathlib.Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for l in out.read_text().splitlines():
            r = json.loads(l)
            if "error" not in r:
                done.add((r["task"], r["strategy"], r["sample"]))
    specs = [s for s in specmod.all_specs(bench) if (not tasks or s["task_id"] in tasks)]
    jobs = [(s["_path"], st, k) for s in specs for st in strategies for k in range(samples)
            if (s["task_id"], st, k) not in done]
    print(f"{len(jobs)} conversations to run ({len(done)} already done)", flush=True)
    with ProcessPoolExecutor(workers) as ex, open(out, "a") as f:
        futs = [ex.submit(_job, p, st, k, backend_cfg, max_rounds, temperature) for p, st, k in jobs]
        for i, fu in enumerate(as_completed(futs), 1):
            r = fu.result()
            f.write(json.dumps(r) + "\n"); f.flush()
            fin = r.get("final", {})
            print(f"[{i}/{len(jobs)}] {r['task']} {r['strategy']} s{r.get('sample')} "
                  f"F={fin.get('F')} S={fin.get('S')} formal={fin.get('formal_narrow')} {'ERROR' if 'error' in r else ''}", flush=True)
