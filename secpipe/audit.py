"""Mutation audit of a benchmark's security testbenches against the formal oracle (package version of
the pilot). For each mutant of each golden: compile -> bounded equivalence (excluded if equivalent)
-> benchmark F/S testbenches -> oracle verdicts (narrow & broad, replay-confirmed, candidate non-vacuity)."""
import json, pathlib, traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from . import spec as specmod, formal
from .mutate import mutants, miter_harness
from .oracle import Oracle, _compiles


def _one(spec_path, idx):
    s = specmod.load(spec_path)
    o = Oracle(s)
    m = mutants(o.task.golden)[idx]
    rec = {"task": s["task_id"], "idx": idx, "op": m["op"], "note": m["note"]}
    try:
        if not _compiles(m["src"]):
            rec["status"] = "no_compile"; return rec
        both = o.task.golden.replace("module topmodule", "module topmodule_g", 1) + "\n" + m["src"]
        eq = formal.check(both, miter_harness(o.task.golden), o.depth, timeout=300)
        if eq["verdict"] == "proved_bmc":
            rec["status"] = "equivalent"; return rec
        ev = o.evaluate(m["src"])
        rec.update({k: ev.get(k) for k in ("F", "S", "formal_narrow", "formal_broad", "formal_pa", "formal_pb")})
        rec["checks"] = [{k: c.get(k) for k in ("name", "strength", "family", "verdict")} for c in ev["checks"]]
        rec["status"] = "evaluated"
    except Exception:
        rec["status"] = "crash"; rec["err"] = traceback.format_exc()[-800:]
    return rec


def run(out_path, bench=None, workers=3, min_rev=0):
    """min_rev: audit only tasks whose specification has at least this revision (re-audit after an oracle revision)."""
    out = pathlib.Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    done = {(json.loads(l)["task"], json.loads(l)["idx"]) for l in out.read_text().splitlines()} if out.exists() else set()
    jobs = []
    for s in specmod.all_specs(bench):
        if s.get("rev", 1) < min_rev:
            continue
        n = len(mutants(Oracle(s).task.golden))
        jobs += [(s["_path"], i) for i in range(n) if (s["task_id"], i) not in done]
    print(f"{len(jobs)} mutants to audit", flush=True)
    with ProcessPoolExecutor(workers) as ex, open(out, "a") as f:
        for k, fu in enumerate(as_completed([ex.submit(_one, p, i) for p, i in jobs]), 1):
            f.write(json.dumps(fu.result()) + "\n"); f.flush()
            if k % 50 == 0:
                print(f"{k}/{len(jobs)}", flush=True)


def summarize(path):
    rows = [json.loads(l) for l in open(path)]
    ev = [r for r in rows if r.get("status") == "evaluated"]
    out = {"n": len(rows), "evaluated": len(ev)}
    for s in ("narrow", "broad"):
        fv = [r for r in ev if r.get("F") and r.get(f"formal_{s}") == "insecure"]
        miss = [r for r in fv if r.get("S")]
        fp = [r for r in ev if r.get("F") and r.get(f"formal_{s}") == "secure"]
        fa = [r for r in fp if not r.get("S")]
        out[s] = {"F&insecure": len(fv), "missed_by_security_TB": len(miss),
                  "miss_rate": round(len(miss) / len(fv), 3) if fv else None,
                  "F&secure": len(fp), "rejected_by_security_TB": len(fa)}
    return out
