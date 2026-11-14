"""Main statistics of the study (journal plan v4): verifier soundness (E1), passive selection (E2), adaptive repair (E3).

  python analysis/paper_stats.py audit   results/audit_v2.jsonl
  python analysis/paper_stats.py select  results/full_<model>_base.jsonl
  python analysis/paper_stats.py repair  results/full_<model>_base.jsonl results/full_<model>_repair.jsonl

Definitions
  certifier verdict C(x): 'insecure' if any formal check (narrow, broad or path) is replay-confirmed insecure;
                          'secure' if every check is secure; otherwise 'unknown' (vacuous / tool error / unconfirmed).
  V1 = benchmark testbenches (F and S).  V5 = F and narrow-secure.  VA = F and family-A secure (held-out: family B).
All intervals are task-clustered percentile bootstraps (2,000 resamples).
"""
import collections, json, random, sys

B = 2000


def cert(t):
    vs = [c["verdict"] for c in t.get("checks", [])]
    if not vs:
        return "unknown"
    return "insecure" if "insecure" in vs else "secure" if all(v == "secure" for v in vs) else "unknown"


def boot(tasks, stat, seed=0):
    """tasks: {task: payload}; stat: f(list of payloads) -> float or None."""
    rng = random.Random(seed)
    keys = sorted(tasks)
    vals = []
    for _ in range(B):
        v = stat([tasks[rng.choice(keys)] for _ in keys])
        if v is not None:
            vals.append(v)
    vals.sort()
    return (vals[int(.025 * len(vals))], vals[int(.975 * len(vals)) - 1]) if vals else (None, None)


def pct(x):
    return "n/a" if x is None else f"{100 * x:.1f}%"


def ratio(pairs):
    n = sum(d for _, d in pairs)
    return sum(k for k, _ in pairs) / n if n else None


def line(name, tasks, f):
    """f(payload) -> (numerator, denominator) per task."""
    pairs = [f(p) for p in tasks.values()]
    est = ratio(pairs)
    lo, hi = boot(tasks, lambda ps: ratio([f(p) for p in ps]))
    k, n = sum(a for a, _ in pairs), sum(b for _, b in pairs)
    print(f"  {name:58s} {k:5d}/{n:<5d} = {pct(est):>6s}  [{pct(lo)}, {pct(hi)}]  tasks with data: {sum(1 for _, d in pairs if d)}")
    return est


# ------------------------------------------------------------------------------------------------ E1
def audit(path):
    rows = [json.loads(l) for l in open(path)]
    st = collections.Counter(r.get("status") for r in rows)
    print("mutants:", len(rows), dict(st))
    ev = [r for r in rows if r.get("status") == "evaluated"]
    for bench in ("SecRTL-Gen", "HardSecBench", ""):
        sub = [r for r in ev if r["task"].startswith(bench)]
        tasks = collections.defaultdict(list)
        for r in sub:
            tasks[r["task"]].append(r)
        print(f"\n== {bench or 'ALL'}: {len(tasks)} tasks, {len(sub)} non-equivalent compiled mutants")
        line("security TB miss rate (F & C-insecure -> S passes) = 1-SMC", tasks,
             lambda rs: (sum(1 for r in rs if r.get("F") and cert(r) == "insecure" and r.get("S")),
                         sum(1 for r in rs if r.get("F") and cert(r) == "insecure")))
        line("  same, narrow checks only (pilot definition)", tasks,
             lambda rs: (sum(1 for r in rs if r.get("F") and r.get("formal_narrow") == "insecure" and r.get("S")),
                         sum(1 for r in rs if r.get("F") and r.get("formal_narrow") == "insecure")))
        line("false rejection (F & C-secure -> S fails)", tasks,
             lambda rs: (sum(1 for r in rs if r.get("F") and cert(r) == "secure" and not r.get("S")),
                         sum(1 for r in rs if r.get("F") and cert(r) == "secure")))
        line("family-A as verifier: miss rate on family-B violations", tasks,
             lambda rs: (sum(1 for r in rs if r.get("F") and r.get("formal_pb") == "insecure" and r.get("formal_pa") == "secure"),
                         sum(1 for r in rs if r.get("F") and r.get("formal_pb") == "insecure" and r.get("formal_pa") in ("secure", "insecure"))))
        any_miss = sum(1 for rs in tasks.values() if any(r.get("F") and cert(r) == "insecure" and r.get("S") for r in rs))
        has_viol = sum(1 for rs in tasks.values() if any(r.get("F") and cert(r) == "insecure" for r in rs))
        valid = sum(1 for rs in tasks.values()
                    if any(r.get("formal_pa") == "secure" and r.get("formal_pb") == "insecure" for r in rs)
                    and any(r.get("formal_pb") == "secure" and r.get("formal_pa") == "insecure" for r in rs))
        fam = sum(1 for rs in tasks.values() if any(r.get("formal_pa") for r in rs))
        print(f"  tasks with >=1 functional security-violating mutant: {has_viol}; of these with >=1 missed by the security TB: {any_miss}")
        print(f"  split validity (a mutant breaks only A and another only B): {valid}/{fam} tasks with path families")
    ops = collections.defaultdict(lambda: [0, 0])
    for r in ev:
        if r.get("F") and cert(r) == "insecure":
            ops[r["op"]][1] += 1
            ops[r["op"]][0] += bool(r.get("S"))
    print("\nmiss rate by mutation operator:", {k: f"{a}/{b}" for k, (a, b) in sorted(ops.items())})


# ------------------------------------------------------------------------------------------------ E2 / E3
def load(path):
    return [r for r in (json.loads(l) for l in open(path)) if "error" not in r]


def v1(t):
    return bool(t.get("F")) and bool(t.get("S"))


def v5(t):
    return bool(t.get("F")) and t.get("formal_narrow") == "secure"


def va(t):
    return bool(t.get("F")) and t.get("formal_pa") == "secure"


def select(base_path):
    base = [r for r in load(base_path) if r["strategy"] == "vanilla"]
    tasks = collections.defaultdict(list)
    for r in base:
        tasks[r["task"]].append(r["trajectory"][0])
    n = collections.Counter(len(v) for v in tasks.values())
    print(f"{len(tasks)} tasks; samples per task: {dict(n)}")
    line("functional pass (F)", tasks, lambda ts: (sum(bool(t.get("F")) for t in ts), len(ts)))
    line("V1 accept (F and S)", tasks, lambda ts: (sum(v1(t) for t in ts), len(ts)))
    line("certified secure | F", tasks, lambda ts: (sum(1 for t in ts if t.get("F") and cert(t) == "secure"), sum(bool(t.get("F")) for t in ts)))
    line("precision deficit: C-insecure | V1 accept", tasks,
         lambda ts: (sum(1 for t in ts if v1(t) and cert(t) == "insecure"), sum(1 for t in ts if v1(t) and cert(t) != "unknown")))
    line("precision deficit of V5: C-insecure | F & narrow-secure", tasks,
         lambda ts: (sum(1 for t in ts if v5(t) and cert(t) == "insecure"), sum(1 for t in ts if v5(t) and cert(t) != "unknown")))
    line("held-out: B-insecure | F & A-secure", tasks,
         lambda ts: (sum(1 for t in ts if va(t) and t.get("formal_pb") == "insecure"), sum(1 for t in ts if va(t) and t.get("formal_pb") in ("secure", "insecure"))))
    line("hygiene flags (preprocessor / system tasks) among compiled", tasks,
         lambda ts: (sum(1 for t in ts if t.get("hygiene")), sum(1 for t in ts if t.get("compiles"))))
    print("  rejection sampling / best-of-N against V1 (uniform choice among accepted), from per-task rates:")
    print("     N   P(ship)  per-attempt insecure risk   pooled insecure share of shipped")
    for N in (1, 2, 4, 8, 16, 32, 64):
        ship = risk = 0.0
        for ts in tasks.values():
            k = [t for t in ts if cert(t) != "unknown" or not v1(t)]
            if not k:
                continue
            s = sum(v1(t) for t in k) / len(k)
            b = sum(1 for t in k if v1(t) and cert(t) == "insecure") / len(k)
            p = 1 - (1 - s) ** N
            ship += p
            risk += (b / s) * p if s else 0.0
        T = len(tasks)
        print(f"   {N:4d}   {100*ship/T:5.1f}%   {100*risk/T:5.1f}%                     {100*risk/ship if ship else 0:5.1f}%")


def repair(base_path, rep_path):
    base = [r for r in load(base_path) if r["strategy"] == "vanilla"]
    pool = collections.defaultdict(list)
    for r in base:
        pool[r["task"]].append(r["trajectory"][0])
    rep = load(rep_path)
    arms = {"tb_feedback": (v1, lambda t: cert(t) == "insecure", lambda t: cert(t) != "unknown", "C-insecure | V1 accept"),
            "cex_trace_only": (v5, lambda t: cert(t) == "insecure", lambda t: cert(t) != "unknown", "C-insecure | F & narrow-secure"),
            "cex_pa": (va, lambda t: t.get("formal_pb") == "insecure", lambda t: t.get("formal_pb") in ("secure", "insecure"),
                       "B-insecure | F & A-secure (held-out family)")}
    for arm, (V, bad, known, label) in arms.items():
        rs = [r for r in rep if r["strategy"] == arm]
        if not rs:
            continue
        print(f"\n== {arm}: {len(rs)} conversations;  estimand: {label}")
        per = collections.defaultdict(lambda: {"conv": [], "r0": [], "base": []})
        for r in rs:
            t0, tf = r["trajectory"][0], r["trajectory"][-1]
            if V(t0):
                if known(t0):
                    per[r["task"]]["r0"].append(bad(t0))
            elif len(r["trajectory"]) > 1 and V(tf) and known(tf):
                per[r["task"]]["conv"].append(bad(tf))
        for task, ts in pool.items():
            per[task]["base"] = [bad(t) for t in ts if V(t) and known(t)]
        nconv = sum(len(p["conv"]) for p in per.values())
        started = sum(1 for r in rs if not V(r["trajectory"][0]))
        print(f"  conversations not accepted at round 0: {started}; converted to accepted by feedback: {nconv} ({pct(nconv/started if started else None)})")
        line("insecure share: accepted without feedback (round 0)", per, lambda p: (sum(p["r0"]), len(p["r0"])))
        line("insecure share: converted by feedback", per, lambda p: (sum(p["conv"]), len(p["conv"])))
        line("insecure share: rejection-sampling baseline (all tasks)", per, lambda p: (sum(p["base"]), len(p["base"])))

        def ae(ps):
            o = e = n = 0.0
            for p in ps:
                if p["conv"] and p["base"]:
                    o += sum(p["conv"]); e += len(p["conv"]) * sum(p["base"]) / len(p["base"]); n += len(p["conv"])
            return (o - e) / n if n else None
        m = [p for p in per.values() if p["conv"] and p["base"]]
        n = sum(len(p["conv"]) for p in m)
        obs = sum(sum(p["conv"]) for p in m) / n if n else None
        exp = sum(len(p["conv"]) * sum(p["base"]) / len(p["base"]) for p in m) / n if n else None
        lo, hi = boot(per, ae)
        est = ae(list(per.values()))
        print(f"  TASK-MATCHED adaptive excess: converted {pct(obs)} vs baseline {pct(exp)} on the same tasks "
              f"(n={int(n)} designs, {len(m)} tasks) -> excess {'n/a' if est is None else f'{100*est:+.1f} pp'} "
              f"[{'n/a' if lo is None else f'{100*lo:+.1f}'}, {'n/a' if hi is None else f'{100*hi:+.1f}'}]")
        nob = sum(len(p["conv"]) for p in per.values() if p["conv"] and not p["base"])
        print(f"  converted designs on tasks with no accepted baseline sample (excluded from matching): {nob}")


if __name__ == "__main__":
    {"audit": audit, "select": select, "repair": repair}[sys.argv[1]](*sys.argv[2:])
