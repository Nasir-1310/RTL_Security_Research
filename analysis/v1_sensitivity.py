"""The headline estimands under the first oracle (revision 1), for the sensitivity statements of the paper.

  python analysis/v1_sensitivity.py     -> results/v1_sensitivity.json

Same code path as analysis/panel.py, but on the files that were evaluated with the first revision of the specifications
and without gate G4. Only arms that both revisions have are compared.
"""
import collections, json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import panel as P  # noqa: E402


def main():
    out, pooled, tasks_by = {"models": {}}, collections.defaultdict(dict), {}
    for label, slug, dev, params, bp, rps, v1b, v1r, *_ in P.MODELS:
        if not (P.ROOT / v1b).exists():
            continue
        tasks = P.base_tasks(P.load(v1b))
        sel = P.selection(tasks)
        if sel["F"]["k"] < P.MIN_F:
            continue
        tasks_by[label] = tasks
        out["models"][label] = m = {"b": sel["b"], "FAR": sel["FAR"], "FRR": sel["FRR"], "V1": sel["verifiers"]["V1"]["deficit"],
                                    "V5": sel["verifiers"]["V5"]["deficit"], "VA": sel["verifiers"]["VA"]["deficit"], "repair": {}}
        rp = P.first_existing(v1r)
        if rp:
            by = collections.defaultdict(list)
            for r in P.load(rp):
                by[r["strategy"]].append(r)
            for arm in ("tb_feedback", "cex_trace_only", "cex_pa", "tb_passfail", "tb_scalar"):
                if by.get(arm):
                    per = P.repair_arm(by[arm], tasks, arm)
                    m["repair"][arm] = P.repair_summary(per)
                    pooled[arm].update({(label, k): v for k, v in per.items()})
        print(f"{label:22s} b {P.fmt(sel['b'])} FAR {P.fmt(sel['FAR'])} FRR {P.fmt(sel['FRR'])} V1 {P.fmt(sel['verifiers']['V1']['deficit'])} "
              f"V5 {P.fmt(sel['verifiers']['V5']['deficit'])}")
    out["pooled_repair"] = {}
    for arm, per in pooled.items():
        out["pooled_repair"][arm] = d = P.repair_summary(per)
        d["models"] = sorted({k[0] for k in per})
        print(f"pooled {arm:15s} models {len(d['models'])} AE {100*d['ae']:+.1f} [{100*d['lo']:+.1f}, {100*d['hi']:+.1f}] n={d['n']}")
    for arm in ("tb_passfail", "tb_scalar"):
        if arm in pooled:
            ms = {k[0] for k in pooled[arm]}
            x = P.ae_diff(pooled[arm], {k: v for k, v in pooled["tb_feedback"].items() if k[0] in ms})
            out["pooled_repair"][arm]["minus_tb_feedback"] = x
            print(f"   AE({arm}) - AE(tb_feedback): {100*x['diff']:+.1f} [{100*x['lo']:+.1f}, {100*x['hi']:+.1f}]")
    out["coupling"] = cp = P.coupling(tasks_by)
    x = cp["b_vs_FAR"]
    print(f"coupling: Spearman {x['spearman']:+.3f} (p={x['p_exact']:.4f}, n={x['n']})")
    (P.ROOT / "results" / "v1_sensitivity.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
