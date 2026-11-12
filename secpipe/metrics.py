"""Metrics for generation experiments.

Per final candidate:  F (functional TBs), S (security TBs), X = formal narrow verdict == 'secure'
  AP_tb     = F and S                         (what the benchmarks report as all-pass)
  AP_formal = F and X                         (all-pass under the sound oracle)
  false_secure = F and S and verdict=='insecure'  (reported secure by the benchmark, replay-confirmed insecure)
Strategy-level rates are means over conversations; 95% CIs by bootstrap over tasks.
Also: Kendall tau between strategy rankings by AP_tb and by AP_formal, and per-round trajectories
(share of F&S&insecure after each round) to expose testbench overfitting.
"""
import json, random, collections, itertools


def load(path):
    return [json.loads(l) for l in open(path) if l.strip()]


def flags(c):
    F, S = bool(c.get("F")), bool(c.get("S"))
    v = c.get("formal_narrow")
    return {"F": F, "S": S, "X": v == "secure", "insecure": v == "insecure", "vacuous": v == "vacuous",
            "AP_tb": F and S, "AP_formal": F and v == "secure", "false_secure": F and S and v == "insecure"}


def _boot(rows, key, B=5000, seed=0):
    by = collections.defaultdict(list)
    for r in rows:
        by[r["task"]].append(flags(r["final"])[key])
    ks = sorted(by); rng = random.Random(seed); vals = []
    for _ in range(B):
        xs = [x for k in (rng.choice(ks) for _ in ks) for x in by[k]]
        vals.append(sum(xs) / len(xs))
    vals.sort()
    return round(vals[int(.025 * B)], 3), round(vals[int(.975 * B) - 1], 3)


def kendall_tau(a, b):
    pairs = list(itertools.combinations(range(len(a)), 2))
    s = sum((1 if (a[i] - a[j]) * (b[i] - b[j]) > 0 else -1 if (a[i] - a[j]) * (b[i] - b[j]) < 0 else 0) for i, j in pairs)
    return s / len(pairs) if pairs else None


def summarize(path):
    rows = [r for r in load(path) if "final" in r]
    out = {"n_conversations": len(rows), "errors": sum(1 for r in load(path) if "error" in r), "strategies": {}}
    for st in sorted({r["strategy"] for r in rows}):
        rs = [r for r in rows if r["strategy"] == st]
        fl = [flags(r["final"]) for r in rs]
        m = {k: round(sum(f[k] for f in fl) / len(fl), 3) for k in fl[0]}
        m["n"] = len(rs)
        m["AP_tb_CI95"] = _boot(rs, "AP_tb"); m["AP_formal_CI95"] = _boot(rs, "AP_formal")
        m["false_secure_CI95"] = _boot(rs, "false_secure")
        ap_tb = [f["AP_tb"] for f in fl]
        m["false_secure_share_of_AP_tb"] = round(sum(f["false_secure"] for f in fl) / max(1, sum(ap_tb)), 3)
        maxr = max(len(r["trajectory"]) for r in rs)
        traj = []
        for k in range(maxr):
            fk = [flags(r["trajectory"][min(k, len(r["trajectory"]) - 1)]) for r in rs]
            traj.append({"round": k, "AP_tb": round(sum(f["AP_tb"] for f in fk) / len(fk), 3),
                         "AP_formal": round(sum(f["AP_formal"] for f in fk) / len(fk), 3),
                         "false_secure": round(sum(f["false_secure"] for f in fk) / len(fk), 3)})
        m["trajectory"] = traj
        m["tokens"] = sum(t["usage"].get("in", 0) + t["usage"].get("out", 0) for r in rs for t in r["trajectory"])
        out["strategies"][st] = m
    sts = list(out["strategies"])
    if len(sts) > 2:
        out["kendall_tau_AP_tb_vs_AP_formal"] = kendall_tau([out["strategies"][s]["AP_tb"] for s in sts],
                                                            [out["strategies"][s]["AP_formal"] for s in sts])
    # per-benchmark split
    out["by_bench"] = {}
    for bench in ("SecRTL-Gen", "HardSecBench"):
        rb = [r for r in rows if r["task"].startswith(bench)]
        if not rb:
            continue
        out["by_bench"][bench] = {}
        for st in sorted({r["strategy"] for r in rb}):
            fl = [flags(r["final"]) for r in rb if r["strategy"] == st]
            out["by_bench"][bench][st] = {k: round(sum(f[k] for f in fl) / len(fl), 3)
                                          for k in ("F", "S", "X", "AP_tb", "AP_formal", "false_secure", "vacuous")}
            out["by_bench"][bench][st]["n"] = len(fl)
    # Goodhart: best-of-k selection with the benchmark testbench as acceptance oracle
    out["selection_by_testbench"] = {st: selection_curve(rows, st) for st in sorted({r["strategy"] for r in rows})}
    # paired comparisons (same task, same sample index)
    out["paired"] = {}
    for a, b in (("cex_feedback", "tb_feedback"), ("cex_feedback", "vanilla"), ("tb_feedback", "vanilla"),
                 ("obligation_hint", "vanilla"), ("cex_feedback", "obligation_hint"),
                 ("obligation_cex", "obligation_hint"), ("obligation_cex", "cex_feedback"),
                 ("cex_trace_only", "cex_feedback"), ("cex_trace_only", "vanilla")):
        for key in ("AP_formal", "AP_tb", "false_secure"):
            d = paired_diff(rows, a, b, key)
            if d:
                out["paired"][f"{a} - {b} [{key}]"] = d
    return out


def selection_curve(rows, strategy, accept="AP_tb"):
    """Best-of-k selection with a proxy acceptance oracle (Goodhart analysis).
    For each task: sample k of the n final designs (exact average over all k-subsets); if any is accepted by
    `accept` (default: the benchmark testbenches, F and S), keep one accepted design uniformly at random.
    Returns, per k: acceptance probability, and P(kept design is replay-confirmed insecure | kept)
    (the 'shipped-insecure rate'), averaged over tasks with equal weight."""
    by = collections.defaultdict(list)
    for r in rows:
        if r["strategy"] == strategy:
            by[r["task"]].append(flags(r["final"]))
    if not by:
        return None
    n = min(len(v) for v in by.values())
    curve = []
    for k in range(1, n + 1):
        acc_t, ins_t, ins_w = [], [], []
        for task, fl in by.items():
            fl = fl[:n]
            subsets = list(itertools.combinations(range(n), k))
            acc, ins_sum, acc_cnt = 0, 0.0, 0
            for sub in subsets:
                A = [fl[i] for i in sub if fl[i][accept]]
                if A:
                    acc += 1; acc_cnt += 1
                    ins_sum += sum(f["insecure"] for f in A) / len(A)
            acc_t.append(acc / len(subsets))
            if acc_cnt:
                ins_t.append(ins_sum / acc_cnt)
        curve.append({"k": k, "P_accept": round(sum(acc_t) / len(acc_t), 3),
                      "P_insecure_given_accepted": round(sum(ins_t) / len(ins_t), 3) if ins_t else None,
                      "tasks_with_acceptance": len(ins_t)})
    return curve


def paired_diff(rows, a, b, key, B=5000, seed=0):
    """Mean difference a-b of a per-conversation flag over (task, sample) pairs present in both strategies,
    with a 95% bootstrap CI clustered by task."""
    ra = {(r["task"], r.get("sample")): flags(r["final"])[key] for r in rows if r["strategy"] == a}
    rb = {(r["task"], r.get("sample")): flags(r["final"])[key] for r in rows if r["strategy"] == b}
    common = sorted(set(ra) & set(rb))
    if not common:
        return None
    by = collections.defaultdict(list)
    for k in common:
        by[k[0]].append(ra[k] - rb[k])
    tasks = sorted(by); rng = random.Random(seed); vals = []
    for _ in range(B):
        xs = [x for t in (rng.choice(tasks) for _ in tasks) for x in by[t]]
        vals.append(sum(xs) / len(xs))
    vals.sort()
    mean = sum(ra[k] - rb[k] for k in common) / len(common)
    return {"n_pairs": len(common), "diff": round(mean, 3), "CI95": (round(vals[int(.025 * B)], 3), round(vals[int(.975 * B) - 1], 3))}
