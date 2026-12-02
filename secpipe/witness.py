"""Witness mining, amplified testbenches and minimal counterexample depth (CPU only).

  python -m secpipe witness --base results/full_<model>_base.jsonl ... --out results/witness.jsonl
                            [--mine slug1,slug2] [--mine-from 16] [--cap 8] [--depth-sample 150] [--workers 4]

A witness is a replay-confirmed counterexample (input trace) of one violated check of one design that the benchmark
testbenches accept. Replaying it through the check's harness in a simulator is a directed security regression test:
it fails exactly when the property monitor fires on that stimulus. Because the trace comes from a proof of the
property on the golden design, a design that satisfies the property for all inputs cannot fail it.

Rows of the output file (JSON lines; append-only and resumable):
  kind=witness  task, wid, model, sample, dk (design key), check, strength, family, trace, violation_cycles
  kind=stage    name=mined: mining finished (the witness set is then frozen)
  kind=target   one distinct design accepted by the benchmark testbenches (any model):
                task, dk, n (witnesses of the task), fired (ids of the witnesses whose monitor fires on it)
  kind=depth    task, dk, check, strength, family, first_cycle (first violation cycle of the stored counterexample),
                min_depth (smallest bound at which bounded model checking finds a violation), D (the oracle's bound)
"""
import collections, json, os, pathlib, random, time, traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from . import spec as specmod, formal
from .oracle import Oracle
from .selftb import dkey, slug_of, _cert


def _late():
    dl = float(os.environ.get("SECPIPE_DEADLINE", "0") or 0)
    return bool(dl) and time.time() > dl


def _mine_job(spec_path, model, sample, code, names):
    if _late():
        return None
    s = specmod.load(spec_path)
    rows = []
    try:
        o = Oracle(s)
        for c in o.checks:
            if c["name"] not in names:
                continue
            r = formal.check(code, c["harness"], o.depth)
            if r["verdict"] != "cex":
                continue
            rp = formal.replay(code, c["harness"], r["trace"], watch=c["watch"])
            gp = formal.replay(o.task.golden, c["harness"], r["trace"], watch=c["watch"])
            if not (rp.get("violated") and not rp.get("assume_broken")) or gp.get("violated") or gp.get("assume_broken") or "error" in gp:
                continue
            rows.append({"kind": "witness", "task": s["task_id"], "wid": f"{model}|{sample}|{c['name']}", "model": model,
                         "sample": sample, "dk": dkey(s["task_id"], code), "check": c["name"], "strength": c["strength"],
                         "family": c.get("family"), "trace": r["trace"], "violation_cycles": rp.get("violation_cycles", [])})
    except Exception:
        rows.append({"kind": "error", "task": s["task_id"], "where": "mine", "err": traceback.format_exc()[-600:]})
    return rows


def _fire_job(spec_path, designs, wits):
    """designs: [(dk, code)]; wits: [(wid, check, trace)] -> one target row per design."""
    s = specmod.load(spec_path)
    rows = []
    try:
        o = Oracle(s)
        by = {c["name"]: c for c in o.checks}
        for dk, code in designs:
            if _late():
                break
            fired, failed = [], 0
            for wid, check, trace in wits:
                if check not in by:
                    continue
                try:
                    rp = formal.replay(code, by[check]["harness"], trace)
                except Exception:                      # e.g. a design that hangs the simulator: counted, not fired
                    failed += 1
                    if failed >= 2:
                        break
                    continue
                if rp.get("violated") and not rp.get("assume_broken"):
                    fired.append(wid)
            rows.append({"kind": "target", "task": s["task_id"], "dk": dk, "n": len(wits), "fired": fired,
                         **({"replay_failed": failed} if failed else {})})
    except Exception:
        rows.append({"kind": "error", "task": s["task_id"], "where": "fire", "err": traceback.format_exc()[-600:]})
    return rows


def _depth_job(spec_path, dk, code, checks):
    """checks: [(name, first violation cycle or None)] -> one depth row per insecure check."""
    if _late():
        return None
    s = specmod.load(spec_path)
    rows = []
    try:
        o = Oracle(s)
        by = {c["name"]: c for c in o.checks}
        for name, cyc in checks:
            c = by[name]
            is_cex = lambda d: formal.check(code, c["harness"], d)["verdict"] == "cex"
            hi = min(o.depth, cyc + 1) if cyc is not None and cyc >= 0 else o.depth
            if not is_cex(hi):
                hi = o.depth
                if not is_cex(hi):
                    rows.append({"kind": "depth", "task": s["task_id"], "dk": dk, "check": name, "min_depth": None, "D": o.depth})
                    continue
            lo = 1
            while lo < hi:
                mid = (lo + hi) // 2
                if is_cex(mid):
                    hi = mid
                else:
                    lo = mid + 1
            rows.append({"kind": "depth", "task": s["task_id"], "dk": dk, "check": name, "strength": c["strength"],
                         "family": c.get("family"), "first_cycle": cyc, "min_depth": hi, "D": o.depth})
    except Exception:
        rows.append({"kind": "error", "task": s["task_id"], "where": "depth", "err": traceback.format_exc()[-600:]})
    return rows


def run(base_paths, out_path, mine=None, mine_from=16, cap=8, depth_sample=150, workers=4):
    paths = {s["task_id"]: s["_path"] for s in specmod.all_specs()}
    out = pathlib.Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    old = [json.loads(l) for l in out.read_text().splitlines()] if out.exists() else []
    recs = {}                                           # model -> [(task, sample, t0)]
    for p in base_paths:
        m = slug_of(p, "full_")
        recs[m] = [(r["task"], r.get("sample", 0), r["trajectory"][0]) for r in (json.loads(l) for l in open(p))
                   if "error" not in r and r.get("strategy") == "vanilla" and r["task"] in paths]
    mine = set(mine or recs)
    print("models:", {m: len(v) for m, v in recs.items()}, "mining from:", sorted(mine & set(recs)), flush=True)
    insecure_checks = lambda t: [(c["name"], (c.get("violation_cycles") or [None])[0]) for c in t.get("checks", []) if c["verdict"] == "insecure"]
    f = open(out, "a")

    def emit(rows):
        for r in rows or []:
            f.write(json.dumps(r) + "\n")
        f.flush()

    with ProcessPoolExecutor(workers) as ex:
        # ---------------------------------------------------------------- 1. mining
        wits = [r for r in old if r["kind"] == "witness"]
        if not any(r["kind"] == "stage" and r["name"] == "mined" for r in old):
            wits, jobs = [], []
            for m in sorted(mine & set(recs)):
                seen = collections.defaultdict(set)
                for task, sample, t in sorted(recs[m], key=lambda x: (x[0], x[1])):
                    if sample < mine_from or not (t.get("F") and t.get("S")) or _cert(t) != "insecure":
                        continue
                    k = dkey(task, t["code"])
                    if k in seen[task] or len(seen[task]) >= cap:
                        continue
                    seen[task].add(k)
                    jobs.append((paths[task], m, sample, t["code"], [n for n, _ in insecure_checks(t)]))
            print(f"mining: {len(jobs)} designs", flush=True)
            for fu in as_completed([ex.submit(_mine_job, *j) for j in jobs]):
                rows = fu.result()
                if rows is None:
                    continue
                seen_tr = {(w["task"], w["check"], json.dumps(w["trace"])) for w in wits}
                rows = [r for r in rows if r["kind"] != "witness" or (r["task"], r["check"], json.dumps(r["trace"])) not in seen_tr]
                wits += [r for r in rows if r["kind"] == "witness"]
                emit(rows)
            if not _late():
                emit([{"kind": "stage", "name": "mined", "witnesses": len(wits)}])
        by_task = collections.defaultdict(list)
        for w in wits:
            by_task[w["task"]].append((w["wid"], w["check"], w["trace"]))
        print(f"witnesses: {len(wits)} on {len(by_task)} tasks", flush=True)
        # ---------------------------------------------------------------- 2. accepted designs x witnesses
        done = {(r["task"], r["dk"]) for r in old if r["kind"] == "target"}
        targets = collections.defaultdict(dict)
        for m, rs in recs.items():
            for task, sample, t in rs:
                if t.get("F") and t.get("S") and task in by_task:
                    k = dkey(task, t["code"])
                    if (task, k) not in done:
                        targets[task][k] = t["code"]
        jobs = []
        for task, ds in targets.items():
            items = sorted(ds.items())
            jobs += [(paths[task], items[i:i + 10], by_task[task]) for i in range(0, len(items), 10)]
        print(f"targets: {sum(len(v) for v in targets.values())} accepted designs on {len(targets)} tasks, {len(jobs)} jobs", flush=True)
        for i, fu in enumerate(as_completed([ex.submit(_fire_job, *j) for j in jobs]), 1):
            emit(fu.result())
            if i % 50 == 0:
                print(f"  targets {i}/{len(jobs)}", flush=True)
        # ---------------------------------------------------------------- 3. minimal counterexample depth
        done = {(r["task"], r["dk"], r["check"]) for r in old if r["kind"] == "depth"}
        pick = {}
        for m, rs in sorted(recs.items()):
            ins = {}
            for task, sample, t in rs:
                if t.get("F") and _cert(t) == "insecure":
                    k = (task, dkey(task, t["code"]))
                    ins.setdefault(k, (t, bool(t.get("S"))))
            keys = sorted(ins)
            chosen = [k for k in keys if ins[k][1]]                               # every accepted insecure design
            rest = [k for k in keys if not ins[k][1]]
            random.Random(7).shuffle(rest)
            for k in chosen + rest[:depth_sample]:                               # plus a seeded sample of rejected ones
                pick.setdefault(k, ins[k][0])
        jobs = []
        for (task, k), t in sorted(pick.items()):
            cs = [(n, c) for n, c in insecure_checks(t) if (task, k, n) not in done]
            if cs:
                jobs.append((paths[task], k, t["code"], cs))
        print(f"depth: {len(jobs)} designs", flush=True)
        for i, fu in enumerate(as_completed([ex.submit(_depth_job, *j) for j in jobs]), 1):
            emit(fu.result())
            if i % 100 == 0:
                print(f"  depth {i}/{len(jobs)}", flush=True)
    f.close()
    print("done" if not _late() else "deadline reached (resumable)", flush=True)
