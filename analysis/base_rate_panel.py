"""Across models: insecure base rate b versus natural false-acceptance rate FAR of the benchmark security testbench
(README plan S1, extended to the free model panel).

1. Pooled per model (all tasks).
2. Task-matched: only tasks on which every model has at least MIN_INS insecure and MIN_SEC secure functional designs
   with a certified verdict, so a different task mix cannot create the relation.
3. Within task: for each such task, the Spearman correlation across models of b_t and FAR_t; the median over tasks and
   the share of tasks with a negative correlation (sign test against 1/2).
Spearman p-values are exact permutation tests over the models.

Usage (from the repository root): python analysis/base_rate_panel.py
"""
import collections, itertools, math, os, statistics as st, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paper_figs as pf  # noqa: E402
from paper_stats import cert  # noqa: E402
from e2_panel import PANEL  # noqa: E402

EXCLUDE = {"OLMo-3-7B"}          # 53 functional designs: too few
MIN_INS, MIN_SEC = 3, 3


def per_task(path):
    c = collections.defaultdict(collections.Counter)
    for r in pf.load(path):
        if r["strategy"] != "vanilla":
            continue
        t = r["trajectory"][0]
        if not t.get("compiles") or not t.get("F"):
            continue
        v = cert(t)
        if v == "unknown":
            continue
        ins = v == "insecure"
        c[r["task"]]["ins" if ins else "sec"] += 1
        c[r["task"]]["acc_ins" if ins else "acc_sec"] += bool(t.get("S"))
    return c


def bf(cs):
    ins = sum(c["ins"] for c in cs); sec = sum(c["sec"] for c in cs)
    return ins / (ins + sec), sum(c["acc_ins"] for c in cs) / ins


def ranks(x):
    s = sorted(x)
    return [s.index(v) + 1 + (s.count(v) - 1) / 2 for v in x]


def spearman(a, b):
    rho = st.correlation(ranks(a), ranks(b))
    ra = ranks(a); n = c = 0
    for p in itertools.permutations(ranks(b)):
        n += 1; c += abs(st.correlation(ra, list(p))) >= abs(rho) - 1e-12
    return rho, c / n


def main():
    data = {m: per_task(p) for m, p in PANEL.items() if m not in EXCLUDE and (pf.ROOT / p).exists()}
    models = list(data)
    print(f"models: {len(models)}")
    b, f = zip(*(bf(data[m].values()) for m in models))
    rho, p = spearman(b, f)
    print("1. pooled over all tasks")
    for m, x, y in zip(models, b, f):
        print(f"   {m:22s} b={x:.3f} FAR={y:.3f}")
    print(f"   Spearman rho={rho:+.3f} (exact p={p:.4f}); Pearson r={st.correlation(b, f):+.3f}")
    # 2. indirect standardisation: FAR expected from each model's task mix (per-task FAR pooled over all models)
    tasks = set().union(*(set(d) for d in data.values()))
    far_t = {}
    for t in tasks:
        ins = sum(data[m][t]["ins"] for m in models)
        far_t[t] = sum(data[m][t]["acc_ins"] for m in models) / ins if ins else None
    exp, exc = [], []
    print("2. task mix versus within-task part (indirect standardisation)")
    for m, x, y in zip(models, b, f):
        d = data[m]
        ins = sum(c["ins"] for t, c in d.items() if far_t[t] is not None)
        e = sum(c["ins"] * far_t[t] for t, c in d.items() if far_t[t] is not None) / ins
        exp.append(e); exc.append(y - e)
        print(f"   {m:22s} FAR observed={y:.3f} expected from task mix={e:.3f} within-task excess={y - e:+.3f}")
    for name, v in (("expected FAR (task mix)", exp), ("within-task FAR excess", exc)):
        r, p = spearman(b, v)
        print(f"   b vs {name}: Spearman rho={r:+.3f} (exact p={p:.4f}); Pearson r={st.correlation(b, v):+.3f}")
    # 3. within task, across the models that have enough designs on that task
    rs = []
    for t in tasks:
        ms = [m for m in models if data[m][t]["ins"] >= MIN_INS and data[m][t]["sec"] >= MIN_SEC]
        if len(ms) < 4:
            continue
        bt = [data[m][t]["ins"] / (data[m][t]["ins"] + data[m][t]["sec"]) for m in ms]
        ft = [data[m][t]["acc_ins"] / data[m][t]["ins"] for m in ms]
        if len(set(bt)) > 1 and len(set(ft)) > 1:
            rs.append(st.correlation(ranks(bt), ranks(ft)))
    neg = sum(r < 0 for r in rs); n = len(rs)
    sign_p = sum(math.comb(n, k) for k in range(neg, n + 1)) / 2 ** n if n else float("nan")
    print(f"3. within task (tasks with >= 4 models having >= {MIN_INS} insecure and >= {MIN_SEC} secure designs): "
          f"{n} tasks; median rho={st.median(rs):+.3f}; negative in {neg}/{n} (one-sided sign test p={sign_p:.4f})"
          if n else "3. within task: no task qualifies")


if __name__ == "__main__":
    main()
