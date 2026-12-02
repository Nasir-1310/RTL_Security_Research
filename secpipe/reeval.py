"""Offline full evaluation of generated designs (CPU only).

  python -m secpipe reeval --in results/gen_x.jsonl --out results/full_x.jsonl [--workers 4] [--cache results/evalcache.jsonl]

Generation runs may use light in-loop evaluation (only what the feedback channel needs). This step evaluates every
distinct (task, design) once with the complete oracle (benchmark testbenches, narrow, broad and path checks) and writes
the records back with full verdicts. The cache is append-only and resumable; set SECPIPE_DEADLINE to stop cleanly.

Oracle revisions. The cache key of a design contains the revision of its task's specification, so a cache written
with revision-1 specifications stays valid for unchanged tasks and is ignored for revised ones. Cached verdicts that
predate the candidate gate G4 get the gate applied afterwards (one cheap synthesis check per functionally correct
design, stored as a `lint` row), and checks that the current specification marks as golden behaviour are dropped when
the records are written. The output is therefore the same as a fresh evaluation with the current oracle.
"""
import hashlib, json, os, pathlib, time, traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from . import spec as specmod, formal
from .oracle import Oracle

KEEP = ("round", "usage", "code", "answer", "amp")
STRENGTHS = ("narrow", "broad", "path")


def key(task, code, rev=1):
    return hashlib.sha1((task + "\0" + (code or "") + (f"\0rev{rev}" if rev > 1 else "")).encode()).hexdigest()


def _late():
    dl = float(os.environ.get("SECPIPE_DEADLINE", "0") or 0)
    return bool(dl) and time.time() > dl


def _eval(spec_path, code):
    s = specmod.load(spec_path)
    k = key(s["task_id"], code, s.get("rev", 1))
    if _late():
        return None
    try:
        ev = Oracle(s).evaluate(code)
        ev.pop("tb_logs", None)
        for c in ev.get("checks", []):
            for x in ("replay_tb", "trace", "cex_table"):
                c.pop(x, None)
        return {"k": k, "ev": ev}
    except Exception:
        return {"k": k, "err": traceback.format_exc()[-800:]}


def _lint(k, code):
    if _late():
        return None
    try:
        return {"k": k, "lint": formal.synth_check(code)}
    except Exception:
        return {"k": k, "lint": {"ok": False, "problems": ["lint crashed"]}}


def summarize(ev, behaviour=()):
    """Verdict fields of one evaluation under the current oracle: drops behaviour checks, applies gate G4."""
    ev = dict(ev)
    checks = [c for c in ev.get("checks", []) if c["name"] not in behaviour]
    for f in [f"formal_{s}" for s in STRENGTHS] + ["formal_pa", "formal_pb"]:
        ev.pop(f, None)
    if ev.get("synth") is False:
        checks = []
    ev["checks"] = checks

    def agg(cs):
        vs = {c["verdict"] for c in cs}
        return "insecure" if "insecure" in vs else "secure" if vs == {"secure"} else "vacuous" if "vacuous" in vs else "unknown"
    for s in STRENGTHS:
        cs = [c for c in checks if c["strength"] == s]
        if cs:
            ev[f"formal_{s}"] = agg(cs)
    for fam in ("A", "B"):
        cs = [c for c in checks if c.get("family") == fam]
        if cs:
            ev[f"formal_p{fam.lower()}"] = agg(cs)
    return ev


def run(in_paths, out_path, workers=4, cache_path=None):
    recs = []
    for p in in_paths:
        recs += [json.loads(l) for l in open(p)]
    recs = [r for r in recs if "error" not in r]
    specs = {s["task_id"]: s for s in specmod.all_specs()}
    rev = {t: s.get("rev", 1) for t, s in specs.items()}
    behaviour = {t: {c["name"] for c in s["checks"] if c.get("strength") == "behaviour"} for t, s in specs.items()}
    cache_path = pathlib.Path(cache_path or (str(out_path) + ".cache"))
    cache, lint = {}, {}
    if cache_path.exists():
        for l in cache_path.read_text().splitlines():
            d = json.loads(l)
            if "ev" in d:
                cache[d["k"]] = d["ev"]
            elif "lint" in d:
                lint[d["k"]] = d["lint"]
    todo, tolint = {}, {}
    for r in recs:
        for t in r["trajectory"]:
            if t.get("code") and r["task"] in specs:
                k = key(r["task"], t["code"], rev[r["task"]])
                if k not in cache:
                    todo[k] = (specs[r["task"]]["_path"], t["code"])
                elif cache[k].get("F") and "synth" not in cache[k] and k not in lint:
                    tolint[k] = t["code"]             # verdict from before gate G4
    print(f"{len(todo)} distinct designs to evaluate, {len(tolint)} cached verdicts to gate ({len(cache)} cached)", flush=True)
    with ProcessPoolExecutor(workers) as ex, open(cache_path, "a") as f:
        futs = [ex.submit(_lint, k, c) for k, c in tolint.items()] + [ex.submit(_eval, p, c) for p, c in todo.values()]
        for i, fu in enumerate(as_completed(futs), 1):
            d = fu.result()
            if d is None:
                continue
            f.write(json.dumps(d) + "\n"); f.flush()
            if "ev" in d:
                cache[d["k"]] = d["ev"]
            elif "lint" in d:
                lint[d["k"]] = d["lint"]
            if i % 200 == 0:
                print(f"{i}/{len(futs)}", flush=True)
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
                k = key(r["task"], t["code"], rev.get(r["task"], 1))
                ev = cache.get(k)
                if ev is None or (ev.get("F") and "synth" not in ev and k not in lint):
                    ok = False
                    break
                if "synth" not in ev and k in lint:
                    ev = {**ev, "synth": lint[k]["ok"], **({} if lint[k]["ok"] else {"synth_problems": lint[k]["problems"]})}
                traj.append({**base, **summarize(ev, behaviour.get(r["task"], ()))})
            if not ok:
                miss += 1
                continue
            r2 = {**r, "trajectory": traj, "final": traj[-1], "full_eval": True, "oracle_rev": 2}
            f.write(json.dumps(r2) + "\n"); done += 1
    print(f"wrote {done} fully evaluated conversations; {miss} still incomplete", flush=True)
