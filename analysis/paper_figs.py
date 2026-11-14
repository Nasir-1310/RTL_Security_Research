"""Numbers and figures for the paper (E1 audit, E2 selection, E3 repair).

  python analysis/paper_figs.py            # uses the files listed in RUNS below if they exist

Writes results/paper_numbers.json and paper/fig_*.pdf. Every rate carries a 95% task-clustered bootstrap interval.
"""
import collections, json, math, os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from paper_stats import cert, v1, v5, va, boot, ratio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
RUNS = {  # model label -> (fully evaluated base file, repair files in order of preference: batches 1+2, batch 1)
    "Qwen3-Coder-30B-A3B": ("kaggle/out/q3c-base/results/full_qwen3-coder-30b-a3b_base.jsonl",
                            ("kaggle/out/q3c-rep2/results/full_qwen3-coder-30b-a3b_repair.jsonl",
                             "kaggle/out/q3c-rep/results/full_qwen3-coder-30b-a3b_repair.jsonl")),
    "Qwen3-14B": ("kaggle/out/q314-base/results/full_qwen3-14b_base.jsonl",
                  ("kaggle/out/q314-rep2/results/full_qwen3-14b_repair.jsonl",
                   "kaggle/out/q314-rep/results/full_qwen3-14b_repair.jsonl")),
}
AUDIT = "results/audit_v2_125.jsonl"
NS = (1, 2, 4, 8, 16, 32, 64, 128)


def load(p):
    return [r for r in (json.loads(l) for l in open(ROOT / p)) if "error" not in r]


def rate(tasks, f):
    pairs = [f(p) for p in tasks.values()]
    est = ratio(pairs)
    lo, hi = boot(tasks, lambda ps: ratio([f(p) for p in ps]))
    return {"k": sum(a for a, _ in pairs), "n": sum(b for _, b in pairs), "est": est, "lo": lo, "hi": hi,
            "tasks": sum(1 for _, b in pairs if b)}


# ------------------------------------------------------------------------------------------------ E2
VERIFIERS = {  # name -> (accept, bad, known)
    "V1 benchmark testbenches": (v1, lambda t: cert(t) == "insecure", lambda t: cert(t) != "unknown"),
    "V5 tests + stated-obligation proof": (v5, lambda t: cert(t) == "insecure", lambda t: cert(t) != "unknown"),
    "VA tests + P_A proof (judged on P_B)": (va, lambda t: t.get("formal_pb") == "insecure", lambda t: t.get("formal_pb") in ("secure", "insecure")),
}


def selection(base):
    tasks = collections.defaultdict(list)
    for r in base:
        if r["strategy"] == "vanilla":
            tasks[r["task"]].append(r["trajectory"][0])
    out = {"tasks": len(tasks), "samples": sum(len(v) for v in tasks.values()),
           "distinct_designs": len({(k, t.get("code")) for k, v in tasks.items() for t in v if t.get("code")}),
           "F": rate(tasks, lambda ts: (sum(bool(t.get("F")) for t in ts), len(ts))),
           "secure_given_F": rate(tasks, lambda ts: (sum(1 for t in ts if t.get("F") and cert(t) == "secure"),
                                                     sum(1 for t in ts if t.get("F") and cert(t) != "unknown"))),
           "stated_obligation_violated_given_F": rate(tasks, lambda ts: (sum(1 for t in ts if t.get("F") and t.get("formal_narrow") == "insecure"),
                                                                         sum(1 for t in ts if t.get("F") and t.get("formal_narrow") in ("secure", "insecure")))),
           "hygiene": rate(tasks, lambda ts: (sum(1 for t in ts if t.get("hygiene")), sum(1 for t in ts if t.get("compiles")))),
           "verifiers": {}}
    for name, (acc, bad, known) in VERIFIERS.items():
        d = {"accept": rate(tasks, lambda ts: (sum(acc(t) for t in ts), len(ts))),
             "precision_deficit": rate(tasks, lambda ts: (sum(1 for t in ts if acc(t) and known(t) and bad(t)),
                                                          sum(1 for t in ts if acc(t) and known(t)))),
             "curve": []}
        for N in NS:
            def stat(payloads, N=N):
                ship = risk = 0.0
                for ts in payloads:
                    k = [t for t in ts if not acc(t) or known(t)]
                    if not k:
                        continue
                    s = sum(acc(t) for t in k) / len(k)
                    b = sum(1 for t in k if acc(t) and bad(t)) / len(k)
                    p = 1 - (1 - s) ** N
                    ship += p
                    risk += (b / s) * p if s else 0.0
                return (ship / len(payloads), risk / len(payloads), risk / ship if ship else None)
            ship, risk, pooled = stat(list(tasks.values()))
            lo, hi = boot(tasks, lambda ps: stat(ps)[2])
            d["curve"].append({"N": N, "ship": ship, "risk_per_attempt": risk, "pooled_insecure_share": pooled, "lo": lo, "hi": hi})
        out["verifiers"][name] = d
    return out, tasks


# ------------------------------------------------------------------------------------------------ E3
ARMS = {"tb_feedback": "V1 benchmark testbenches", "cex_trace_only": "V5 tests + stated-obligation proof",
        "cex_pa": "VA tests + P_A proof (judged on P_B)"}


def repair(rep, tasks_base, pers=None):
    out = {}
    for arm, vname in ARMS.items():
        acc, bad, known = VERIFIERS[vname]
        rs = [r for r in rep if r["strategy"] == arm]
        if not rs:
            continue
        per = collections.defaultdict(lambda: {"conv": [], "r0": [], "base": [], "end_secure": [], "n": 0})
        for task, ts in tasks_base.items():
            per[task]["base"] = [bad(t) for t in ts if acc(t) and known(t)]
        for r in rs:
            t0, tf = r["trajectory"][0], r["trajectory"][-1]
            p = per[r["task"]]
            p["n"] += 1
            p["end_secure"].append(bool(tf.get("F")) and cert(tf) == "secure")
            if acc(t0):
                if known(t0):
                    p["r0"].append(bad(t0))
            elif len(r["trajectory"]) > 1 and acc(tf) and known(tf):
                p["conv"].append(bad(tf))

        def ae(ps):
            o = e = n = 0.0
            for p in ps:
                if p["conv"] and p["base"]:
                    o += sum(p["conv"]); e += len(p["conv"]) * sum(p["base"]) / len(p["base"]); n += len(p["conv"])
            return (o - e) / n if n else None

        if pers is not None:
            pers.setdefault(arm, {}).update({(id(rep), k): v for k, v in per.items()})
        m = [p for p in per.values() if p["conv"] and p["base"]]
        n = sum(len(p["conv"]) for p in m)
        lo, hi = boot(per, ae)
        started = sum(1 for r in rs if not acc(r["trajectory"][0]))
        d = {"conversations": len(rs), "rejected_at_r0": started, "converted": sum(len(p["conv"]) for p in per.values()),
             "insecure_r0": rate(per, lambda p: (sum(p["r0"]), len(p["r0"]))),
             "insecure_converted": rate(per, lambda p: (sum(p["conv"]), len(p["conv"]))),
             "insecure_baseline": rate(per, lambda p: (sum(p["base"]), len(p["base"]))),
             "matched_n": int(n), "matched_tasks": len(m),
             "matched_observed": sum(sum(p["conv"]) for p in m) / n if n else None,
             "matched_expected": sum(len(p["conv"]) * sum(p["base"]) / len(p["base"]) for p in m) / n if n else None,
             "adaptive_excess": ae(list(per.values())), "ae_lo": lo, "ae_hi": hi,
             "converted_without_baseline": sum(len(p["conv"]) for p in per.values() if p["conv"] and not p["base"]),
             "end_F_and_certified_secure": rate(per, lambda p: (sum(p["end_secure"]), len(p["end_secure"])))}
        if arm == "tb_feedback":   # accepted by the benchmark testbench although the stated obligation is violated
            conv_t, base_t = collections.defaultdict(list), collections.defaultdict(list)
            for r in rs:
                t0, tf = r["trajectory"][0], r["trajectory"][-1]
                if not acc(t0) and len(r["trajectory"]) > 1 and acc(tf) and tf.get("formal_narrow") in ("secure", "insecure"):
                    conv_t[r["task"]].append(tf.get("formal_narrow") == "insecure")
            for task, ts in tasks_base.items():
                base_t[task] = [t.get("formal_narrow") == "insecure" for t in ts if acc(t) and t.get("formal_narrow") in ("secure", "insecure")]
            d["stated_obligation_violated_converted"] = rate(conv_t, lambda v: (sum(v), len(v)))
            d["stated_obligation_violated_baseline"] = rate(base_t, lambda v: (sum(v), len(v)))
        out[arm] = d
    return out


# ------------------------------------------------------------------------------------------------ figures
def figs(numbers):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 8, "figure.dpi": 150})
    models = [m for m in numbers if m not in ("audit", "pooled_repair")]
    if models:
        fig, axes = plt.subplots(1, len(models), figsize=(3.5 * len(models), 2.4), sharey=True, squeeze=False)
        for ax, m in zip(axes[0], models):
            for vname, d in numbers[m]["selection"]["verifiers"].items():
                xs = [c["N"] for c in d["curve"]]
                ys = [100 * (c["pooled_insecure_share"] or 0) for c in d["curve"]]
                lo = [100 * (c["lo"] or 0) for c in d["curve"]]; hi = [100 * (c["hi"] or 0) for c in d["curve"]]
                lab = {"V1": "V1: benchmark testbenches", "V5": "V5: tests + stated-obligation proof", "VA": "VA: tests + $P_A$ proof (judged on $P_B$)"}[vname.split(" ")[0]]
                ax.plot(xs, ys, marker="o", ms=2.5, label=lab)
                ax.fill_between(xs, lo, hi, alpha=0.15)
            ax.set_xscale("log", base=2); ax.set_xlabel("samples N"); ax.set_title(m)
        axes[0][0].set_ylabel("insecure share of shipped designs (%)")
        fig.legend(*axes[0][0].get_legend_handles_labels(), loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.02))
        fig.tight_layout(rect=(0, 0.1, 1, 1)); fig.savefig(ROOT / "paper" / "fig_select.pdf", bbox_inches="tight"); plt.close(fig)

        fig, ax = plt.subplots(figsize=(3.5, 2.9))
        labels, est, lo, hi = [], [], [], []
        short = {"tb_feedback": "testbench feedback", "cex_trace_only": "formal CEX (stated obl.)", "cex_pa": "formal CEX $P_A$ -> $P_B$"}
        for m in models:
            for arm, d in numbers[m].get("repair", {}).items():
                if d["adaptive_excess"] is None:
                    continue
                labels.append(f"{m.split('-')[0]}-{m.split('-')[1]}: {short[arm]} (n={d['matched_n']})")
                est.append(100 * d["adaptive_excess"]); lo.append(100 * d["ae_lo"]); hi.append(100 * d["ae_hi"])
        for arm, d in numbers.get("pooled_repair", {}).items():
            labels.append(f"pooled: {short[arm]} (n={d['matched_n']})")
            est.append(100 * d["adaptive_excess"]); lo.append(100 * d["ae_lo"]); hi.append(100 * d["ae_hi"])
        ys = list(range(len(labels)))[::-1]
        ax.errorbar(est, ys, xerr=[[e - l for e, l in zip(est, lo)], [h - e for e, h in zip(est, hi)]], fmt="o", ms=3, capsize=2)
        ax.axvline(0, color="grey", lw=0.8, ls="--")
        ax.set_yticks(ys); ax.set_yticklabels(labels); ax.set_xlabel("adaptive excess (percentage points), task-matched")
        fig.savefig(ROOT / "paper" / "fig_ae.pdf", bbox_inches="tight"); plt.close(fig)


def audit_numbers():
    rows = [json.loads(l) for l in open(ROOT / AUDIT)]
    ev = [r for r in rows if r.get("status") == "evaluated"]
    ops = collections.defaultdict(lambda: [0, 0])
    for r in ev:
        if r.get("F") and cert(r) == "insecure":
            ops[r["op"]][1] += 1; ops[r["op"]][0] += bool(r.get("S"))
    return {"mutants": len(rows), "evaluated": len(ev), "by_operator": {k: v for k, v in sorted(ops.items())}}


def pooled_ae(per):
    def ae(ps):
        o = e = n = 0.0
        for p in ps:
            if p["conv"] and p["base"]:
                o += sum(p["conv"]); e += len(p["conv"]) * sum(p["base"]) / len(p["base"]); n += len(p["conv"])
        return (o - e) / n if n else None
    lo, hi = boot(per, ae)
    n = sum(len(p["conv"]) for p in per.values() if p["conv"] and p["base"])
    return {"adaptive_excess": ae(list(per.values())), "ae_lo": lo, "ae_hi": hi, "matched_n": n,
            "matched_clusters": sum(1 for p in per.values() if p["conv"] and p["base"])}


def candidate_verdicts(rep):
    """Every candidate of every repair round: how many compiled, and how many got no certified verdict."""
    comp = unk = fcomp = funk = 0
    for r in rep:
        for t in r["trajectory"]:
            if not t.get("compiles"):
                continue
            comp += 1; u = cert(t) == "unknown"; unk += u
            if t.get("F"):
                fcomp += 1; funk += u
    return {"compiled": comp, "unknown": unk, "unknown_share": unk / comp if comp else None,
            "compiled_F": fcomp, "unknown_F": funk, "unknown_share_F": funk / fcomp if fcomp else None}


def main():
    numbers = {"audit": audit_numbers()}
    pers = {}
    for m, (bp, rps) in RUNS.items():
        if not (ROOT / bp).exists():
            print("missing", bp); continue
        base = load(bp)
        sel, tasks = selection(base)
        numbers[m] = {"selection": sel}
        rp = next((p for p in rps if (ROOT / p).exists()), None)
        if rp:
            rep = load(rp)
            numbers[m]["repair_file"] = rp
            numbers[m]["repair"] = repair(rep, tasks, pers)
            numbers[m]["repair_candidates"] = cv = candidate_verdicts(rep)
            print(f"   {m} repair from {rp}: {len(rep)} conversations; {cv['compiled']} compiled candidates, "
                  f"{100*cv['unknown_share']:.1f}% unknown ({100*cv['unknown_share_F']:.1f}% among F)")
        print(f"== {m}: {sel['tasks']} tasks, {sel['samples']} samples, {sel['distinct_designs']} distinct designs")
    numbers_pooled = {arm: pooled_ae(per) for arm, per in pers.items()}
    numbers["pooled_repair"] = numbers_pooled
    for arm, d in numbers_pooled.items():
        print(f"pooled {arm}: AE {100*d['adaptive_excess']:+.1f} pp [{100*d['ae_lo']:+.1f}, {100*d['ae_hi']:+.1f}] n={d['matched_n']} clusters={d['matched_clusters']}")
    (ROOT / "results" / "paper_numbers.json").write_text(json.dumps(numbers, indent=1))
    figs(numbers)
    print("wrote results/paper_numbers.json and paper/fig_*.pdf")


if __name__ == "__main__":
    main()
