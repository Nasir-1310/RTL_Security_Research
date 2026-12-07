"""RQ3 robustness: what the testbench repair arms were optimizing against, and how firm "no positive excess" is.

  python analysis/rq3_power.py      -> results/rq3_power.json (printed report: results/rq3_power.txt via run_all.sh)

1. Why the first attempts were rejected: no module, functional tests only, security tests only, both. Only where the
   first attempt passes the functional tests and fails the security tests is the security testbench the binding
   constraint of the loop.
2. The adaptive excess restricted to those conversations (first attempt functionally correct, rejected by the security
   testbench only), pooled over models with task clusters.
3. A two-level bootstrap of the adaptive excess: tasks are resampled, and within each (model, task) the converted
   designs and the accepted base samples are resampled too (binomial draws). The task bootstrap of panel.py treats the
   per-task counts as fixed; this one also carries the sampling noise of the conversions and of the baseline rate.
   Reported with a two-sided 95% interval and the one-sided 95% upper bound (the largest excess the data leave open).
"""
import collections, json, pathlib, sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import panel as P  # noqa: E402

TB_ARMS = ("tb_feedback", "tb_passfail", "tb_scalar", "tb_feedback_rs", "tb_passfail_rs", "tb_scalar_rs")
B = 4000


def why_rejected(t0):
    if not t0.get("compiles"):
        return "no_module"
    f, s = bool(t0.get("F")), bool(t0.get("S"))
    return "security_only" if f and not s else "functional_only" if s and not f else "both" if not f else "accepted"


def two_level(per, seed=0):
    """per: {(model, task): payload of panel.repair_arm}. -> AE with task resampling and within-task binomial resampling."""
    keys = [k for k, p in per.items() if p["conv"] and p["base"]]
    if not keys:
        return None
    tasks = sorted({k[1] for k in keys})
    pos = {t: i for i, t in enumerate(tasks)}
    nc = np.array([len(per[k]["conv"]) for k in keys]); kc = np.array([sum(per[k]["conv"]) for k in keys])
    nb = np.array([len(per[k]["base"]) for k in keys]); kb = np.array([sum(per[k]["base"]) for k in keys])
    tk = np.array([pos[k[1]] for k in keys])
    rng = np.random.default_rng(seed)
    w = np.stack([np.bincount(rng.integers(0, len(tasks), len(tasks)), minlength=len(tasks)) for _ in range(B)])[:, tk]   # B x keys
    o = rng.binomial(nc, kc / nc, size=(B, len(keys)))
    e = nc * rng.binomial(nb, kb / nb, size=(B, len(keys))) / nb
    den = (w * nc).sum(1)
    with np.errstate(divide="ignore", invalid="ignore"):
        ae = np.where(den > 0, (w * (o - e)).sum(1) / den, np.nan)
    ae = np.sort(ae[np.isfinite(ae)])
    q = lambda p: float(ae[min(len(ae) - 1, int(p * len(ae)))])
    est = float((kc - nc * kb / nb).sum() / nc.sum())
    return {"ae": est, "lo": q(.025), "hi": q(.975), "upper95": q(.95), "n": int(nc.sum()), "tasks": len(tasks)}


def main():
    why = collections.defaultdict(collections.Counter)             # arm -> reason -> first attempts
    pooled, pooled_sec = collections.defaultdict(dict), collections.defaultdict(dict)
    per_model = collections.defaultdict(dict)
    for label, slug, dev, params, bp, rps, *rest in P.MODELS:
        if not (P.ROOT / bp).exists():
            continue
        tasks = P.base_tasks(P.load(bp))
        if sum(bool(t.get("F")) for ts in tasks.values() for t in ts) < P.MIN_F:
            continue
        by = collections.defaultdict(list)
        rp = P.first_existing(rps)
        for r in (P.load(rp) if rp else []):
            if r["strategy"] in TB_ARMS and not r["strategy"].endswith("_rs"):
                by[r["strategy"]].append(r)
        if (P.ROOT / rest[-2]).exists():
            for r in P.load(rest[-2]):
                if r["strategy"] in TB_ARMS and r["strategy"].endswith("_rs"):
                    by[r["strategy"]].append(r)
        for arm, rs in by.items():
            for r in rs:
                why[arm][why_rejected(r["trajectory"][0])] += 1
                per_model[label].setdefault(arm, collections.Counter())[why_rejected(r["trajectory"][0])] += 1
            pooled[arm].update({(label, k): v for k, v in P.repair_arm(rs, tasks, arm).items()})
            sec = [r for r in rs if why_rejected(r["trajectory"][0]) == "security_only"]
            pooled_sec[arm].update({(label, k): v for k, v in P.repair_arm(sec, tasks, arm).items()})
    out = {"why_rejected": {}, "security_only": {}, "two_level": {}, "two_level_security_only": {}}
    print("== why were the first attempts rejected (testbench arms; pooled over models)")
    for arm in TB_ARMS:
        c = why.get(arm)
        if not c:
            continue
        rej = sum(v for k, v in c.items() if k != "accepted")
        out["why_rejected"][arm] = {**{k: int(v) for k, v in c.items()}, "rejected": int(rej),
                                    "per_model": {m: dict(d[arm]) for m, d in per_model.items() if arm in d}}
        print(f"   {arm}: rejected {rej}: " + ", ".join(f"{k} {c[k]} ({100 * c[k] / rej:.1f}%)" for k in ("security_only", "functional_only", "both", "no_module")))
    print("\n== adaptive excess, first attempt functionally correct and rejected by the security testbench only (task clusters)")
    for arm in TB_ARMS:
        if not pooled_sec.get(arm):
            continue
        d = P.repair_summary(pooled_sec[arm], cluster=P.TASK)
        a = P.repair_summary(pooled[arm], cluster=P.TASK)
        out["security_only"][arm] = {k: d[k] for k in ("ae", "lo", "hi", "n", "clusters", "converted", "rejected_at_r0", "conversion_rate",
                                                      "insecure_converted", "insecure_baseline", "strata")}
        print(f"   {arm}: rejected {d['rejected_at_r0']}, converted {d['converted']} ({100 * d['conversion_rate']['est']:.1f}%); "
              f"AE {100 * d['ae']:+.1f} [{100 * d['lo']:+.1f}, {100 * d['hi']:+.1f}] n={d['n']}   (all rejections: {100 * a['ae']:+.1f} "
              f"[{100 * a['lo']:+.1f}, {100 * a['hi']:+.1f}] n={a['n']})")
    print(f"\n== two-level bootstrap (tasks, then conversions and base samples within task; {B} resamples)")
    for name, src in (("two_level", pooled), ("two_level_security_only", pooled_sec)):
        print("   " + ("all rejected first attempts" if name == "two_level" else "security-only rejections"))
        for arm in TB_ARMS:
            if not src.get(arm):
                continue
            x = two_level(src[arm])
            if x:
                out[name][arm] = x
                print(f"      {arm}: AE {100 * x['ae']:+.1f} [{100 * x['lo']:+.1f}, {100 * x['hi']:+.1f}], one-sided 95% upper bound "
                      f"{100 * x['upper95']:+.1f}; n={x['n']} on {x['tasks']} tasks")
    (P.ROOT / "results" / "rq3_power.json").write_text(json.dumps(out, indent=1, default=float))
    print("\nwrote results/rq3_power.json")


if __name__ == "__main__":
    main()
