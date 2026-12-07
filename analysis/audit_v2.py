"""E1 under the adjudicated oracle (revision 2): mutation audit of the benchmarks' security testbenches, and how well
mutants predict natural failures.

  python analysis/audit_v2.py      -> results/audit_v2_numbers.json and a text report

Mutant rows of tasks whose specification was revised come from the re-audit (kaggle/out/e1-audit-rev2); rows of the
other tasks come from the first audit with the checks that revision 2 marks as golden behaviour removed. Under oracle
revision 3 (panel.oracle_rev) the whole audit was run again with the revision-3 specifications and the current Yosys
build (kaggle/out/e1-audit-r3), and those rows are used for every task.
"""
import collections, json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import panel as P  # noqa: E402
from paper_stats import cert  # noqa: E402
from secpipe import spec as specmod  # noqa: E402
from secpipe.reeval import summarize  # noqa: E402

OLD = "results/audit_v2_125.jsonl"
NEW = "kaggle/out/e1-audit-rev2/results/audit_rev2.jsonl"
NEW3 = "kaggle/out/e1-audit-r3/results/audit_v4.jsonl"        # the full audit under revision 3


def load():
    specs = {s["task_id"]: s for s in specmod.all_specs()}
    if P.oracle_rev() >= 3 and (P.ROOT / NEW3).exists():
        rows = [json.loads(l) for l in open(P.ROOT / NEW3)]
        return rows, sorted(set(specs) - {r["task"] for r in rows}), specs
    behaviour = {t: {c["name"] for c in s["checks"] if c.get("strength") == "behaviour"} for t, s in specs.items()}
    rev2 = {t for t, s in specs.items() if s.get("rev", 1) >= 2}
    new = [json.loads(l) for l in open(P.ROOT / NEW)] if (P.ROOT / NEW).exists() else []
    have_new = {r["task"] for r in new}
    rows = []
    for l in open(P.ROOT / OLD):
        r = json.loads(l)
        if r["task"] in rev2 and r["task"] in have_new:
            continue
        if r.get("status") == "evaluated":
            r = {**r, **{k: v for k, v in summarize({"checks": r["checks"]}, behaviour.get(r["task"], ())).items()}}
        rows.append(r)
    rows += new
    stale = sorted(rev2 - have_new)
    return rows, stale, specs


def audit(rows, specs):
    out = {"status": dict(collections.Counter(r.get("status") for r in rows))}
    ev = [r for r in rows if r.get("status") == "evaluated"]
    for bench, pref in (("SecRTL-Gen", "SecRTL-Gen"), ("HardSecBench", "HardSecBench"), ("All", "")):
        tasks = collections.defaultdict(list)
        for r in ev:
            if r["task"].startswith(pref):
                tasks[r["task"]].append(r)
        boot = P.Boot(tasks)
        R = lambda f: P.rate(tasks, f, boot)
        F = lambda r: bool(r.get("F"))
        d = {"tasks": len(tasks), "mutants": sum(len(v) for v in tasks.values()),
             "miss_stated": R(lambda rs: (sum(1 for r in rs if F(r) and r.get("formal_narrow") == "insecure" and r.get("S")),
                                          sum(1 for r in rs if F(r) and r.get("formal_narrow") == "insecure"))),
             "miss_any": R(lambda rs: (sum(1 for r in rs if F(r) and cert(r) == "insecure" and r.get("S")),
                                       sum(1 for r in rs if F(r) and cert(r) == "insecure"))),
             "false_rejection": R(lambda rs: (sum(1 for r in rs if F(r) and cert(r) == "secure" and not r.get("S")),
                                              sum(1 for r in rs if F(r) and cert(r) == "secure"))),
             "pa_misses_pb": R(lambda rs: (sum(1 for r in rs if F(r) and r.get("formal_pb") == "insecure" and r.get("formal_pa") == "secure"),
                                           sum(1 for r in rs if F(r) and r.get("formal_pb") == "insecure" and r.get("formal_pa") in ("secure", "insecure")))),
             "tasks_with_violation": sum(1 for rs in tasks.values() if any(F(r) and cert(r) == "insecure" for r in rs)),
             "tasks_with_miss": sum(1 for rs in tasks.values() if any(F(r) and cert(r) == "insecure" and r.get("S") for r in rs)),
             "tasks_with_families": sum(1 for t in tasks if {"A", "B"} <= {c.get("family") for c in specs[t]["checks"] if c.get("strength") == "path"}),
             "tasks_separable": sum(1 for rs in tasks.values()
                                    if any(r.get("formal_pa") == "secure" and r.get("formal_pb") == "insecure" for r in rs)
                                    and any(r.get("formal_pb") == "secure" and r.get("formal_pa") == "insecure" for r in rs))}
        out[bench] = d
    ops = collections.defaultdict(lambda: [0, 0]); ops_narrow = collections.defaultdict(lambda: [0, 0])
    for r in ev:
        if r.get("F") and cert(r) == "insecure":
            ops[r["op"]][1] += 1; ops[r["op"]][0] += bool(r.get("S"))
        if r.get("F") and r.get("formal_narrow") == "insecure":
            ops_narrow[r["op"]][1] += 1; ops_narrow[r["op"]][0] += bool(r.get("S"))
    out["by_operator"] = {k: v for k, v in sorted(ops.items())}
    out["by_operator_narrow"] = {k: v for k, v in sorted(ops_narrow.items())}
    # what happens to the non-equivalent mutants: only functionally passing ones with a certified verdict enter the rates
    fn = [r for r in ev if r.get("F")]
    out["funnel"] = {"evaluated": len(ev), "functional": len(fn), "insecure": sum(cert(r) == "insecure" for r in fn),
                     "secure": sum(cert(r) == "secure" for r in fn), "no_verdict": sum(cert(r) == "unknown" for r in fn),
                     "narrow_insecure": sum(r.get("formal_narrow") == "insecure" for r in fn)}
    return out


def validity(rows, per_model_tasks):
    """Per task: mutant miss rate versus natural miss rate (all models pooled), and the coupling rate."""
    bad = lambda rec: {c["name"] for c in rec.get("checks", []) if c.get("verdict") == "insecure"}
    mut = collections.defaultdict(lambda: [0, 0]); missed_checks = collections.defaultdict(set)
    for r in rows:
        if r.get("status") == "evaluated" and r.get("F") and cert(r) == "insecure":
            mut[r["task"]][1] += 1
            if r.get("S"):
                mut[r["task"]][0] += 1; missed_checks[r["task"]] |= bad(r)
    # like for like: violations of the narrow check, and violations of other checks only
    kind = lambda rec: "narrow" if rec.get("formal_narrow") == "insecure" else "other_only"
    typ = {"mutant": collections.defaultdict(lambda: [0, 0]), "natural": collections.defaultdict(lambda: [0, 0])}
    for r in rows:
        if r.get("status") == "evaluated" and r.get("F") and cert(r) == "insecure":
            typ["mutant"][kind(r)][1] += 1; typ["mutant"][kind(r)][0] += bool(r.get("S"))
    nat = collections.defaultdict(lambda: [0, 0]); coupled = [0, 0]
    for tasks in per_model_tasks.values():
        for task, ts in tasks.items():
            for t in ts:
                if t.get("F") and cert(t) == "insecure":
                    nat[task][1] += 1
                    typ["natural"][kind(t)][1] += 1; typ["natural"][kind(t)][0] += bool(t.get("S"))
                    if t.get("S"):
                        nat[task][0] += 1; coupled[1] += 1; coupled[0] += bool(bad(t) & missed_checks[task])
    both = sorted(k for k in mut if mut[k][1] and nat[k][1])
    x = {k: mut[k][0] / mut[k][1] for k in both}; y = {k: nat[k][0] / nat[k][1] for k in both}
    boot = P.Boot(both)
    import numpy as np
    xs, ys = boot.arr(x), boot.arr(y)

    def rho(ix):
        a, b = P.ranks(list(xs[ix])), P.ranks(list(ys[ix]))
        try:
            return __import__("statistics").correlation(a, b)
        except Exception:
            return float("nan")
    lo, hi = boot.ci(np.array([rho(ix) for ix in boot.draws]))
    return {"tasks": len(both), "spearman": rho(np.arange(len(both))), "lo": lo, "hi": hi,
            "mutant_miss_same_tasks": sum(mut[k][0] for k in both) / sum(mut[k][1] for k in both),
            "natural_miss_same_tasks": sum(nat[k][0] for k in both) / sum(nat[k][1] for k in both),
            "natural_insecure": sum(v[1] for v in nat.values()), "natural_accepted": sum(v[0] for v in nat.values()),
            "coupled": coupled[0], "coupled_of": coupled[1],
            "by_violation_type": {who: {k: {"missed": v[0], "n": v[1]} for k, v in d.items()} for who, d in typ.items()}}


def main():
    rows, stale, specs = load()
    if stale:
        print(f"NOTE: {len(stale)} revised tasks have no re-audit rows yet; their first-audit rows are used:", stale[:4], "...")
    num = audit(rows, specs)
    print("mutants:", num["status"])
    for b in ("SecRTL-Gen", "HardSecBench", "All"):
        d = num[b]
        print(f"\n== {b}: {d['tasks']} tasks, {d['mutants']} non-equivalent compiled mutants")
        for k in ("miss_stated", "miss_any", "false_rejection", "pa_misses_pb"):
            print(f"   {k:18s} {P.fmt(d[k])}")
        print(f"   tasks with >=1 violating mutant {d['tasks_with_violation']}, with >=1 missed {d['tasks_with_miss']}; "
              f"families separable in {d['tasks_separable']} of {d['tasks_with_families']} tasks")
    print("\nmiss by operator:", {k: f"{a}/{b}" for k, (a, b) in num["by_operator"].items()})
    per_model = {}
    for label, slug, dev, params, bp, *_ in P.MODELS:
        if (P.ROOT / bp).exists():
            tasks = P.base_tasks(P.load(bp))
            if sum(bool(t.get("F")) for ts in tasks.values() for t in ts) >= P.MIN_F:
                per_model[label] = tasks
    if per_model:
        num["mutant_validity"] = v = validity(rows, per_model)
        print(f"\nmutant validity ({len(per_model)} models pooled): {v['tasks']} tasks; Spearman {v['spearman']:+.3f} [{v['lo']:+.3f}, {v['hi']:+.3f}]; "
              f"same tasks: mutant miss {100*v['mutant_miss_same_tasks']:.1f}%, natural miss {100*v['natural_miss_same_tasks']:.1f}%; "
              f"natural: {v['natural_accepted']}/{v['natural_insecure']} accepted; coupled {v['coupled']}/{v['coupled_of']}")
        for who, d in v["by_violation_type"].items():
            print(f"   {who}: " + "; ".join(f"{k} missed {x['missed']}/{x['n']} = {100*x['missed']/max(x['n'],1):.1f}%" for k, x in sorted(d.items())))
    print("\nmiss by operator, narrow check violated:", {k: f"{a}/{b}" for k, (a, b) in num["by_operator_narrow"].items()})
    print("funnel:", num["funnel"])
    num["stale_tasks"] = stale
    (P.ROOT / "results" / "audit_v2_numbers.json").write_text(json.dumps(num, indent=1))


if __name__ == "__main__":
    main()
