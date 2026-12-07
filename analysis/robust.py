"""Robustness of the headline numbers (oracle revision 2).

  python analysis/robust.py      -> results/robust_numbers.json and a text report

  concentration   how the test-accepted insecure designs are distributed over tasks; the pooled precision deficit without
                  the top tasks, per benchmark, on the tasks that every model sampled, and without the development tasks
  coupling        the model-level association between the insecure base rate b and the natural false-acceptance rate:
                  task-bootstrap interval, developer-level points, within and without the Qwen models, without the top task
  unmatched       converted designs on tasks where the model itself has no accepted base sample: a baseline from the
                  accepted base samples of the other models on the same task
  cex_sensitivity the counterexample arm without the tasks whose specifications changed in the adjudication
  no_verdict      functionally passing, well-formed designs without a certified verdict, by cause
All intervals: 95% task-clustered percentile bootstrap (the draws of analysis/panel.py).
"""
import collections, json, pathlib, statistics, sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import panel as P  # noqa: E402
from paper_stats import cert  # noqa: E402
from secpipe import spec as specmod  # noqa: E402

DEV = set(json.loads((P.ROOT / "specs" / "dev_tasks.json").read_text())["tasks"])
TOP = (1, 3, 10)


def bench(task):
    return task.split("/")[0]


def changed_tasks():
    adj = (P.ROOT / "specs" / "ADJUDICATION.md").read_text(encoding="utf-8")
    return {l.split("|")[1].strip() for l in adj.splitlines() if l.startswith("| ") and "Task" not in l and "---" not in l}


def spearman(a, b):
    return statistics.correlation(P.ranks(a), P.ranks(b)) if len(set(a)) > 1 and len(set(b)) > 1 else float("nan")


# ------------------------------------------------------------------------------------------------ concentration
def concentration(cnt, models):
    ins, known = collections.Counter(), collections.Counter()
    hit = collections.defaultdict(set)
    for (m, t), c in cnt.items():
        ins[t] += c["v1_insecure"]; known[t] += c["v1_known"]
        if c["v1_insecure"]:
            hit[t].add(m)
    order = sorted(ins, key=lambda t: (-ins[t], t))
    total = sum(ins.values())
    cum = np.cumsum([ins[t] for t in order]) / total
    out = {"accepted_insecure": total, "tasks_with_any": sum(1 for t in order if ins[t]),
           "top_share": {str(k): float(cum[k - 1]) for k in TOP},
           "tasks_for_half": int(np.searchsorted(cum, 0.5) + 1), "tasks_for_80": int(np.searchsorted(cum, 0.8) + 1),
           "top_tasks": [{"task": t, "accepted_insecure": ins[t], "accepted": known[t], "models": len(hit[t]), "development": t in DEV}
                         for t in order[:10]],
           "all": P.pooled_rates(cnt)}
    print(f"test-accepted insecure designs: {total} on {out['tasks_with_any']} tasks; top 1/3/10 tasks hold "
          + "/".join(f"{100 * out['top_share'][str(k)]:.1f}%" for k in TOP) + f"; half on {out['tasks_for_half']} tasks, 80% on {out['tasks_for_80']}")
    for d in out["top_tasks"]:
        print(f"   {d['accepted_insecure']:4d} of {d['accepted']:4d} accepted, {d['models']} models{' (development task)' if d['development'] else ''}  {d['task']}")
    out["without_top"] = {}
    for k in TOP:
        drop = set(order[:k])
        out["without_top"][str(k)] = x = P.pooled_rates(cnt, keep=lambda key: key[1] not in drop)
        print(f"   without the top {k:2d} task(s): pooled deficit {P.fmt(x['deficit_V1'])}; FAR {P.fmt(x['FAR'])}")
    out["by_benchmark"] = {}
    for b in ("SecRTL-Gen", "HardSecBench"):
        out["by_benchmark"][b] = x = P.pooled_rates(cnt, keep=lambda key: bench(key[1]) == b)
        top_b = next(t for t in order if bench(t) == b)
        y = P.pooled_rates(cnt, keep=lambda key: bench(key[1]) == b and key[1] != top_b)
        x["without_top_task"] = y["deficit_V1"]
        print(f"   {b}: {x['tasks']} tasks; deficit {P.fmt(x['deficit_V1'])}; without its top task {P.fmt(y['deficit_V1'])}; FAR {P.fmt(x['FAR'])}; "
              f"b {P.fmt(x['b'])}; not a netlist {P.fmt(x['nonsynth_given_F'])}")
    common = set.intersection(*(set(t for (m, t) in cnt if m == mm) for mm in models))
    out["common_tasks"] = x = P.pooled_rates(cnt, keep=lambda key: key[1] in common)
    print(f"   tasks sampled by every model ({len(common)}): deficit {P.fmt(x['deficit_V1'])}; FAR {P.fmt(x['FAR'])}; b {P.fmt(x['b'])}")
    out["without_development_tasks"] = x = P.pooled_rates(cnt, keep=lambda key: key[1] not in DEV)
    out["development_tasks"] = y = P.pooled_rates(cnt, keep=lambda key: key[1] in DEV)
    print(f"   without the {len(DEV)} development tasks ({x['tasks']} tasks): deficit {P.fmt(x['deficit_V1'])}; FAR {P.fmt(x['FAR'])}; b {P.fmt(x['b'])}")
    print(f"   development tasks only: deficit {P.fmt(y['deficit_V1'])}; FAR {P.fmt(y['FAR'])}; b {P.fmt(y['b'])}")
    # mean of the per-task deficits (every task with an accepted design counts once)
    tasks = sorted(t for t in known if known[t])
    boot = P.Boot(tasks)
    d = np.array([ins[t] / known[t] for t in tasks])
    lo, hi = boot.ci(d[boot.draws].mean(1))
    out["per_task_mean_deficit"] = {"est": float(d.mean()), "lo": lo, "hi": hi, "tasks": len(tasks),
                                    "tasks_zero": int((d == 0).sum()), "tasks_one": int((d == 1).sum())}
    print(f"   mean of per-task deficits over {len(tasks)} tasks with an accepted design: {100 * d.mean():.1f}% [{100 * lo:.1f}, {100 * hi:.1f}]; "
          f"{int((d == 0).sum())} tasks at 0, {int((d == 1).sum())} at 1")
    # per model: how much of its deficit sits on its own three top tasks
    out["per_model"] = {}
    for m in models:
        mine = {k: v for k, v in cnt.items() if k[0] == m}
        o = sorted(mine, key=lambda k: -mine[k]["v1_insecure"])[:3]
        tot = sum(v["v1_insecure"] for v in mine.values())
        x = P.pooled_rates(mine, keep=lambda key: key not in set(o))
        out["per_model"][m] = {"top3_share": sum(mine[k]["v1_insecure"] for k in o) / max(tot, 1), "deficit_without_top3": x["deficit_V1"],
                               "deficit": P.pooled_rates(mine)["deficit_V1"]}
        print(f"   {m:22s} top three tasks hold {100 * out['per_model'][m]['top3_share']:.0f}% of its accepted insecure designs; "
              f"deficit {100 * out['per_model'][m]['deficit']['est']:.1f}% -> {100 * x['deficit_V1']['est']:.1f}% without them")
    return out, order


# ------------------------------------------------------------------------------------------------ coupling
def coupling(cnt, models, developer, order):
    def points(keep=lambda k: True, group=lambda m: m):
        agg = collections.defaultdict(collections.Counter)
        for (m, t), c in cnt.items():
            if keep((m, t)):
                agg[group(m)].update({k: c[k] for k in ("insecure", "known", "v1_insecure")})
        g = sorted(agg)
        return g, [agg[x]["insecure"] / agg[x]["known"] for x in g], [agg[x]["v1_insecure"] / max(agg[x]["insecure"], 1) for x in g], \
            [agg[x]["v1_insecure"] / agg[x]["known"] for x in g]

    def stat(keep=lambda k: True, group=lambda m: m):
        g, b, far, joint = points(keep, group)
        rho, p = P.spearman_exact(b, far)
        rj, pj = P.spearman_exact(b, joint)
        return {"n": len(g), "spearman": rho, "p_exact": p, "joint_spearman": rj, "joint_p_exact": pj,
                "points": {x: {"b": bb, "FAR": ff} for x, bb, ff in zip(g, b, far)}}
    out = {"models": stat()}
    # task bootstrap of the model-level Spearman correlation
    tasks = sorted({t for _, t in cnt})
    boot = P.Boot(tasks)
    arr = {m: {k: np.array([cnt.get((m, t), {}).get(k, 0) for t in tasks], dtype=float)[boot.draws].sum(1) for k in ("insecure", "known", "v1_insecure")}
           for m in models}
    rhos = []
    for i in range(P.B):
        b = [arr[m]["insecure"][i] / max(arr[m]["known"][i], 1) for m in models]
        f = [arr[m]["v1_insecure"][i] / max(arr[m]["insecure"][i], 1) for m in models]
        rhos.append(spearman(b, f))
    lo, hi = boot.ci(np.array(rhos))
    out["models"]["task_bootstrap"] = {"lo": lo, "hi": hi, "share_negative": float(np.mean(np.array(rhos) < 0))}
    out["developers"] = stat(group=lambda m: developer[m])
    qwen = {m for m in models if developer[m] == "Alibaba"}
    out["qwen_only"] = stat(keep=lambda k: k[0] in qwen)
    out["without_qwen"] = stat(keep=lambda k: k[0] not in qwen)
    out["without_top_task"] = stat(keep=lambda k: k[1] != order[0])
    x = out["models"]
    print(f"\nb versus FAR across {x['n']} models: Spearman {x['spearman']:+.2f} (exact p = {x['p_exact']:.3f}); task bootstrap "
          f"[{lo:+.2f}, {hi:+.2f}], negative in {100 * out['models']['task_bootstrap']['share_negative']:.1f}% of the resamples; "
          f"joint rate (accepted insecure per functional design) {x['joint_spearman']:+.2f} (p = {x['joint_p_exact']:.3f})")
    for k in ("developers", "qwen_only", "without_qwen", "without_top_task"):
        y = out[k]
        print(f"   {k:17s} n = {y['n']}: Spearman {y['spearman']:+.2f} (exact p = {y['p_exact']:.3f})")
    far = [p["FAR"] for p in x["points"].values()]
    out["far_range"] = {"min": min(far), "max": max(far), "ratio": max(far) / min(far)}
    return out


# ------------------------------------------------------------------------------------------------ repair
def unmatched(per_model, repairs):
    """Converted designs on (model, task) pairs without an accepted base sample of that model: compare with the accepted
    base samples of the other models on the task."""
    out = {}
    for arm in P.ARMS:
        acc, bad, known = P.VERIFIERS[P.ARMS[arm]]
        xbase = collections.defaultdict(dict)           # task -> model -> [bad?, ...] over accepted base samples with a verdict
        for m, tasks in per_model.items():
            for t, ts in tasks.items():
                v = [bad(x) for x in ts if acc(x) and known(x)]
                if v:
                    xbase[t][m] = v
        parts, none = {}, [0, 0]
        for m, by_arm in repairs.items():
            if not by_arm.get(arm):
                continue
            per = P.repair_arm(by_arm[arm], per_model[m], arm)
            for t, p in per.items():
                if p["conv"] and not p["base"]:
                    other = [x for mm, v in xbase.get(t, {}).items() if mm != m for x in v]
                    if other:
                        parts[(m, t)] = (sum(p["conv"]), len(p["conv"]) * sum(other) / len(other), len(p["conv"]))
                    else:
                        none[0] += sum(p["conv"]); none[1] += len(p["conv"])
        if not parts and not none[1]:
            continue
        boot = P.Boot(parts, cluster=P.TASK) if parts else None
        n = sum(v[2] for v in parts.values())
        d = {"n": n, "no_baseline": {"k": none[0], "n": none[1]}}
        if n:
            so, se, sn = (boot.sums({k: v[i] for k, v in parts.items()}) for i in range(3))
            with np.errstate(divide="ignore", invalid="ignore"):
                lo, hi = boot.ci(np.where(sn > 0, (so - se) / sn, np.nan))
            o, e = sum(v[0] for v in parts.values()), sum(v[1] for v in parts.values())
            d.update({"observed": o / n, "expected": e / n, "ae": (o - e) / n, "lo": lo, "hi": hi})
            print(f"   {arm:15s} unmatched conversions with a cross-model baseline: n = {n}; observed {100 * o / n:.1f}%, expected {100 * e / n:.1f}%, "
                  f"excess {100 * (o - e) / n:+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}]; no accepted base sample of any model: "
                  f"{none[0]}/{none[1]} insecure")
        out[arm] = d
    return out


def separable_excess(per_model, repairs):
    """Held-out excess of the P_A counterexample arm on P_B, restricted to the tasks on which the two families are
    separable: some mutant violates only P_A and another only P_B (the audit's definition)."""
    import audit_v2 as A
    rows, _, _ = A.load()
    by = collections.defaultdict(list)
    for r in rows:
        if r.get("status") == "evaluated":
            by[r["task"]].append(r)
    sep = {t for t, rs in by.items()
           if any(r.get("formal_pa") == "secure" and r.get("formal_pb") == "insecure" for r in rs)
           and any(r.get("formal_pb") == "secure" and r.get("formal_pa") == "insecure" for r in rs)}
    pooled = {}
    for m, by_arm in repairs.items():
        if by_arm.get("cex_pa"):
            pooled.update({(m, t): v for t, v in P.repair_arm(by_arm["cex_pa"], per_model[m], "cex_pa").items() if t in sep})
    out = {"tasks": len(sep)}
    if pooled:
        out.update(P.ae_stat(pooled, P.Boot(pooled, cluster=P.TASK)))
        print(f"   cex_pa on the {len(sep)} tasks with separable families: excess {100 * out['ae']:+.1f} "
              f"[{100 * out['lo']:+.1f}, {100 * out['hi']:+.1f}], n = {out['n']}")
    return out


def cex_sensitivity(per_model, repairs):
    changed = changed_tasks()
    out = {"changed_tasks": len(changed)}
    for arm in ("cex_trace_only", "cex_pa", "tb_feedback"):
        pooled = {}
        for m, by_arm in repairs.items():
            if by_arm.get(arm):
                pooled.update({(m, t): v for t, v in P.repair_arm(by_arm[arm], per_model[m], arm).items() if t not in changed})
        if pooled:
            out[arm] = x = P.ae_stat(pooled, P.Boot(pooled, cluster=P.TASK))
            print(f"   {arm:15s} without the {len(changed)} tasks whose specifications changed: excess {100 * x['ae']:+.1f} "
                  f"[{100 * x['lo']:+.1f}, {100 * x['hi']:+.1f}], n = {x['n']}")
    return out


# ------------------------------------------------------------------------------------------------ verdicts
def no_verdict(per_model):
    c, verd = collections.Counter(), collections.Counter()
    for m, tasks in per_model.items():
        for ts in tasks.values():
            for t in ts:
                if not t.get("F"):
                    continue
                c["F"] += 1
                if t.get("synth") is False:
                    c["not_a_netlist"] += 1; continue
                c["netlist"] += 1
                if cert(t) != "unknown":
                    continue
                c["no_verdict"] += 1
                vs = collections.Counter(x["verdict"] for x in t.get("checks", []))
                kind = "no_check_ran" if not vs else next((k for k in ("unconfirmed", "vacuous", "timeout", "unknown", "error") if vs.get(k)), "other")
                c["cause:" + kind] += 1; verd.update(vs)
    out = dict(c)
    out["share_of_netlists"] = c["no_verdict"] / max(c["netlist"], 1)
    print(f"\nfunctionally passing designs: {c['F']}; not a netlist {c['not_a_netlist']}; well-formed without a certified verdict "
          f"{c['no_verdict']} ({100 * out['share_of_netlists']:.1f}%): " + ", ".join(f"{k[6:]} {v}" for k, v in sorted(c.items()) if k.startswith("cause:")))
    return out


def spec_shape():
    """How many tasks have a check beyond the narrow one (the yardstick of the proof-based verifier V5)."""
    out = collections.Counter()
    for s in specmod.all_specs():
        live = [c for c in s["checks"] if c.get("strength") != "behaviour"]
        more = any(c.get("strength") in ("broad", "path") for c in live)
        b = "hsb" if s["bench"] != "secrtl" else "secrtl"
        out["tasks"] += 1; out["tasks_" + b] += 1
        out["narrow_only"] += not more; out["narrow_only_" + b] += not more
    print(f"tasks whose only checks are narrow: {out['narrow_only']} of {out['tasks']} (HardSecBench {out['narrow_only_hsb']} of {out['tasks_hsb']})")
    return dict(out)


def far_heterogeneity(cnt, models, n_perm=20000, seed=0):
    """Does the natural FAR of the benchmark testbench differ between generators beyond the task mix?
    Cells are (model, task) with at least one insecure functionally correct design: k accepted of n insecure. Under the
    null hypothesis that a task's FAR does not depend on the generator, the acceptance rates k/n of the cells of one
    task are exchangeable between the models that have a cell there. Statistic: sum over models of (O - E)^2 / E, with
    O the accepted insecure designs of the model and E = sum_t n * (pooled FAR of task t). The rates are permuted
    between models within every task (the n stay with the model), which keeps the dependence of designs inside a cell."""
    rng = np.random.default_rng(seed)
    by_task = collections.defaultdict(list)
    for (m, t), c in cnt.items():
        if c["insecure"]:
            by_task[t].append((m, c["v1_insecure"], c["insecure"]))
    by_task = {t: v for t, v in by_task.items() if len(v) > 1}             # a task with one cell carries no information
    idx = {m: i for i, m in enumerate(models)}
    E = np.zeros(len(models)); O = np.zeros(len(models))
    for t, v in by_task.items():
        p = sum(k for _, k, _ in v) / sum(n for _, _, n in v)
        for m, k, n in v:
            E[idx[m]] += n * p; O[idx[m]] += k
    keep = E > 0
    stat = lambda o: float((((o - E) ** 2)[keep] / E[keep]).sum())
    obs = stat(O)
    ge = 0
    for _ in range(n_perm):
        o = np.zeros(len(models))
        for v in by_task.values():
            r = rng.permutation([k / n for _, k, n in v])
            for (m, _, n), x in zip(v, r):
                o[idx[m]] += n * x
        ge += stat(o) >= obs - 1e-12
    out = {"tasks": len(by_task), "statistic": obs, "p": (ge + 1) / (n_perm + 1), "permutations": n_perm,
           "standardized": {m: {"observed": float(O[idx[m]]), "expected": float(E[idx[m]]),
                                "ratio": float(O[idx[m]] / E[idx[m]]) if E[idx[m]] else None} for m in models}}
    print(f"\nFAR heterogeneity between generators beyond the task mix ({len(by_task)} tasks with insecure designs of two or more models): "
          f"statistic {obs:.1f}, permutation p = {out['p']:.4f}")
    for m in models:
        x = out["standardized"][m]
        if x["ratio"] is not None:
            print(f"   {m:22s} accepted insecure {x['observed']:.0f}, expected from its tasks {x['expected']:.1f}, ratio {x['ratio']:.2f}")
    return out


def main():
    per_model, developer, repairs = {}, {}, {}
    for label, slug, dev, params, bp, rps, *rest in P.MODELS:
        if not (P.ROOT / bp).exists():
            continue
        tasks = P.base_tasks(P.load(bp))
        if sum(bool(t.get("F")) for ts in tasks.values() for t in ts) < P.MIN_F:
            continue
        per_model[label], developer[label] = tasks, dev
        rp = P.first_existing(rps)
        if rp:
            by = collections.defaultdict(list)
            for r in P.load(rp):
                by[r["strategy"]].append(r)
            repairs[label] = by
    models = list(per_model)
    cnt = {(m, t): P.counts(ts) for m, tasks in per_model.items() for t, ts in tasks.items()}
    num = {"models": models, "development_tasks": len(DEV)}
    num["concentration"], order = concentration(cnt, models)
    num["coupling"] = coupling(cnt, models, developer, order)
    num["far_heterogeneity"] = far_heterogeneity(cnt, models)
    print("\nrepair: conversions without a task-matched baseline of the same model")
    num["unmatched"] = unmatched(per_model, repairs)
    print("\nrepair: sensitivity to the adjudicated specifications")
    num["cex_sensitivity"] = cex_sensitivity(per_model, repairs)
    num["separable"] = separable_excess(per_model, repairs)
    num["no_verdict"] = no_verdict(per_model)
    num["spec_shape"] = spec_shape()
    (P.ROOT / "results" / "robust_numbers.json").write_text(json.dumps(num, indent=1, default=float))
    print("\nwrote results/robust_numbers.json")


if __name__ == "__main__":
    main()
