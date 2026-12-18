"""Numbers, tables and figures of the paper, generated from the analysis results so that the text cannot drift.

  python analysis/make_paper.py     (after panel.py, audit_v2.py, validity.py, n3_witness.py, monitor_control.py, n2_selftest.py)

Writes paper/gen/numbers.tex (\\V{key} macros), paper/gen/tab_*.tex and paper/fig_*.pdf, and lists the keys that the
LaTeX sources use but no result defines.
"""
import collections, json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

ROOT = pathlib.Path(__file__).resolve().parent.parent
GEN = ROOT / "paper" / "gen"
RES = ROOT / "results"
SHORT = collections.OrderedDict([("Qwen3-Coder-30B", "qc"), ("Qwen3-14B", "qf"), ("Qwen3.5-9B", "qn"), ("Qwen3.5-4B", "qs"),
                                 ("Devstral-Small-2-24B", "dv"), ("Seed-Coder-8B", "sc"), ("Granite-4.2-8B", "gr"), ("Phi-4-14B", "ph"),
                                 ("OLMo-3-7B", "ol")])
TEXNAME = {"Qwen3-Coder-30B": "Qwen3-Coder-30B", "Qwen3-14B": "Qwen3-14B", "Qwen3.5-9B": "Qwen3.5-9B", "Qwen3.5-4B": "Qwen3.5-4B",
           "Devstral-Small-2-24B": "Devstral-S2-24B", "Seed-Coder-8B": "Seed-Coder-8B", "Granite-4.2-8B": "Granite-4.2-8B",
           "Phi-4-14B": "Phi-4-14B", "OLMo-3-7B": "OLMo-3-7B"}
ARMNAME = {"tb_feedback": "Test logs", "tb_passfail": "Failing suite only", "tb_scalar": "One pass/fail bit", "tb_amp": "Amplified tests",
           "cex_trace_only": "Counterexample, reference obligation", "cex_pa": "Counterexample, family $P_A$"}
K = {}


def load(name):
    p = RES / name
    return json.loads(p.read_text()) if p.exists() else None


def p1(x):
    return "n/a" if x is None else f"{100 * x:.1f}"


def put(key, d, signed=False):
    """Register a rate dict {est, lo, hi, k, n}: key -> percent, key.ci -> 'lo--hi', key.kn -> 'k/n', key.k, key.n."""
    if d is None or d.get("est") is None:
        return
    f = (lambda x: f"{100 * x:+.1f}") if signed else p1
    K[key] = f(d["est"])
    if d.get("lo") is not None:
        K[key + ".ci"] = f"{f(d['lo'])}--{f(d['hi'])}"
    if "k" in d:
        K[key + ".k"], K[key + ".n"] = f"{int(round(d['k'])):,}", f"{int(round(d['n'])):,}"
        K[key + ".kn"] = f"{int(round(d['k'])):,}/{int(round(d['n'])):,}"


def cell(d, ci=True):
    if d is None or d.get("est") is None:
        return "--"
    return f"{p1(d['est'])}" + (f" [{p1(d['lo'])}, {p1(d['hi'])}]" if ci and d.get("lo") is not None else "")


def sp(x):
    """Signed percentage points with one decimal; a value that rounds to zero is printed without a sign."""
    s = f"{100 * x:+.1f}"
    return "0.0" if s in ("+0.0", "-0.0") else s


def ae_cell(d, n=True):
    if d is None or d.get("ae") is None:
        return "--"
    return f"${sp(d['ae'])}$ [${sp(d['lo'])}$, ${sp(d['hi'])}$]" + (f", $n={d['n']}$" if n else "")


def enum(parts):
    """'a', 'a and b', 'a, b and c'."""
    parts = list(parts)
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def enum_words(n):
    return ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"][n] if n < 10 else str(n)


def rng(vals, signed=False):
    vals = [v for v in vals if v is not None]
    f = (lambda x: f"{100 * x:+.1f}") if signed else p1
    return f"{f(min(vals))}--{f(max(vals))}" if vals else "n/a"


# ------------------------------------------------------------------------------------------------ specifications
def specs():
    from secpipe import spec as specmod
    rows = collections.defaultdict(lambda: [0, 0, 0])
    for s in specmod.all_specs():
        live = [c for c in s["checks"] if c.get("strength") != "behaviour"]
        fam = {c.get("family") for c in live if c.get("strength") == "path"}
        for b in (("secrtl" if s["bench"] == "secrtl" else "hsb"), "all"):
            rows[b][0] += 1; rows[b][1] += len(live); rows[b][2] += {"A", "B"} <= fam
    for b, (t, c, f) in rows.items():
        K[f"spec.{b}.tasks"], K[f"spec.{b}.checks"], K[f"spec.{b}.fam"] = str(t), str(c), str(f)
    adj = (ROOT / "specs" / "ADJUDICATION.md").read_text(encoding="utf-8")
    tab = [l.split("|") for l in adj.splitlines() if l.startswith("| ") and "Task" not in l and "---" not in l]
    kinds = collections.Counter(r[3].strip() for r in tab)
    K["adj.checks"] = str(len(tab)); K["adj.specs"] = str(len({r[1].strip() for r in tab})); K["adj.rev2"] = str(len({r[1].strip() for r in tab if r[2].strip() == "2"}))
    for k, v in kinds.items():
        K["adj.n." + k.lower().replace("-", "")] = str(v)
    K["adj.n.window.tasks"] = str(len({r[1].strip() for r in tab if r[3].strip() == "NI-WINDOW"}))
    K["rev3.specs"] = str(sum(1 for s in specmod.all_specs() if s.get("rev") == 3))


# ------------------------------------------------------------------------------------------------ panel
def panel(P):
    ms = [m for m in SHORT if m in P["models"]]
    ana = [m for m in ms if "excluded" not in P["models"][m]]
    K["n.models.generated"], K["n.models"] = str(len(ms)), str(len(ana))
    K["n.developers"] = str(len({P["models"][m]["developer"] for m in ana}))
    K["n.developers.generated"] = str(len({P["models"][m]["developer"] for m in ms}))
    K["n.base.samples"] = f"{sum(P['models'][m]['selection']['samples'] for m in ana):,}"
    K["n.base.samples.all"] = f"{sum(P['models'][m]['selection']['samples'] for m in ms):,}"
    K["n.base.distinct"] = f"{sum(P['models'][m]['selection']['distinct_designs'] for m in ana):,}"
    for m in ms:
        s, k = P["models"][m]["selection"], SHORT[m]
        for name in ("compiles", "F", "nonsynth_given_F", "nonsynth_given_V1", "unknown_given_F", "secure_given_F", "b", "FAR", "FRR",
                     "stated_obligation_violated_given_F"):
            put(f"sel.{k}.{name}", s[name])
        K[f"sel.{k}.samples"], K[f"sel.{k}.distinct"], K[f"sel.{k}.tasks"] = f"{s['samples']:,}", f"{s['distinct_designs']:,}", str(s["tasks"])
        for v, d in s["verifiers"].items():
            put(f"sel.{k}.{v}.acc", d["accept"]); put(f"sel.{k}.{v}.def", d["deficit"])
            c = {x["N"]: x for x in d["curve"]}
            for N in (1, 32, 128):
                K[f"sel.{k}.{v}.ship{N}"] = p1(c[N]["insecure_share"]); K[f"sel.{k}.{v}.ship{N}.ci"] = f"{p1(c[N]['lo'])}--{p1(c[N]['hi'])}"
                K[f"sel.{k}.{v}.shiprate{N}"] = p1(c[N]["ship"])
            K[f"sel.{k}.{v}.badtasks"], K[f"sel.{k}.{v}.acctasks"] = str(d["tasks_with_bad_accept"]), str(d["tasks_with_accept"])
    S = lambda m: P["models"][m]["selection"]
    for name, f in (("ns", lambda m: S(m)["nonsynth_given_F"]["est"]), ("nsacc", lambda m: S(m)["nonsynth_given_V1"]["est"]),
                    ("F", lambda m: S(m)["F"]["est"]), ("b", lambda m: S(m)["b"]["est"]), ("far", lambda m: S(m)["FAR"]["est"]),
                    ("frr", lambda m: S(m)["FRR"]["est"]), ("v1def", lambda m: S(m)["verifiers"]["V1"]["deficit"]["est"]),
                    ("v5def", lambda m: S(m)["verifiers"]["V5"]["deficit"]["est"]), ("vadef", lambda m: S(m)["verifiers"]["VA"]["deficit"]["est"]),
                    ("v1acc", lambda m: S(m)["verifiers"]["V1"]["accept"]["est"]), ("secure", lambda m: S(m)["secure_given_F"]["est"]),
                    ("v5acc", lambda m: S(m)["verifiers"]["V5"]["accept"]["est"]),
                    ("catch", lambda m: 1 - S(m)["FAR"]["est"]),
                    ("ship1", lambda m: {x["N"]: x for x in S(m)["verifiers"]["V1"]["curve"]}[1]["insecure_share"]),
                    ("ship128", lambda m: {x["N"]: x for x in S(m)["verifiers"]["V1"]["curve"]}[128]["insecure_share"]),
                    ("ship128v5", lambda m: {x["N"]: x for x in S(m)["verifiers"]["V5"]["curve"]}[128]["insecure_share"])):
        vals = {m: f(m) for m in ana}
        K[f"rng.{name}"] = rng(vals.values())
        K[f"rng.{name}.min"], K[f"rng.{name}.max"] = p1(min(vals.values())), p1(max(vals.values()))
        K[f"rng.{name}.argmin"], K[f"rng.{name}.argmax"] = TEXNAME[min(vals, key=vals.get)], TEXNAME[max(vals, key=vals.get)]
    c1 = lambda m, N: {x["N"]: x for x in S(m)["verifiers"]["V1"]["curve"]}[N]["insecure_share"]
    K["sel.ship.up"] = str(sum(c1(m, 128) > c1(m, 1) for m in ana))
    # pooled counts over the analysed models
    tot = collections.Counter()
    for m in ana:
        s = S(m)
        tot["F"] += s["F"]["k"]; tot["ns"] += s["nonsynth_given_F"]["k"]; tot["acc"] += s["verifiers"]["V1"]["accept"]["k"]
        tot["accins"] += s["verifiers"]["V1"]["deficit"]["k"]; tot["accknown"] += s["verifiers"]["V1"]["deficit"]["n"]
        tot["ins"] += s["b"]["k"]; tot["known"] += s["b"]["n"]; tot["farK"] += s["FAR"]["k"]; tot["frrK"] += s["FRR"]["k"]; tot["sec"] += s["FRR"]["n"]
        tot["v5ins"] += s["verifiers"]["V5"]["deficit"]["k"]; tot["v5n"] += s["verifiers"]["V5"]["deficit"]["n"]
        tot["nsacc"] += s["nonsynth_given_V1"]["k"]
        tot["nsstrict"] += s.get("nonsynth_strict_given_F", {}).get("k", 0)
    for k, v in tot.items():
        K[f"pool.{k}"] = f"{int(v):,}"
    K["pool.ns.pct"] = p1(tot["ns"] / tot["F"]); K["pool.v1def"] = p1(tot["accins"] / tot["accknown"]); K["pool.b"] = p1(tot["ins"] / tot["known"])
    K["pool.far"] = p1(tot["farK"] / tot["ins"]); K["pool.frr"] = p1(tot["frrK"] / tot["sec"]); K["pool.v5def"] = p1(tot["v5ins"] / tot["v5n"])
    K["pool.nsacc.pct"] = p1(tot["nsacc"] / tot["acc"])
    K["pool.unusable.pct"] = p1((tot["nsacc"] + tot["accins"]) / tot["acc"])   # not a netlist, or certified insecure
    b, far, frr = tot["ins"] / tot["known"], tot["farK"] / tot["ins"], tot["frrK"] / tot["sec"]
    for target in (0.10, 0.05, 0.01):
        K[f"pool.farneeded.{int(100 * target)}"] = f"{100 * target * (1 - b) * (1 - frr) / ((1 - target) * b):.1f}"
    # coupling
    cp = P["coupling"]
    for key, name in (("b_vs_FAR", "cpl"), ("b_vs_FAR_expected_from_task_mix", "cpl.mix"), ("b_vs_FAR_excess", "cpl.exc")):
        x = cp[key]
        K[f"{name}.rho"], K[f"{name}.p"], K[f"{name}.r"], K[f"{name}.n"] = f"{x['spearman']:+.2f}", f"{x['p_exact']:.3f}", f"{x['pearson']:+.2f}", str(x["n"])
    lo, hi = cp["b_vs_FAR"]["leave_one_out_range"]
    K["cpl.loo"] = f"{lo:+.2f} to {hi:+.2f}"
    # ---- tables
    L = [r"\begin{table*}[t]\centering",
         r"\caption{Base samples of the model panel (32 per task, temperature 0.6). F: passes the functional testbenches. "
         r"Not a netlist: share of F designs failing gate G4. $b$, FAR and FRR: base rate of insecurity and natural error rates of the "
         r"security testbench on functionally correct designs with a verdict. Deficit: insecure share of the designs "
         r"a verifier accepts ($V_{\mathrm{TB}}$: benchmark testbenches; $V_{\mathrm{N}}$: functional tests and proof of the reference obligation, judged on the "
         r"other checks; $V_A$: functional tests and proof of family $P_A$, judged on $P_B$). Brackets: 95\% task-clustered "
         r"bootstrap intervals.}\label{tab:select}",
         r"\fitwide{%", r"\begin{tabular}{llrrrrrrrrr}\toprule",
         r"Model & Developer & F & Not a netlist & $b$ & FAR & FRR & $V_{\mathrm{TB}}$ accepts & Deficit of $V_{\mathrm{TB}}$ & Deficit of $V_{\mathrm{N}}$ & Deficit of $V_A$ \\\midrule"]
    for m in ms:
        s = S(m)
        if m not in ana:
            L.append(rf"{TEXNAME[m]} & {P['models'][m]['developer']} & {cell(s['F'], False)} & {cell(s['nonsynth_given_F'], False)} & "
                     r"\multicolumn{7}{l}{too few functionally correct designs (" + f"{int(s['F']['k'])}" + r"); not analysed further} \\")
            continue
        v = s["verifiers"]
        L.append(rf"{TEXNAME[m]} & {P['models'][m]['developer']} & {cell(s['F'], False)} & {cell(s['nonsynth_given_F'], False)} & {cell(s['b'], False)} & "
                 rf"{cell(s['FAR'])} & {cell(s['FRR'], False)} & {cell(v['V1']['accept'], False)} & {cell(v['V1']['deficit'])} & "
                 rf"{cell(v['V5']['deficit'])} & {cell(v['VA']['deficit'])} \\")
    L += [r"\bottomrule", r"\end{tabular}}", r"\end{table*}"]
    (GEN / "tab_select.tex").write_text("\n".join(L) + "\n", encoding="utf-8")

    # ---- repair
    arms = ["tb_feedback", "cex_trace_only", "cex_pa"]
    judged = {"tb_feedback": r"$V_{\mathrm{TB}}$; all checks", "cex_trace_only": r"$V_{\mathrm{N}}$; broad and path", "cex_pa": "$V_A$; family $P_B$"}
    L = [r"\begin{table*}[t]\centering",
         r"\caption{Repair against each verifier, branched from saved first attempts (up to four repair rounds). Converted: rejected at "
         r"the first attempt, accepted after feedback, with a certified verdict. Matched: converted designs on tasks where the model has "
         r"an accepted base sample; insecure share among them and among accepted base samples of the same tasks (weighted like the "
         r"converted designs). The adaptive excess is the difference, in percentage points; unmatched conversions are in "
         r"Sec.~\ref{sec:repair}. Brackets: 95\% task-clustered bootstrap intervals; pooled rows resample tasks.}\label{tab:repair}",
         r"\fitwide{%", r"\begin{tabular}{llrrrccc}\toprule",
         r" & & & & & \multicolumn{2}{c}{Insecure, matched (\%)} & \\",
         r"Feedback (verifier; insecurity judged on) & Model & Branches & Converted & Matched & converted & resampling & Adaptive excess \\\midrule"]
    for arm in arms:
        first = True
        for m in ana:
            d = P["models"][m].get("repair", {}).get(arm)
            if not d:
                continue
            k = SHORT[m]
            put(f"rep.{k}.{arm}.conv", d["insecure_converted"]); put(f"rep.{k}.{arm}.base", d["insecure_baseline"])
            put(f"rep.{k}.{arm}.rate", d["conversion_rate"]); put(f"rep.{k}.{arm}.narrow", d["narrow_violated_converted"])
            put(f"rep.{k}.{arm}.narrowbase", d["narrow_violated_baseline"])
            K[f"rep.{k}.{arm}.ae"] = f"{100 * d['ae']:+.1f}"; K[f"rep.{k}.{arm}.ae.ci"] = f"{100 * d['lo']:+.1f}--{100 * d['hi']:+.1f}"
            K[f"rep.{k}.{arm}.n"] = str(d["n"]); K[f"rep.{k}.{arm}.converted"] = f"{d['converted']:,}"; K[f"rep.{k}.{arm}.started"] = f"{d['rejected_at_r0']:,}"
            K[f"rep.{k}.{arm}.nobase"] = str(d["converted_without_baseline"])
            L.append(rf"{(ARMNAME[arm] + ' (' + judged[arm] + ')') if first else ''} & {TEXNAME[m]} & {d['branches']} & "
                     rf"{d['converted']:,} of {d['rejected_at_r0']:,} & {d['n']} & {p1(d.get('observed'))} & {p1(d.get('expected'))} & {ae_cell(d, False)} \\")
            first = False
        d = P["pooled_repair"].get(arm)
        if d:
            K[f"rep.pool.{arm}.ae"] = f"{100 * d['ae']:+.1f}"; K[f"rep.pool.{arm}.ae.ci"] = f"{100 * d['lo']:+.1f}--{100 * d['hi']:+.1f}"
            K[f"rep.pool.{arm}.n"] = str(d["n"]); K[f"rep.pool.{arm}.models"] = str(len(d["models"]))
            put(f"rep.pool.{arm}.rate", d["conversion_rate"]); put(f"rep.pool.{arm}.conv", d["insecure_converted"])
            put(f"rep.pool.{arm}.insyield", d["insecure_yield"]); put(f"rep.pool.{arm}.secyield", d["secure_yield"])
            put(f"rep.pool.{arm}.narrow", d["narrow_violated_converted"]); put(f"rep.pool.{arm}.narrowbase", d["narrow_violated_baseline"])
            L.append(rf" & pooled ({len(d['models'])} models) & & {d['converted']:,} of {d['rejected_at_r0']:,} & {d['n']} & {p1(d.get('observed'))} & {p1(d.get('expected'))} & {ae_cell(d, False)} \\"
                     + (r"\midrule" if arm != arms[-1] else ""))
    L += [r"\bottomrule", r"\end{tabular}}", r"\end{table*}"]
    (GEN / "tab_repair.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
    # models whose excess with test logs is exactly zero on every matched task, and the largest per-model excess
    logs = {m: P["models"][m]["repair"]["tb_feedback"] for m in ana if P["models"][m].get("repair", {}).get("tb_feedback")}
    zero = [TEXNAME[m] for m, d in logs.items() if d["ae"] == 0 and d["lo"] == 0 and d["hi"] == 0]
    K["rep.tb_feedback.exactzero"] = " and ".join(zero) if zero else "no model"
    K["rep.tb_feedback.maxae"] = sp(max(d["ae"] for d in logs.values()))
    if not zero or max(d["ae"] for d in logs.values()) > 0:
        print("   CHECK sec_rq3.tex: 'no model has a positive excess' / 'exactly zero' no longer hold:",
              {m: round(100 * d["ae"], 2) for m, d in logs.items()})

    # ---- pressure versus information
    L = [r"\begin{table}[t]\centering",
         r"\caption{Repair against the benchmark testbenches with decreasing information in the feedback (same first attempts, percent). "
         r"Conv.: share of rejected first attempts that are accepted after at most four rounds, with or without a certified verdict "
         r"(Table~\ref{tab:repair} counts only conversions with a verdict). Sec., Ins.: certified secure and "
         r"insecure accepted designs per rejected first attempt (yield). Adaptive excess in percentage points with 95\% interval; "
         r"pooled rows: the three models that ran all three arms, resampling (model, task) clusters, so the pooled log row differs "
         r"from that of Table~\ref{tab:repair}, which includes Devstral and resamples tasks.}\label{tab:info}",
         r"\setlength{\tabcolsep}{3.5pt}", r"\fitcol{%", r"\begin{tabular}{@{}llrrrc@{}}\toprule",
         r"Feedback & Model & Conv. & Sec. & Ins. & Adaptive excess \\\midrule"]
    info = ["tb_feedback", "tb_passfail", "tb_scalar"]
    INFONAME = {"tb_feedback": "Test logs", "tb_passfail": "Suite name", "tb_scalar": "One bit"}
    MSHORT = lambda m: TEXNAME[m].replace("-30B", "").replace("-8B", "").replace("-S2-24B", "")
    n1_models = [m for m in ana if "tb_scalar" in P["models"][m].get("repair", {})]
    K["n1.models"] = str(len(n1_models))
    for arm in info:
        for i, m in enumerate(n1_models):
            d = P["models"][m]["repair"].get(arm)
            if not d:
                continue
            k = SHORT[m]
            put(f"n1.{k}.{arm}.rate", d["conversion_rate"]); put(f"n1.{k}.{arm}.secyield", d["secure_yield"]); put(f"n1.{k}.{arm}.insyield", d["insecure_yield"])
            put(f"n1.{k}.{arm}.conv", d["insecure_converted"])
            K[f"n1.{k}.{arm}.ae"] = f"{100 * d['ae']:+.1f}"; K[f"n1.{k}.{arm}.ae.ci"] = f"{100 * d['lo']:+.1f}--{100 * d['hi']:+.1f}"; K[f"n1.{k}.{arm}.n"] = str(d["n"])
            K[f"n1.{k}.{arm}.branches"] = str(d["branches"])
            if "minus_tb_feedback" in d:
                x = d["minus_tb_feedback"]
                K[f"n1.{k}.{arm}.diff"] = f"{100 * x['diff']:+.1f}"; K[f"n1.{k}.{arm}.diff.ci"] = f"{100 * x['lo']:+.1f}--{100 * x['hi']:+.1f}"
            L.append(rf"{INFONAME[arm] if i == 0 else ''} & {MSHORT(m)} & {cell(d['conversion_rate'], False)} & {cell(d['secure_yield'], False)} & "
                     rf"{cell(d['insecure_yield'], False)} & {ae_cell(d, False)} \\")
        d = P["pooled_repair"].get(arm)
        if d and arm != "tb_feedback":
            K[f"n1.pool.{arm}.ae"] = f"{100 * d['ae']:+.1f}"; K[f"n1.pool.{arm}.ae.ci"] = f"{100 * d['lo']:+.1f}--{100 * d['hi']:+.1f}"; K[f"n1.pool.{arm}.n"] = str(d["n"])
            put(f"n1.pool.{arm}.rate", d["conversion_rate"]); put(f"n1.pool.{arm}.secyield", d["secure_yield"]); put(f"n1.pool.{arm}.insyield", d["insecure_yield"])
            put(f"n1.pool.{arm}.conv", d["insecure_converted"])
            x = d.get("minus_tb_feedback")
            if x:
                K[f"n1.pool.{arm}.diff"] = f"{100 * x['diff']:+.1f}"; K[f"n1.pool.{arm}.diff.ci"] = f"{100 * x['lo']:+.1f}--{100 * x['hi']:+.1f}"
            y = d.get("tb_feedback_same_models")
            if y and arm == "tb_scalar":
                K["n1.pool.tb_feedback.ae"] = f"{100 * y['ae']:+.1f}"; K["n1.pool.tb_feedback.ae.ci"] = f"{100 * y['lo']:+.1f}--{100 * y['hi']:+.1f}"
                put("n1.pool.tb_feedback.rate", y["conversion_rate"]); put("n1.pool.tb_feedback.secyield", y["secure_yield"]); put("n1.pool.tb_feedback.insyield", y["insecure_yield"])
            L.append(rf" & pooled & {cell(d['conversion_rate'], False)} & {cell(d['secure_yield'], False)} & {cell(d['insecure_yield'], False)} & {ae_cell(d, False)} \\")
        elif arm == "tb_feedback" and "tb_scalar" in P["pooled_repair"]:
            y = P["pooled_repair"]["tb_scalar"].get("tb_feedback_same_models")
            if y:
                L.append(rf" & pooled & {cell(y['conversion_rate'], False)} & {cell(y['secure_yield'], False)} & {cell(y['insecure_yield'], False)} & {ae_cell(y, False)} \\")
        L.append(r"\midrule" if arm != info[-1] else "")
    L += [r"\bottomrule", r"\end{tabular}}", r"\end{table}"]
    (GEN / "tab_info.tex").write_text("\n".join(x for x in L if x) + "\n", encoding="utf-8")
    drops = [(MSHORT(m), K.get(f"n1.{SHORT[m]}.tb_scalar.rate"), K.get(f"n1.{SHORT[m]}.tb_feedback.rate")) for m in n1_models]
    drops = [x for x in drops if x[1] and x[2]]
    if drops:
        parts = [f"{a} converts {s}% with the bit ({l}% with the logs)" if i == 0 else f"{a} {s}% ({l}%)" for i, (a, s, l) in enumerate(drops)]
        K["n1.models.sentence"] = "The loss depends on the model: " + enum(parts) + "."
        K["n1.models.list"] = enum([a for a, _, _ in drops])
    # non-synthesizable excess and mechanism
    for arm, d in P["pooled_repair"].items():
        x = d.get("nonsynth_excess")
        if x and x.get("ae") is not None:
            K[f"ns.{arm}.ae"] = f"{100 * x['ae']:+.1f}"; K[f"ns.{arm}.ae.ci"] = f"{100 * x['lo']:+.1f}--{100 * x['hi']:+.1f}"; K[f"ns.{arm}.n"] = str(x["n"])
            put(f"ns.{arm}.conv", d["nonsynth_converted"]); put(f"ns.{arm}.base", d["nonsynth_baseline"])
    for arm, d in P.get("mechanism", {}).items():
        put(f"mech.{arm}.broke", d["broke"]); put(f"mech.{arm}.fixed", d["fixed"]); put(f"mech.{arm}.kept", d["kept"])
    return ana


# ------------------------------------------------------------------------------------------------ validity
def validity(Vd):
    if not Vd:
        return
    a = Vd["adjudication"]; t = a["_total"]
    K["adj.v1.accins"] = f"{t['acc_ins_v1']:,}"; K["adj.v2.accins"] = f"{t['acc_ins_v2']:,}"
    K["adj.v1.tasks"], K["adj.v2.tasks"] = str(t.get("tasks_acc_ins_v1", "")), str(t.get("tasks_acc_ins_v2", ""))
    spec_removed = sum(v for k, v in t.items() if k.startswith("removed:") and k != "removed:G4")
    K["adj.removed.spec"] = f"{spec_removed:,}"; K["adj.removed.spec.pct"] = p1(spec_removed / t["acc_ins_v1"])
    K["adj.removed.gfour"] = str(t.get("removed:G4", 0)); K["adj.securelost.gfour"] = f"{t.get('secure_lost:G4', 0):,}"
    K["adj.new"] = str(sum(v for k, v in t.items() if k.startswith("new:")))
    for k in ("NI-window", "intent", "latency", "behaviour", "other"):
        K[f"adj.removed.{k.lower().replace('-', '')}"] = str(t.get("removed:" + k, 0))
    for k in ("drivers", "loop", "other"):
        K[f"gfour.{k}"] = f"{t.get('g4:' + k, 0):,}"
    K["adj.rejsec.v1"], K["adj.rejsec.v2"], K["adj.rejsec.ns"] = f"{t['rej_sec_v1']:,}", f"{t['rej_sec_v2']:,}", f"{t['rej_sec_v1_nonsynth']:,}"
    d1 = t["acc_ins_v1"] / (t["acc_ins_v1"] + t["acc_sec_v1"]); d2 = t["acc_ins_v2"] / (t["acc_ins_v2"] + t["acc_sec_v2"])
    K["adj.def.v1"], K["adj.def.v2"] = p1(d1), p1(d2)
    L = [r"\begin{table}[t]\centering",
         r"\caption{Effect of the adjudication on base samples that the benchmark testbenches accept. Insecure: certified insecure "
         r"under the first and the adjudicated oracle. Removed labels by cause: specification (window, intent, latency, behaviour) and "
         r"gate G4. Secure, no netlist: accepted designs that the first oracle certified secure and that fail G4. "
         + (r"No accepted design became insecure under revision~2, also not by the checks it added, so rev.\,2 is rev.\,1 minus "
            r"the removed labels." if K["adj.new"] == "0" else f"{K['adj.new']} accepted designs became insecure under revision~2.")
         + r"}\label{tab:adjud}",
         r"\setlength{\tabcolsep}{3.5pt}", r"\fitcol{%", r"\begin{tabular}{@{}lrrrrrrr@{}}\toprule",
         r" & \multicolumn{2}{c}{Insecure} & \multicolumn{2}{c}{Removed by} & Secure, & \multicolumn{2}{c}{Deficit of $V_{\mathrm{TB}}$ (\%)} \\",
         r"Model & rev.\,1 & rev.\,2 & spec. & G4 & no netlist & rev.\,1 & rev.\,2 \\\midrule"]
    for m in SHORT:
        c = a.get(m)
        if not c or c.get("acc", 0) < 50:
            continue
        sp = sum(v for k, v in c.items() if k.startswith("removed:") and k != "removed:G4")
        e1 = c["acc_ins_v1"] / max(c["acc_ins_v1"] + c["acc_sec_v1"], 1); e2 = c["acc_ins_v2"] / max(c["acc_ins_v2"] + c["acc_sec_v2"], 1)
        L.append(rf"{TEXNAME[m]} & {c['acc_ins_v1']} & {c['acc_ins_v2']} & {sp} & {c.get('removed:G4', 0)} & {c.get('secure_lost:G4', 0)} & {p1(e1)} & {p1(e2)} \\")
    L += [r"\midrule", rf"All & {t['acc_ins_v1']:,} & {t['acc_ins_v2']:,} & {spec_removed} & {t.get('removed:G4', 0)} & {t.get('secure_lost:G4', 0):,} & {p1(d1)} & {p1(d2)} \\",
          r"\bottomrule", r"\end{tabular}}", r"\end{table}"]
    (GEN / "tab_adjud.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
    if "acc_ins_v3" in t:                      # revision-3 verdicts exist: the table with both corrections replaces it
        adjud_table3(a, t, spec_removed, d1, d2)
    d = Vd.get("depth")
    if d:
        cum = {int(k): v for k, v in d["cum"].items()}
        K["depth.checks"], K["depth.designs"], K["depth.max"] = f"{d['checks']:,}", f"{d['designs']:,}", str(d["max"])
        K["depth.le.four"] = p1(cum.get(4, 1.0)); K["depth.le.three"] = p1(cum.get(3, 1.0))
        bs = sorted(int(k) for k in d["bounds"])
        K["depth.bound"] = "20 cycles" if bs == [20] else f"{max(d['bounds'], key=lambda k: d['bounds'][k])} cycles (12 and 30 for three tasks)"
    dp = Vd.get("deep")
    if dp:
        g, ds = dp.get("golden"), dp.get("design")
        K["deep.checks"] = f"{(g['checks'] if g else 0) + (ds['checks'] if ds else 0):,}"
        K["deep.flips"] = str((g["flips"] if g else 0) + (ds["flips"] if ds else 0))
        K["deep.flips.text"] = "no violation" if K["deep.flips"] == "0" else f"{K['deep.flips']} violations"
        if g:
            K["deep.golden.checks"] = f"{g['checks']:,}"; K["deep.golden.unb.pct"] = p1(g["unbounded"] / g["checks"]); K["deep.golden.ind.pct"] = p1(g["induction"] / g["checks"])
            nu = g["checks"] - g["unbounded"]
            why = "which timed out" if set(g.get("not_unbounded") or {"timeout": 1}) == {"timeout"} else "which were not proved"
            K["deep.golden.text"] = ("all checks on golden designs" if nu == 0 else
                                     f"{K['deep.golden.unb.pct']}% of the checks on golden designs (all but {enum_words(nu)}, {why})")
        if ds:
            K["deep.design.checks"], K["deep.design.designs"] = f"{ds['checks']:,}", f"{ds['designs']:,}"
            K["deep.design.unb.pct"] = p1(ds["unbounded"] / ds["checks"]); K["deep.design.full.pct"] = p1(ds["designs_fully_unbounded"] / ds["designs"])
            K["deep.design.ind.pct"] = p1(ds["induction"] / ds["checks"]); K["deep.design.pdr"] = str(ds["pdr"])
        if g and ds:
            K["deep.unb.text"] = ("every check, on natural and on golden designs, is proved unbounded"
                                  if ds["unbounded"] == ds["checks"] and g["unbounded"] == g["checks"] else
                                  f"{K['deep.design.unb.pct']}% of the checks on natural designs and {K['deep.golden.text']} are proved unbounded")
        cv = dp.get("design_coverage")
        if cv:
            K["deep.cov.secure"], K["deep.cov.covered"] = f"{cv['secure_distinct']:,}", f"{cv['covered']:,}"
            K["deep.cov.pct"] = p1(cv["covered"] / max(cv["secure_distinct"], 1))
            K["deep.cov.text"] = (f"all {K['deep.cov.secure']} distinct designs" if cv["covered"] == cv["secure_distinct"] else
                                  f"{K['deep.cov.covered']} of the {K['deep.cov.secure']} distinct designs; the others were not covered by the run")
    w = Vd.get("witness_consistency")
    if w:
        K["wit.cons.n"], K["wit.cons.fired"] = f"{w['secure_accepted_checked']:,}", ("no" if w["fired"] == 0 else str(w["fired"]))
        if "rev3_fired" in w:
            K["wit.cons.rev3.fired"], K["wit.cons.rev3.designs"] = enum_words(w["rev3_fired"]), enum_words(w["rev3_fired_designs"])
            K["wit.cons.rev3.n"] = f"{w['rev3_secure_accepted_checked']:,}"
            K["wit.cons.rev3.text"] = (f"{K['wit.cons.rev3.fired']} certified-secure accepted samples"
                                       + ("" if w["rev3_fired"] == w["rev3_fired_designs"] else f" ({K['wit.cons.rev3.designs']} distinct designs)"))
    tx = Vd.get("taxonomy")
    if tx:
        K["tax.total"], K["tax.tasks"] = f"{tx['total']:,}", str(tx["tasks"])
        names = {"qualifier": "Qualifier not enforced", "path": "Unqualified path", "stale": "Value not cleared", "read": "Unauthorized read",
                 "remanence": "Remanence", "state": "Lock or state corner"}
        why = {"qualifier": "denies with all qualifiers violated at once", "path": "one address, strobe always set",
               "stale": "starts from the reset state", "read": "checks the write side only", "remanence": "one load-then-wipe sequence",
               "state": "one scenario, default stimulus"}
        L = [r"\begin{table}[t]\centering",
             r"\caption{What the benchmark security testbenches accept: \V{tax.total} certified-insecure base designs of \V{n.models} models "
             r"on \V{tax.tasks} tasks, by violation class (designs, share, tasks; a task can appear in several classes), and the property "
             r"of the testbench that hides the class.}\label{tab:tax}",
             r"\setlength{\tabcolsep}{3.5pt}", r"\fitcol{%", r"\begin{tabular}{@{}lrrrl@{}}\toprule",
             r"Violation class & $n$ & \% & Tasks & The testbench \\\midrule"]
        for k, c in tx["classes"].items():
            K[f"tax.{k}.n"], K[f"tax.{k}.pct"], K[f"tax.{k}.tasks"] = f"{c['n']:,}", p1(c["share"]), str(c["tasks"])
            L.append(rf"{names[k]} & {c['n']:,} & {p1(c['share'])} & {c['tasks']} & {why[k]} \\")
        K["tax.stated.pct"] = p1(sum(c["stated_obligation"] for c in tx["classes"].values()) / tx["total"])
        L += [r"\bottomrule", r"\end{tabular}}", r"\end{table}"]
        (GEN / "tab_tax.tex").write_text("\n".join(L) + "\n", encoding="utf-8")


def adjud_table3(a, t, spec_removed, d1, d2):
    """tab_adjud with the revision-3 columns: the authors' adjudication (rev. 1 -> 2) and the corrections after the
    independent expert review (rev. 2 -> 3), on base samples that the benchmark testbenches accept."""
    d3 = t["acc_ins_v3"] / max(t["acc_ins_v3"] + t["acc_sec_v3"], 1)
    K["adj.v3.accins"], K["adj.v3.tasks"] = f"{t['acc_ins_v3']:,}", str(t.get("tasks_acc_ins_v3", ""))
    K["adj.rev3.removed"], K["adj.rev3.added"] = f"{t.get('rev3_removed', 0):,}", f"{t.get('rev3_added', 0):,}"
    K["adj.rev3.removed.pct"] = p1(t.get("rev3_removed", 0) / max(t["acc_ins_v2"], 1))
    for why in ("cwe1209", "second", "lockentry", "wipebusy", "checks"):
        K[f"adj.rev3.added.{why}"] = f"{t.get('rev3_added:' + why, 0):,}"
    # the text: revision 3 adds one design through the or-zero check, the others through the check gained from the
    # second specification set (the same designs that the n4 paragraph counts)
    assert t.get("rev3_added:checks", 0) == 1 and t.get("rev3_added:second", 0) == 0 and t.get("rev3_added:cwe1209", 0) == 0, t
    K["adj.rev3.added.lockentry.words"] = enum_words(t.get("rev3_added:lockentry", 0))
    # the labels gained from the second specification set: LOCK-ENTRY (the first reviewer's ruling) and WIPE-BUSY (the
    # authors, by the reviewer's line)
    sset = t.get("rev3_added:lockentry", 0) + t.get("rev3_added:wipebusy", 0)
    K["adj.rev3.added.sset"], K["adj.rev3.added.sset.words"] = f"{sset:,}", enum_words(sset)
    K["adj.rev3.added.wipebusy.words"] = enum_words(t.get("rev3_added:wipebusy", 0))
    K["adj.def.v3"] = p1(d3)
    L = [r"\begin{table}[t]\centering",
         r"\caption{Effect of the two corrections of the oracle on base samples that the benchmark testbenches accept: the "
         r"authors' adjudication (rev.\,1$\to$2; insecure labels removed, by cause: specification or gate G4) and the "
         r"corrections after the independent review and the second specification set (rev.\,2$\to$3; insecure labels removed and added). Insecure: certified "
         r"insecure under each revision. "
         + (r"No accepted design became insecure under revision~2." if K["adj.new"] == "0" else
            f"{K['adj.new']} accepted designs became insecure under revision~2.")
         + r"}\label{tab:adjud}",
         r"\setlength{\tabcolsep}{3pt}", r"\fitcol{%", r"\begin{tabular}{@{}lrrrrrrrrrr@{}}\toprule",
         r" & \multicolumn{3}{c}{Insecure} & \multicolumn{2}{c}{rev.\,1$\to$2} & \multicolumn{2}{c}{rev.\,2$\to$3} & "
         r"\multicolumn{3}{c}{Deficit of $V_{\mathrm{TB}}$ (\%)} \\",
         r"\cmidrule(lr){2-4}\cmidrule(lr){5-6}\cmidrule(lr){7-8}\cmidrule(l){9-11}",
         r"Model & rev.\,1 & rev.\,2 & rev.\,3 & spec. & G4 & $-$ & $+$ & rev.\,1 & rev.\,2 & rev.\,3 \\\midrule"]
    for m in SHORT:
        c = a.get(m)
        if not c or c.get("acc", 0) < 50:
            continue
        sp = sum(v for k, v in c.items() if k.startswith("removed:") and k != "removed:G4")
        e = [c[f"acc_ins_v{i}"] / max(c[f"acc_ins_v{i}"] + c[f"acc_sec_v{i}"], 1) for i in (1, 2, 3)]
        L.append(rf"{TEXNAME[m]} & {c['acc_ins_v1']} & {c['acc_ins_v2']} & {c['acc_ins_v3']} & {sp} & {c.get('removed:G4', 0)} & "
                 rf"{c.get('rev3_removed', 0)} & {c.get('rev3_added', 0)} & {p1(e[0])} & {p1(e[1])} & {p1(e[2])} \\")
    L += [r"\midrule", rf"All & {t['acc_ins_v1']:,} & {t['acc_ins_v2']:,} & {t['acc_ins_v3']:,} & {spec_removed} & "
          rf"{t.get('removed:G4', 0)} & {t.get('rev3_removed', 0)} & {t.get('rev3_added', 0)} & {p1(d1)} & {p1(d2)} & {p1(d3)} \\",
          r"\bottomrule", r"\end{tabular}}", r"\end{table}"]
    (GEN / "tab_adjud.tex").write_text("\n".join(L) + "\n", encoding="utf-8")


# ------------------------------------------------------------------------------------------------ audit
def audit(A):
    if not A:
        return
    st = A["status"]
    K["aud.mutants"] = f"{sum(st.values()):,}"; K["aud.nocompile"] = str(st.get("no_compile", 0)); K["aud.equivalent"] = str(st.get("equivalent", 0))
    K["aud.evaluated"] = f"{st.get('evaluated', 0):,}"
    cols = [("SecRTL-Gen", "sr"), ("HardSecBench", "hs"), ("All", "all")]
    for b, k in cols:
        for name in ("miss_stated", "miss_any", "false_rejection", "pa_misses_pb"):
            put(f"aud.{k}.{name}", A[b][name])
        for name in ("tasks", "mutants", "tasks_with_violation", "tasks_with_miss", "tasks_with_families", "tasks_separable"):
            K[f"aud.{k}.{name}"] = f"{A[b][name]:,}"
    row = lambda name, label: label + " & " + " & ".join(f"{A[b][name]['k']:.0f}/{A[b][name]['n']:.0f} = {cell(A[b][name])}" for b, _ in cols) + r" \\"
    L = [r"\begin{table*}[t]\centering",
         r"\caption{Security testbench audit with formally filtered mutants of the golden designs (\V{aud.all.tasks} tasks, percent). Miss: "
         r"the security testbench passes a functionally correct mutant that the oracle proves insecure (replay-confirmed). False "
         r"rejection: the security testbench fails a functionally correct mutant that satisfies every check. Brackets: 95\% "
         r"task-clustered bootstrap intervals.}\label{tab:audit}",
         r"\begin{tabular}{lccc}\toprule",
         " & " + " & ".join(f"{b} ({A[b]['tasks']} tasks)" for b, _ in cols) + r" \\\midrule",
         row("miss_stated", "Miss rate, reference obligation (narrow checks)"), row("miss_any", "Miss rate, any check (narrow, broad, path)"),
         row("false_rejection", "False rejection"),
         "Tasks with $\\geq$1 missed violation & " + " & ".join(f"{A[b]['tasks_with_miss']} of {A[b]['tasks_with_violation']}" for b, _ in cols) + r" \\\midrule",
         row("pa_misses_pb", "$P_A$ checks as verifier: miss rate on $P_B$ violations"),
         "Tasks where $P_A$ and $P_B$ are separable & " + " & ".join(f"{A[b]['tasks_separable']} of {A[b]['tasks_with_families']}" for b, _ in cols) + r" \\",
         r"\bottomrule", r"\end{tabular}", r"\end{table*}"]
    (GEN / "tab_audit.tex").write_text("\n".join(L) + "\n", encoding="utf-8")
    for op, (a, b) in A["by_operator"].items():
        K[f"aud.op.{op.lower().replace('_', '')}"] = f"{a} of {b}"
    for op, (a, b) in A.get("by_operator_narrow", {}).items():
        K[f"aud.opn.{op.lower().replace('_', '')}"] = f"{a} of {b}"
    for k, v in A.get("funnel", {}).items():
        K[f"aud.funnel.{k}"] = f"{v:,}"
    v = A.get("mutant_validity")
    if v:
        K["mv.rho"] = f"{v['spearman']:+.2f}"; K["mv.rho.ci"] = f"{v['lo']:+.2f} to {v['hi']:+.2f}"; K["mv.tasks"] = str(v["tasks"])
        K["mv.mutant"], K["mv.natural"] = p1(v["mutant_miss_same_tasks"]), p1(v["natural_miss_same_tasks"])
        K["mv.nat.acc"], K["mv.nat.ins"] = f"{v['natural_accepted']:,}", f"{v['natural_insecure']:,}"
        K["mv.nat.pct"] = p1(v["natural_accepted"] / v["natural_insecure"]); K["mv.coupled.pct"] = p1(v["coupled"] / max(v["coupled_of"], 1))
        for who in ("mutant", "natural"):
            for kind, x in v.get("by_violation_type", {}).get(who, {}).items():
                K[f"mv.{who}.{kind}.pct"] = p1(x["missed"] / max(x["n"], 1)); K[f"mv.{who}.{kind}.kn"] = f"{x['missed']:,}/{x['n']:,}"
            bt = v.get("by_violation_type", {}).get(who, {})
            if bt.get("other_only") and bt.get("narrow"):      # composition: share of violating designs of this kind
                tot_ = bt["other_only"]["n"] + bt["narrow"]["n"]
                K[f"mv.{who}.other_only.share"] = p1(bt["other_only"]["n"] / max(tot_, 1))
                K[f"mv.{who}.other_only.share.kn"] = f"{bt['other_only']['n']:,} of {tot_:,}"
        # "within a violation type the factor is A to B": the mutant miss rate over the natural one, per type
        bt = v.get("by_violation_type", {})
        rate = lambda who, kind: bt[who][kind]["missed"] / max(bt[who][kind]["n"], 1)
        if all(k in bt.get(w, {}) for w in ("mutant", "natural") for k in ("narrow", "other_only")):
            f = sorted(rate("mutant", k) / rate("natural", k) for k in ("narrow", "other_only"))
            K["mv.factor.lo"], K["mv.factor.hi"] = f"{f[0]:.1f}", f"{f[1]:.1f}"


# ------------------------------------------------------------------------------------------------ witness amplification
def witness(W):
    if not W:
        return
    K["wit.n"], K["wit.tasks"] = str(W["witnesses"]), str(W["tasks_with_witnesses"])
    K["wit.miners"] = str(len(W["mining_models"]))
    for role in ("heldout", "heldout_novel", "transfer"):
        for k, x in W["pooled"].get(role, {}).items():
            put(f"wit.{role}.{k}.def", x["deficit"]); put(f"wit.{role}.{k}.acc", x["accept"])
            K[f"wit.{role}.{k}.secrej"] = f"{int(x['secure_rejected']['k'])} of {int(x['secure_rejected']['n']):,}"
            K[f"wit.{role}.{k}.secrej.k"], K[f"wit.{role}.{k}.secrej.n"] = str(int(x['secure_rejected']['k'])), f"{int(x['secure_rejected']['n']):,}"
            K[f"wit.{role}.{k}.models"] = str(x["models"])
    for m, d in W["models"].items():
        for k, x in d["k"].items():
            put(f"wit.{SHORT[m]}.{k}.def", x["deficit"])
    dup = W.get("heldout_duplicates", {})
    if dup:
        s_, d_ = sum(x["samples"] for x in dup.values()), sum(x["duplicates"] for x in dup.values())
        ai, ad = sum(x["accepted_insecure"] for x in dup.values()), sum(x["accepted_insecure_duplicates"] for x in dup.values())
        K["wit.dup.pct"], K["wit.dup.accins"], K["wit.dup.accins.dup"] = p1(d_ / s_), str(ai), str(ad)


def monitor(M):
    """The property monitors on the benchmark's own stimuli (results/monitor.json from analysis/monitor_control.py):
    keys mon.<population>.<version>.{def,insrej,secrej}; versions tb (V1), m (V1+M), ms (single-copy monitors only),
    w8 (V1+8), mw8 (V1+M+8)."""
    if not M:
        return
    K["mon.tasks"], K["mon.tasks.all"] = str(M["tasks_monitored"]), str(M["tasks"])
    K["mon.tasks.excluded"] = enum_words(M["tasks"] - M["tasks_monitored"])
    K["mon.golden_fires"] = "no" if M["golden_fires"] == 0 else str(M["golden_fires"])
    d = M["designs"]
    K["mon.designs"] = f"{d['designs']:,}"
    K["mon.wrapper_changed"] = "no" if d.get("testbench verdict changed by the wrapper", 0) == 0 else str(d["testbench verdict changed by the wrapper"])
    for cell_ in ("accepted_insecure", "rejected_insecure", "accepted_secure", "rejected_secure"):
        k_, f_ = d.get(cell_, 0), d.get(cell_ + "_fire", 0)
        key = "mon." + cell_.replace("accepted_", "acc").replace("rejected_", "rej").replace("insecure", "ins").replace("secure", "sec")
        K[key + ".n"], K[key + ".fire"], K[key + ".pct"] = f"{k_:,}", f"{f_:,}", p1(f_ / max(k_, 1))
    VER = {"V1": "tb", "V1+M": "m", "V1+Ms": "ms", "V1+8": "w8", "V1+M+8": "mw8"}
    for pop, vs in M["pooled"].items():
        for ver, short in VER.items():
            x = vs.get(ver)
            if not x:
                continue
            put(f"mon.{pop}.{short}.def", x["deficit"]); put(f"mon.{pop}.{short}.insrej", x["insecure_rejected"])
            K[f"mon.{pop}.{short}.secrej"] = f"{int(x['secure_rejected']['k'])} of {int(x['secure_rejected']['n']):,}"
            K[f"mon.{pop}.{short}.secrej.k"] = enum_words(int(x["secure_rejected"]["k"]))
    s = M.get("selftest")
    if s:
        K["mon.self.pairs"], K["mon.self.designs"] = f"{s['pairs']:,}", f"{s['designs']:,}"
        fires = sum(s[m]["replay_fires"] for m in ("single", "ni") if m in s)
        both = sum(s[m]["both_fire"] for m in ("single", "ni") if m in s)
        silent = sum(s[m]["replay_silent"] for m in ("single", "ni") if m in s)
        only = sum(s[m]["monitor_only"] for m in ("single", "ni") if m in s)
        K["mon.self.agree.pct"], K["mon.self.fires"] = p1(both / max(fires, 1)), f"{fires:,}"
        K["mon.self.silent"], K["mon.self.only"] = f"{silent:,}", enum_words(only)
        for m in ("single", "ni"):
            if m in s:
                K[f"mon.self.{m}.pct"] = p1(s[m]["both_fire"] / max(s[m]["replay_fires"], 1))


def displacement(D):
    """Repair against the amplified testbench (results/n3_displacement.json): keys amp.<arm>.* (pooled) and amp.<model>.<arm>.*"""
    if not D:
        return
    # the arms ran with a fresh seed per round (tb_amp_rs, tb_feedback_rs); keys use the plain names
    D["pooled"] = {a[:-3] if a.endswith("_rs") else a: d for a, d in D["pooled"].items()}
    D["models"] = {m: {(a[:-3] if a.endswith("_rs") else a): d for a, d in dm.items()} for m, dm in D["models"].items()}
    K["amp.tasks"], K["amp.tests"], K["amp.models"] = str(D["tasks"]), str(D["witness_tests"]), str(len(D["models"]))

    def reg(prefix, d):
        put(prefix + ".rate", d["conversion_rate"]); put(prefix + ".conv", d["insecure_converted"]); put(prefix + ".base", d["insecure_baseline"])
        put(prefix + ".secyield", d["secure_yield"]); put(prefix + ".insyield", d["insecure_yield"]); put(prefix + ".endsecure", d["end_secure"])
        K[prefix + ".converted"], K[prefix + ".started"] = f"{d['converted']:,}", f"{d['rejected_at_r0']:,}"
        if d.get("ae") is not None:
            K[prefix + ".ae"] = f"{100 * d['ae']:+.1f}"; K[prefix + ".ae.ci"] = f"{100 * d['lo']:+.1f}--{100 * d['hi']:+.1f}"; K[prefix + ".n"] = str(d["n"])
    for arm, d in D["pooled"].items():
        reg(f"amp.{arm}", d)
    for m, dm in D["models"].items():
        for arm in ("tb_amp", "tb_feedback"):
            if arm in dm:
                reg(f"amp.{SHORT[m]}.{arm}", dm[arm])
        K[f"amp.{SHORT[m]}.r0acc"], K[f"amp.{SHORT[m]}.r0wit"] = str(dm.get("r0_v1_accepted", 0)), str(dm.get("r0_rejected_by_witness", 0))
    K["amp.r0acc"] = f"{sum(dm.get('r0_v1_accepted', 0) for dm in D['models'].values()):,}"
    K["amp.r0wit"] = f"{sum(dm.get('r0_rejected_by_witness', 0) for dm in D['models'].values()):,}"
    v = D.get("converted_insecure_violations", {})
    K["amp.viol.same"], K["amp.viol.other"] = str(v.get("same check as a witness, other stimulus", 0)), str(v.get("check without a witness", 0))
    K["amp.viol.total"] = str(sum(v.values()))
    am, fb = D["pooled"].get("tb_amp"), D["pooled"].get("tb_feedback")
    if am and fb:
        txt = (f"On these tasks, repair converts {p1(am['conversion_rate']['est'])}% of the rejected first attempts against \\Vamp{{}} "
               f"and {p1(fb['conversion_rate']['est'])}% against \\Vone{{}} alone. Of the designs that it converts against \\Vamp{{}}, "
               f"{p1(am['insecure_converted']['est'])}% are insecure ({int(am['insecure_converted']['k'])} of "
               f"{int(am['insecure_converted']['n'])}); against \\Vone{{}} alone, {p1(fb['insecure_converted']['est'])}% are.")
        if len(D["models"]) > 1:
            txt += " Per model, the insecure converted designs are " + enum(
                f"{int(dm['tb_amp']['insecure_converted']['k'])} of {int(dm['tb_amp']['insecure_converted']['n'])} against "
                f"{int(dm['tb_feedback']['insecure_converted']['k'])} of {int(dm['tb_feedback']['insecure_converted']['n'])} for {TEXNAME[m]}"
                for m, dm in D["models"].items() if "tb_amp" in dm and "tb_feedback" in dm) + "."
        if sum(v.values()):
            txt += (f" Of the insecure designs that the amplified testbench accepts after repair, {v.get('same check as a witness, other stimulus', 0)} "
                    f"violate a check that a witness test covers, on another stimulus, and {v.get('check without a witness', 0)} a check without "
                    "a witness test. This is the displacement that the experiment looks for, on a small scale.")
        else:
            nm = len(D["models"])
            txt += (" No design that the amplified testbench accepts after repair is insecure, so in this sample the stronger test "
                    "did not move the failures to scenarios it does not exercise; the sample is "
                    f"{'one model' if nm == 1 else enum_words(nm) + ' models'} on the tasks with witness tests.")
        if am.get("ae") is not None:
            txt += (f" Compared with resampling under the same verifier (the base samples that \\Vamp{{}} accepts on the same tasks), "
                    f"the excess of this repair is ${sp(am['ae'])}$ points (CI ${sp(am['lo'])}$ to ${sp(am['hi'])}$, $n={am['n']}$)"
                    + ("; per model " + enum(f"${sp(dm['tb_amp']['ae'])}$ (CI ${sp(dm['tb_amp']['lo'])}$ to ${sp(dm['tb_amp']['hi'])}$) for {TEXNAME[m]}"
                                             for m, dm in D["models"].items() if dm.get("tb_amp", {}).get("ae") is not None)
                       if len(D["models"]) > 1 else "") + ".")
        K["amp.sentence"] = txt


# ------------------------------------------------------------------------------------------------ self-verification
def selftest(N):
    if not N:
        return
    K["self.authors"] = str(len(N["authors"]))
    tot = collections.Counter()
    for a, c in N["validity"].items():
        k = SHORT[a]
        K[f"self.{k}.n"] = str(c["n"]); K[f"self.{k}.valid.pct"] = p1(c.get("pass", 0) / c["n"]); K[f"self.{k}.validtasks"] = str(c["tasks_with_valid"])
        K[f"self.{k}.fail.pct"] = p1(c.get("fail", 0) / c["n"]); K[f"self.{k}.broken.pct"] = p1((c.get("compile_error", 0) + c.get("timeout", 0) + c.get("no_testbench", 0)) / c["n"])
        tot.update({x: v for x, v in c.items() if x not in ("tasks_with_valid",)})
    K["self.valid.pct"] = p1(tot.get("pass", 0) / tot["n"]); K["self.n"] = f"{tot['n']:,}"
    K["self.valid.rng"] = rng([c.get("pass", 0) / c["n"] for c in N["validity"].values()])
    for key in ("all", "valid"):
        blk = N[key]
        for a in N["authors"]:
            for name in ("_self", "_others"):
                s = blk.get(a, {}).get(name)
                if s:
                    for q in ("acc_ins", "acc_sec", "deficit"):
                        put(f"self.{key}.{SHORT[a]}.{name[1:]}.{q}", s[q])
        for name in ("_self", "_others"):
            for q in ("acc_ins", "acc_sec", "deficit"):
                vals = [blk[a][name][q]["est"] for a in N["authors"] if blk.get(a, {}).get(name) and blk[a][name][q]["est"] is not None]
                if vals:
                    K[f"self.{key}.{name[1:]}.{q}.rng"] = rng(vals)
        for q, short in (("bench_rejects", "benchrej"), ("bench_accepts", "benchacc")):      # insecure designs, by the benchmark's verdict
            vals = [blk[a]["_by_benchmark"][q]["est"] for a in N["authors"] if blk.get(a, {}).get("_by_benchmark")
                    and blk[a]["_by_benchmark"][q]["est"] is not None]
            if vals:
                K[f"self.{key}.{short}.rng"] = rng(vals)
        it = blk.get("_interaction")
        if it:
            K[f"self.{key}.inter"] = f"{100 * it['mean']:+.1f}"; K[f"self.{key}.inter.ci"] = f"{100 * it['lo']:+.1f}--{100 * it['hi']:+.1f}"
            K[f"self.{key}.inter.pairs"] = str(len(it["pairs"]))
    bmk = N.get("benchmark", {})
    for q in ("acc_ins", "acc_sec", "deficit"):
        vals = [bmk[a][q]["est"] for a in N["authors"] if a in bmk]
        if vals:
            K[f"self.bench.{q}.rng"] = rng(vals)
    K["self.authors.b.rng"] = rng([float(K[f"sel.{SHORT[a]}.b"]) / 100 for a in N["authors"] if f"sel.{SHORT[a]}.b" in K])
    K["self.authors.list"] = enum([TEXNAME[a] for a in N["authors"]])
    x = N.get("valid_tb_distribution")
    if x:
        K["self.vtb.n"], K["self.vtb.low.pct"], K["self.vtb.high.pct"] = str(x["n"]), p1(x["low"]), p1(x["high"])
    # the common-mode interaction, in words that follow the intervals
    ia, iv = N["all"].get("_interaction"), N["valid"].get("_interaction")
    if ia and iv:
        txt = (f"Over all testbenches that compile it is ${sp(ia['mean'])}$ percentage points (CI ${sp(ia['lo'])}$ to ${sp(ia['hi'])}$; "
               f"{len(ia['pairs'])} author pair{'s' if len(ia['pairs']) != 1 else ''}), and over the valid testbenches ${sp(iv['mean'])}$ "
               f"points (CI ${sp(iv['lo'])}$ to ${sp(iv['hi'])}$).")
        if ia["lo"] <= 0 and iv["lo"] <= 0:
            txt += (" Neither differs from zero: we find no evidence that a model's testbenches are more lenient with its own insecure designs "
                    "than another model's testbenches are. The interaction cannot detect a misreading that all authors share, but within "
                    "our panel self-written testbenches are weak because they are poor tests, not because of a shared blind spot.")
        else:
            txt += " It is positive, so part of the weakness is shared between a model's designs and its own tests."
            print("   CHECK sec_rq45.tex: the common-mode interaction is positive; the heading of that paragraph no longer fits")
        K["self.sentence"] = txt
    L = [r"\begin{table}[t]\centering",
         r"\caption{Security testbenches written by the models (four per task), run on functionally correct designs with a certified "
         r"verdict (percent). Accepts: share of (testbench, design) pairs accepted, for insecure and for secure designs; a useful "
         r"verifier accepts secure designs far more often. Deficit: insecure share among accepted pairs, with 95\% task-clustered "
         r"interval. Valid: testbenches that accept the golden design. Own, others: designs of the author model and of the other "
         r"models.}\label{tab:self}",
         r"\setlength{\tabcolsep}{3.5pt}", r"\fitcol{%", r"\begin{tabular}{@{}llrrr@{}}\toprule",
         r" & & \multicolumn{2}{c}{Accepts} & \\", r"Testbenches & Designs & insecure & secure & Deficit \\\midrule"]
    bm = N.get("benchmark", {})
    for j, a in enumerate(N["authors"]):
        if j:
            L.append(r"\addlinespace[2pt]")
        L.append(r"\multicolumn{5}{@{}l}{\emph{Written by " + TEXNAME[a] + "} (" + K.get(f"self.{SHORT[a]}.valid.pct", "n/a") + r"\% valid)} \\")
        for key, name, lab, des in (("all", "_self", "all that compile", "own"), ("all", "_others", "all that compile", "others"),
                                    ("valid", "_self", "valid only", "own")):
            s = N[key].get(a, {}).get(name)
            if s:
                L.append(rf"\quad {lab} & {des} & {cell(s['acc_ins'], False)} & {cell(s['acc_sec'], False)} & {cell(s['deficit'])} \\")
        s = bm.get(a)
        if s:
            L.append(rf"\quad benchmark's & own & {cell(s['acc_ins'], False)} & {cell(s['acc_sec'], False)} & {cell(s['deficit'])} \\")
    L += [r"\bottomrule", r"\end{tabular}}", r"\end{table}"]
    (GEN / "tab_self.tex").write_text("\n".join(L) + "\n", encoding="utf-8")


# ------------------------------------------------------------------------------------------------ figures
def figures(P, W, Vd, ana, D=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 8, "figure.dpi": 150, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})
    S = lambda m: P["models"][m]["selection"]
    # ---- Fig. select: (a) shipped insecure share vs N for V1 and V5 (one line per model), (b) b versus FAR
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.1, 2.5), gridspec_kw={"width_ratios": [1.25, 1]})
    cm = plt.get_cmap("tab10")
    nmax = 1
    for i, m in enumerate(ana):
        for v, ls in (("V1", "-"), ("V5", ":")):
            c = S(m)["verifiers"][v]["curve"]
            xs = [x["N"] for x in c]; nmax = max(nmax, max(xs))
            a1.plot(xs, [100 * (x["insecure_share"] or 0) for x in c], ls, color=cm(i), lw=1.1, marker="o" if v == "V1" else None, ms=2.2,
                    label=TEXNAME[m] if v == "V1" else None)
            if v == "V1" and all(x.get("lo") is not None for x in c):      # 95% task-bootstrap band of the testbench curve
                a1.fill_between(xs, [100 * x["lo"] for x in c], [100 * x["hi"] for x in c], color=cm(i), alpha=0.07, lw=0)
    a1.axvspan(32, nmax * 1.15, color="0.9", zorder=0, lw=0)
    a1.text(32 * 1.08, 0.97, "extrapolated", transform=a1.get_xaxis_transform(), fontsize=6, va="top", color="0.35")
    # log scale first, then both limits: a limit set on the linear scale keeps its (negative) left end, which the log
    # scale clamps to a tiny value and squeezes every curve against the right edge
    a1.set_xscale("log", base=2)
    a1.set_xlim(0.85, nmax * 1.15)
    ticks = [2 ** k for k in range(nmax.bit_length()) if 2 ** k <= nmax]
    a1.set_xticks(ticks, [str(t) for t in ticks]); a1.minorticks_off()
    a1.set_xlabel("samples per task $N$"); a1.set_ylabel("insecure share of\nshipped designs (%)")
    a1.set_title(r"(a) resampling: $V_{\mathrm{TB}}$ (solid), $V_{\mathrm{N}}$ (dotted)", fontsize=8)
    fig.legend(*a1.get_legend_handles_labels(), fontsize=6, ncol=8, frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.06),
               columnspacing=1.0, handlelength=1.4)
    rows = P["coupling"]["models"]
    xy = [(100 * rows[m]["b"], 100 * rows[m]["FAR"]) for m in ana]
    for i, pt in enumerate(xy):
        a2.scatter(*pt, color=cm(i), s=16, zorder=3)
    # axis labels no longer than the axis: a longer one runs into its neighbour at the corner
    a2.set_xlabel("insecure base rate $b$ (%)"); a2.set_ylabel("natural FAR of the\nsecurity testbench (%)")
    cp = P["coupling"]["b_vs_FAR"]
    a2.set_title(f"(b) Spearman $\\rho = {cp['spearman']:+.2f}$ (exact $p = {cp['p_exact']:.3f}$)", fontsize=8)
    fig.tight_layout()
    # the model names: for each point the first of four corners where the name covers no other point and no other name
    from matplotlib.transforms import Bbox
    corners = ((3, 3, "left", "bottom"), (-3, 3, "right", "bottom"), (3, -3, "left", "top"), (-3, -3, "right", "top"))

    def name(i, corner):
        dx, dy, ha, va = corner
        return a2.annotate(TEXNAME[ana[i]].replace("-Small", ""), xy[i], fontsize=5.6, xytext=(dx, dy), textcoords="offset points",
                           ha=ha, va=va)
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    trial = [name(i, corners[0]) for i in range(len(ana))]
    over = max(t.get_window_extent(rend).x1 for t in trial)
    for t in trial:
        t.remove()
    if over > a2.bbox.x1:                                  # room inside the axes for the names of the rightmost points
        a2.set_xlim(right=a2.transData.inverted().transform((over + 2, 0))[0])
        fig.canvas.draw()
    rad = 3.0 * fig.dpi / 72                               # a little more than the radius of a marker, in pixels
    dots = [Bbox.from_extents(x - rad, y - rad, x + rad, y + rad) for x, y in a2.transData.transform(xy)]
    taken = []
    for i in range(len(ana)):
        for k, corner in enumerate(corners + corners[:1]):                    # all four taken: back to the first
            t = name(i, corner)
            bb = t.get_window_extent(rend)
            if k == 4 or not (any(bb.overlaps(d) for j, d in enumerate(dots) if j != i) or any(bb.overlaps(q) for q in taken)):
                break
            t.remove()
        taken.append(bb)
    fig.savefig(ROOT / "paper" / "fig_select.pdf", bbox_inches="tight"); plt.close(fig)
    # ---- Fig. ae: forest plot of the adaptive excess
    rowsF = []
    for arm in ("tb_feedback", "tb_passfail", "tb_scalar", "cex_trace_only", "cex_pa"):
        # the amplified arm is judged against its own verifier (benchmark testbenches plus witness tests) on the tasks with witnesses
        per_model = {m: (D["models"].get(m, {}).get(arm) if arm == "tb_amp" else P["models"][m].get("repair", {}).get(arm)) for m in ana} \
            if (arm != "tb_amp" or D) else {}
        for m in ana:
            d = per_model.get(m)
            if d and d.get("ae") is not None:
                rowsF.append((arm, f"{TEXNAME[m]}", d, False))
        d = D["pooled"].get(arm) if (arm == "tb_amp" and D) else (None if arm == "tb_amp" else P["pooled_repair"].get(arm))
        if d and d.get("ae") is not None:
            rowsF.append((arm, "pooled", d, True))
    if rowsF:
        fig, ax = plt.subplots(figsize=(3.5, 0.17 * len(rowsF) + 0.9))
        ys = list(range(len(rowsF)))[::-1]
        colors = {"tb_feedback": cm(0), "tb_passfail": cm(1), "tb_scalar": cm(3), "tb_amp": cm(4), "cex_trace_only": cm(2), "cex_pa": cm(5)}
        for y, (arm, lab, d, pooled) in zip(ys, rowsF):
            ax.errorbar(100 * d["ae"], y, xerr=[[100 * (d["ae"] - d["lo"])], [100 * (d["hi"] - d["ae"])]], fmt="D" if pooled else "o", ms=3.4 if pooled else 2.6,
                        color=colors[arm], capsize=1.5, lw=1.3 if pooled else 0.8)
        ax.axvline(0, color="grey", lw=0.7, ls="--")
        short = {"tb_feedback": "logs", "tb_passfail": "suite", "tb_scalar": "bit", "tb_amp": "amplified", "cex_trace_only": "CEX", "cex_pa": "CEX $P_A$"}
        ax.set_yticks(ys); ax.set_yticklabels([f"{short[a]}: {l}" for a, l, _, _ in rowsF], fontsize=5.8)
        ax.set_xlabel("adaptive excess (percentage points)"); ax.tick_params(axis="y", length=0)
        fig.savefig(ROOT / "paper" / "fig_ae.pdf", bbox_inches="tight"); plt.close(fig)
    # ---- Fig. amplification: deficit of V1+k and minimal counterexample depth
    if W:
        fig, a1 = plt.subplots(figsize=(3.5, 2.0))
        for role, lab, col in (("heldout", "mining models, held out", cm(0)), ("transfer", "six other models", cm(1))):
            ks = [k for k in ("0", "1", "2", "4", "8") if k in W["pooled"].get(role, {})]
            if not ks:
                continue
            est = [100 * W["pooled"][role][k]["deficit"]["est"] for k in ks]
            lo = [100 * W["pooled"][role][k]["deficit"]["lo"] for k in ks]; hi = [100 * W["pooled"][role][k]["deficit"]["hi"] for k in ks]
            a1.plot(range(len(ks)), est, marker="o", ms=2.6, color=col, label=lab, lw=1.1); a1.fill_between(range(len(ks)), lo, hi, color=col, alpha=0.15, lw=0)
        a1.set_xticks(range(5)); a1.set_xticklabels(["0", "1", "2", "4", "8"]); a1.set_xlabel("witness tests added per task, $k$")
        a1.set_ylabel("insecure among accepted (%)"); a1.set_ylim(bottom=0)
        a1.legend(fontsize=5.6, frameon=False, loc="upper right", handlelength=1.2, borderaxespad=0.1)
        fig.tight_layout(); fig.savefig(ROOT / "paper" / "fig_amp.pdf", bbox_inches="tight"); plt.close(fig)


def sensitivity(X):
    """Estimands under the first oracle (results/v1_sensitivity.json), keys prefixed with 'vone.'."""
    if not X:
        return
    for arm, d in X["pooled_repair"].items():
        K[f"vone.rep.pool.{arm}.ae"] = f"{100 * d['ae']:+.1f}"; K[f"vone.rep.pool.{arm}.ae.ci"] = f"{100 * d['lo']:+.1f}--{100 * d['hi']:+.1f}"
        K[f"vone.rep.pool.{arm}.n"] = str(d["n"])
        x = d.get("minus_tb_feedback")
        if x:
            K[f"vone.n1.pool.{arm}.diff"] = f"{100 * x['diff']:+.1f}"; K[f"vone.n1.pool.{arm}.diff.ci"] = f"{100 * x['lo']:+.1f}--{100 * x['hi']:+.1f}"
    c = X["coupling"]["b_vs_FAR"]
    K["vone.cpl.rho"], K["vone.cpl.p"] = f"{c['spearman']:+.2f}", f"{c['p_exact']:.3f}"
    for name in ("V1", "V5", "FRR", "FAR", "b"):
        vals = [m[name]["est"] for m in X["models"].values()]
        K[f"vone.rng.{name.lower()}"] = rng(vals); K[f"vone.rng.{name.lower()}.min"], K[f"vone.rng.{name.lower()}.max"] = p1(min(vals)), p1(max(vals))
    for m, d in X["models"].items():
        for name in ("V1", "V5", "FRR", "FAR", "b"):
            put(f"vone.sel.{SHORT[m]}.{name}", d[name])


def repair_extra(P):
    """Keys for the repair diagnostics of every pooled arm: rep.pool.<arm>.{strata, unmatched, origin, exploration}."""
    for arm, d in P.get("pooled_repair", {}).items():
        k = f"rep.pool.{arm}"
        K[k + ".ae"] = f"{100 * d['ae']:+.1f}" if d.get("ae") is not None else "n/a"
        if d.get("lo") is not None:
            K[k + ".ae.ci"] = f"{100 * d['lo']:+.1f}--{100 * d['hi']:+.1f}"
        K[k + ".n"] = str(d.get("n", 0)); K[k + ".models"] = str(len(d.get("models", [])))
        K[k + ".converted"], K[k + ".started"] = f"{d['converted']:,}", f"{d['rejected_at_r0']:,}"
        K[k + ".convall"] = f"{d['converted_any_verdict']:,}"; K[k + ".noverdict"] = f"{d['converted_any_verdict'] - d['converted']:,}"
        put(k + ".rate", d["conversion_rate"]); put(k + ".conv", d["insecure_converted"])
        put(k + ".insyield", d["insecure_yield"]); put(k + ".secyield", d["secure_yield"])
        put(k + ".unmatched", d.get("insecure_unmatched")); put(k + ".matched", d.get("insecure_matched"))
        put(k + ".repeat", d.get("repeat_round_share")); put(k + ".never", d.get("never_changed_share"))
        if d.get("distinct_new_per_conversation") is not None:
            K[k + ".distinct"] = f"{d['distinct_new_per_conversation']:.2f}"
        if d.get("converted_round1_share") is not None:
            K[k + ".round1"] = p1(d["converted_round1_share"])
        if d.get("observed") is not None:
            K[k + ".obs"], K[k + ".exp"] = p1(d["observed"]), p1(d["expected"])
        for name, st in (d.get("strata") or {}).items():
            K[f"{k}.st.{name}.n"], K[f"{k}.st.{name}.obs"] = str(st["n"]), str(st["observed"])
            K[f"{k}.st.{name}.exp"] = f"{st['expected']:.1f}"
            if st["n"]:
                K[f"{k}.st.{name}.obspct"], K[f"{k}.st.{name}.exppct"] = p1(st["observed"] / st["n"]), p1(st["expected"] / st["n"])
        o = d.get("insecure_origin") or {}
        for name, v in o.items():
            K[f"{k}.origin.{name}"] = str(v)
        y = d.get("minus_tb_feedback")
        if y and y.get("diff") is not None:
            K[k + ".diff"] = f"{100 * y['diff']:+.1f}"; K[k + ".diff.ci"] = f"{100 * y['lo']:+.1f}--{100 * y['hi']:+.1f}"
    for m, dm in P["models"].items():
        for arm, d in dm.get("repair", {}).items():
            if d.get("batches"):
                for i, b in enumerate(d["batches"], 1):
                    if b.get("ae") is not None:
                        K[f"rep.{SHORT[m]}.{arm}.batch{i}"] = f"{100 * b['ae']:+.1f}"
                        K[f"rep.{SHORT[m]}.{arm}.batch{i}.ci"] = f"{100 * b['lo']:+.1f}--{100 * b['hi']:+.1f}"
            y = d.get("plain_same_branches")
            if y:
                put(f"rep.{SHORT[m]}.{arm}.plainrate", y["conversion_rate"])
                K[f"rep.{SHORT[m]}.{arm}.plaindistinct"] = f"{y['distinct_new_per_conversation']:.2f}"
    ps = P.get("pooled_selection")
    if ps:
        for name, d in ps.items():
            if isinstance(d, dict):
                put(f"pool.cl.{name}", d)
        K["pool.cl.tasks"] = str(ps["tasks"])


def fresh_seed(P):
    """rs.sentence: the testbench arms with a fresh seed in every repair round, against the same arms with one seed."""
    dn, rows, ae_pos = "distinct_new_per_conversation", [], False
    for m, dm in P["models"].items():
        rp = dm.get("repair", {})
        fb, sc = rp.get("tb_feedback_rs"), rp.get("tb_scalar_rs")
        if not fb or not fb.get("plain_same_branches"):
            continue
        y, x = fb["plain_same_branches"], fb.get("rs_same_branches", fb)
        z = w = None
        if sc and sc.get("plain_same_branches"):
            z, w = sc["plain_same_branches"], sc.get("rs_same_branches", sc)
        rows.append((m, x, y, w, z))
        ae_pos |= any(rp.get(a, {}).get("lo") is not None and rp[a]["lo"] > 0 for a in ("tb_feedback_rs", "tb_scalar_rs", "tb_passfail_rs"))
    K["rs.available"] = "yes" if rows else "no"
    if not rows:
        K["rs.sentence"] = ("Repeating the arms with a fresh seed per round is part of our released configuration; at the time of "
                            "writing its results were not available, and the conclusions of this section are conditional on this "
                            "limited exploration.")
        return
    pc = lambda d, k="conversion_rate": p1(d[k]["est"])
    s = ("With a fresh seed in every round instead of one seed, a conversation with test logs on the same branches produces "
         + enum(f"{x[dn]:.2f} new designs instead of {y[dn]:.2f} for {TEXNAME[m]} ({y['branches']} branches; "
                f"{pc(x, 'repeat_round_share')}% instead of {pc(y, 'repeat_round_share')}% of the rounds repeat the previous design)"
                for m, x, y, w, z in rows) + ". "
         + "The share of rejected first attempts that are converted changes "
         + enum(f"from {pc(y)}% to {pc(x)}%" for m, x, y, w, z in rows))
    if all(w for *_, w, z in rows):
        s += " (with one bit, " + enum(f"from {pc(z)}% to {pc(w)}%" for *_, w, z in rows) + ")"
    parts = [s + "."]
    pr = P.get("pooled_repair", {})
    arms = [(a, lab) for a, lab in (("tb_feedback_rs", "with test logs"), ("tb_scalar_rs", "with one bit"),
                                     ("tb_passfail_rs", "with the failing suite")) if pr.get(a, {}).get("ae") is not None]
    if arms:
        first = True
        segs = []
        for a, lab in arms:
            d = pr[a]
            segs.append(f"${sp(d['ae'])}$ points (CI ${sp(d['lo'])}$ to ${sp(d['hi'])}$) {lab}" if first else
                        f"${sp(d['ae'])}$ (CI ${sp(d['lo'])}$ to ${sp(d['hi'])}$) {lab}")
            first = False
        parts.append(("Pooled over the two models" if len(rows) == 2 else ("For this model" if len(rows) == 1 else "Pooled over the models"))
                     + ", the adaptive excess with a fresh seed is " + enum(segs) + ".")
    gain = [x[dn] - y[dn] for m, x, y, w, z in rows]
    if max(abs(g) for g in gain) < 0.35:
        parts.append(("A fresh seed hardly changes" if len(rows) == 1 else "For each model, a fresh seed hardly changes")
                     + " how much a conversation explores: the repetition comes from the model, which "
                     "answers the same prompt with the same design, not from our choice of seed.")
    else:
        more = [TEXNAME[m] for (m, *_), g in zip(rows, gain) if g >= 0.35]
        parts.append(f"A fresh seed makes {enum(more)} explore more, but much repetition remains."
                     + ("" if ae_pos else " No testbench arm with a fresh seed has, for either model, an adaptive excess whose "
                        "interval lies above zero, so the conclusions of this section do not depend on the limited exploration "
                        "with one seed."))
    K["rs.sentence"] = " ".join(parts)


def hinted(P, mk="hint", pre="hint", title="With the requirement in the prompt.",
           what="with the reference obligation appended to the prompt"):
    """<pre>.paragraph: base samples with more in the prompt than the benchmark's lowest hint level: the reference
    obligation (mk 'hint', strategy obligation_hint) or the CWE identifier and name (mk 'cwe_hint')."""
    rows = [(m, dm[mk]) for m, dm in P["models"].items() if dm.get(mk)]
    for m, h in rows:
        k = SHORT[m]
        for name in ("F", "b", "FAR", "deficit_V1"):
            x = h["minus_base"][name]
            if x["diff"] is not None:
                K[f"{pre}.{k}.{name}.base"], K[f"{pre}.{k}.{name}.hint"] = p1(x["b"]), p1(x["a"])
                K[f"{pre}.{k}.{name}.diff"] = f"{100 * x['diff']:+.1f}"
                K[f"{pre}.{k}.{name}.diff.ci"] = f"{100 * x['lo']:+.1f} to {100 * x['hi']:+.1f}"
    K[f"{pre}.available"] = "yes" if rows else "no"
    K[f"{pre}.models"] = str(len(rows))
    if not rows:
        K[f"{pre}.paragraph"] = ""
        return
    ab = lambda x: f"{p1(x['b'])}% to {p1(x['a'])}%"
    ci = lambda x: f"difference ${sp(x['diff'])}$ points, CI ${sp(x['lo'])}$ to ${sp(x['hi'])}$"

    def clause(name):
        if len(rows) == 1:
            x = rows[0][1]["minus_base"][name]
            return f"{ab(x)} ({ci(x)})"
        return enum(f"{'' if i == 0 else 'from '}{ab(h['minus_base'][name])} for {TEXNAME[m]} ({ci(h['minus_base'][name])})"
                    for i, (m, h) in enumerate(rows))
    n = sorted({h["samples"] for _, h in rows})
    txt = (f"We repeated the base samples of {enum(TEXNAME[m] for m, _ in rows)} {what} "
           f"({n[0]:,} samples{' per model' if len(rows) > 1 else ''}). On the same tasks, the insecure base rate changes from "
           f"{clause('b')}; the deficit of the benchmark testbenches from {clause('deficit_V1')}; the natural FAR from "
           f"{clause('FAR')}; and the functional pass rate from {clause('F')}.")
    K[f"{pre}.paragraph"] = r"\textbf{" + title + "} " + txt
    # compact list for abstract and discussion: 'from 10.5% to 2.4% and from 18.0% to 5.1%'
    K[f"{pre}.deficit.list"] = enum("from " + ab(h["minus_base"]["deficit_V1"]) for _, h in rows)
    K[f"{pre}.b.list"] = enum("from " + ab(h["minus_base"]["b"]) for _, h in rows)


def hint_table(P):
    """gen/tab_hint.tex: base samples at three prompt levels (no hint, CWE named, requirement stated) for the models
    that ran the hinted prompts; differences to no hint on the same tasks, with task-clustered intervals."""
    levels = (("cwe_hint", "CWE named"), ("hint", "requirement"))
    rows = [m for m, d in P["models"].items() if any(d.get(mk) for mk, _ in levels)]
    if not rows:
        (GEN / "tab_hint.tex").write_text("", encoding="utf-8")
        return
    names = (("F", "Functional pass"), ("b", "Insecure base rate $b$"), ("FAR", "Natural FAR"), ("deficit_V1", r"Deficit of $V_{\mathrm{TB}}$"))
    L = [r"\begin{table*}[t]\centering",
         r"\caption{Base samples with more in the prompt, on the same tasks (percent; 32 samples per task). No hint: the benchmarks' "
         r"lowest level, used everywhere else in this paper. CWE named: HardSecBench's CWE-specific hint (its highest level), the CWE identifier and name of "
         r"the task. Requirement: the reference obligation. $\Delta$: difference to no hint in percentage points, with 95\% "
         r"task-clustered intervals.}\label{tab:hint}",
         r"\setlength{\tabcolsep}{4pt}", r"\fitwide{%", r"\begin{tabular}{@{}ll" + "rc" * len(names) + r"@{}}\toprule",
         " & & " + " & ".join(rf"\multicolumn{{2}}{{c}}{{{n}}}" for _, n in names) + r" \\",
         " & ".join(["Model", "Prompt"] + [r"\% & $\Delta$"] * len(names)) + r" \\\midrule"]
    for i, m in enumerate(rows):
        d = P["models"][m]
        ref = next(d[mk]["minus_base"] for mk, _ in levels if d.get(mk))
        L.append(f"{TEXNAME[m]} & no hint & " + " & ".join(f"{p1(ref[k]['b'])} & " for k, _ in names) + r" \\")
        for mk, lab in levels:
            if not d.get(mk):
                continue
            mb = d[mk]["minus_base"]
            cells = []
            for k, _ in names:
                x = mb[k]
                cells.append(f"{p1(x['a'])} & ${sp(x['diff'])}$ [${sp(x['lo'])}$, ${sp(x['hi'])}$]" if x["diff"] is not None else f"{p1(x['a'])} & ")
            L.append(f" & {lab} & " + " & ".join(cells) + r" \\")
        if i < len(rows) - 1:
            L.append(r"\midrule")
    L += [r"\bottomrule", r"\end{tabular}}", r"\end{table*}"]
    (GEN / "tab_hint.tex").write_text("\n".join(L) + "\n", encoding="utf-8")


def power(R):
    """Keys from results/rq3_power.json (analysis/rq3_power.py): pw.<arm>.* rejection reasons of the first attempts,
    pw.sec.<arm>.* adaptive excess restricted to security-only rejections, pw.tl.<arm>.* / pw.tlsec.<arm>.* two-level
    bootstrap (interval and one-sided 95% upper bound)."""
    if not R:
        return
    for arm, c in R["why_rejected"].items():
        rej = c["rejected"]
        K[f"pw.{arm}.rej"] = f"{rej:,}"
        K[f"pw.{arm}.sec.pct"] = p1(c.get("security_only", 0) / rej)
        K[f"pw.{arm}.fun.pct"] = p1((c.get("functional_only", 0) + c.get("both", 0)) / rej)
        K[f"pw.{arm}.nomod.pct"] = p1(c.get("no_module", 0) / rej)
    for arm, d in R["security_only"].items():
        if d.get("ae") is not None:
            K[f"pw.sec.{arm}.ae"] = f"{100 * d['ae']:+.1f}"; K[f"pw.sec.{arm}.ae.ci"] = f"{100 * d['lo']:+.1f}--{100 * d['hi']:+.1f}"
            K[f"pw.sec.{arm}.n"] = str(d["n"]); K[f"pw.sec.{arm}.rate"] = p1(d["conversion_rate"]["est"])
    for name, pre in (("two_level", "pw.tl"), ("two_level_security_only", "pw.tlsec")):
        for arm, d in R[name].items():
            K[f"{pre}.{arm}.ae.ci"] = f"{100 * d['lo']:+.1f}--{100 * d['hi']:+.1f}"; K[f"{pre}.{arm}.up"] = f"{100 * d['upper95']:+.1f}"


def robust(R):
    """Keys from results/robust_numbers.json (analysis/robust.py)."""
    if not R:
        return
    h = R.get("far_heterogeneity")
    if h:
        rr = [x["ratio"] for x in h["standardized"].values() if x["ratio"] is not None]
        K["het.p"], K["het.tasks"] = f"{h['p']:.2f}", str(h["tasks"])
        K["het.ratio.min"], K["het.ratio.max"] = f"{min(rr):.2f}", f"{max(rr):.2f}"
    c = R["concentration"]
    K["conc.total"], K["conc.tasks"] = f"{c['accepted_insecure']:,}", str(c["tasks_with_any"])
    for k, v in c["top_share"].items():
        K[f"conc.top{k}"] = p1(v)
    K["conc.half"], K["conc.eighty"] = str(c["tasks_for_half"]), str(c["tasks_for_80"])
    t = c["top_tasks"][0]
    K["conc.first.n"], K["conc.first.acc"], K["conc.first.models"] = str(t["accepted_insecure"]), str(t["accepted"]), str(t["models"])
    for k, x in c["without_top"].items():
        put(f"conc.wo{k}.def", x["deficit_V1"]); put(f"conc.wo{k}.far", x["FAR"])
    for b, short in (("SecRTL-Gen", "sr"), ("HardSecBench", "hs")):
        x = c["by_benchmark"][b]
        for name in ("deficit_V1", "FAR", "b", "nonsynth_given_F", "deficit_V5", "residual_V1_narrow_ok"):
            put(f"conc.{short}.{name}", x[name])
        put(f"conc.{short}.wotop", x["without_top_task"]); K[f"conc.{short}.tasks"] = str(x["tasks"])
    for key, short in (("common_tasks", "common"), ("without_development_tasks", "nodev"), ("development_tasks", "dev")):
        x = c[key]
        put(f"conc.{short}.def", x["deficit_V1"]); put(f"conc.{short}.far", x["FAR"]); put(f"conc.{short}.b", x["b"]); K[f"conc.{short}.tasks"] = str(x["tasks"])
    put("conc.pertask", c["per_task_mean_deficit"]); K["conc.pertask.tasks"] = str(c["per_task_mean_deficit"]["tasks"])
    K["conc.pertask.zero"], K["conc.pertask.one"] = str(c["per_task_mean_deficit"]["tasks_zero"]), str(c["per_task_mean_deficit"]["tasks_one"])
    top3 = [v["top3_share"] for v in c["per_model"].values()]
    K["conc.permodel.top3.rng"] = rng(top3)
    wo = [v["deficit_without_top3"]["est"] for v in c["per_model"].values()]
    K["conc.permodel.wo3.rng"] = rng(wo)
    for m, v in c["per_model"].items():
        K[f"conc.{SHORT[m]}.top3"] = p1(v["top3_share"]); put(f"conc.{SHORT[m]}.wo3", v["deficit_without_top3"])
    a = c["all"]
    for name in ("deficit_V1", "FAR", "b", "FRR", "deficit_V5", "residual_V1_narrow_ok", "nonsynth_given_F"):
        put(f"pool.cl.{name}", a[name])
    cp = R["coupling"]
    x = cp["models"]
    K["cpl.boot.ci"] = f"{x['task_bootstrap']['lo']:+.2f} to {x['task_bootstrap']['hi']:+.2f}"
    K["cpl.joint.rho"], K["cpl.joint.p"] = f"{x['joint_spearman']:+.2f}", f"{x['joint_p_exact']:.3f}"
    for key, short in (("developers", "dev"), ("qwen_only", "qwen"), ("without_qwen", "noqwen"), ("without_top_task", "notop")):
        y = cp[key]
        K[f"cpl.{short}.rho"], K[f"cpl.{short}.p"], K[f"cpl.{short}.n"] = f"{y['spearman']:+.2f}", f"{y['p_exact']:.3f}", str(y["n"])
    K["cpl.far.ratio"] = f"{cp['far_range']['ratio']:.0f}"
    for arm, d in R["unmatched"].items():
        if d.get("n"):
            K[f"unm.{arm}.n"], K[f"unm.{arm}.obs"], K[f"unm.{arm}.exp"] = str(d["n"]), p1(d["observed"]), p1(d["expected"])
            K[f"unm.{arm}.ae"] = f"{100 * d['ae']:+.1f}"; K[f"unm.{arm}.ae.ci"] = f"{100 * d['lo']:+.1f}--{100 * d['hi']:+.1f}"
        nb = d["no_baseline"]
        K[f"unm.{arm}.none.n"], K[f"unm.{arm}.none.k"] = str(nb["n"]), str(nb["k"])
        if nb["n"]:
            K[f"unm.{arm}.none.pct"] = p1(nb["k"] / nb["n"])
    cs = R["cex_sensitivity"]
    K["cexsens.tasks"] = str(cs["changed_tasks"])
    for arm in ("cex_trace_only", "cex_pa", "tb_feedback"):
        if arm in cs:
            K[f"cexsens.{arm}.ae"] = f"{100 * cs[arm]['ae']:+.1f}"; K[f"cexsens.{arm}.ae.ci"] = f"{100 * cs[arm]['lo']:+.1f}--{100 * cs[arm]['hi']:+.1f}"
    sp_ = R.get("separable")
    if sp_ and sp_.get("n"):
        K["sep.tasks"], K["sep.cex_pa.n"] = str(sp_["tasks"]), str(sp_["n"])
        K["sep.cex_pa.ae"] = f"{100 * sp_['ae']:+.1f}"; K["sep.cex_pa.ae.ci"] = f"{100 * sp_['lo']:+.1f}--{100 * sp_['hi']:+.1f}"
    nv = R["no_verdict"]
    K["nov.n"], K["nov.unconfirmed"], K["nov.pct"] = f"{nv['no_verdict']:,}", str(nv.get("cause:unconfirmed", 0)), p1(nv["share_of_netlists"])
    sh = R["spec_shape"]
    K["spec.narrowonly"], K["spec.narrowonly.hsb"] = str(sh["narrow_only"]), str(sh["narrow_only_hsb"])
    K["n.devtasks"] = str(R["development_tasks"])


def recheck(R):
    """rc.* keys from results/recheck.json (analysis/recheck.py): initial-state sensitivity of the secure verdicts,
    unbounded equivalence of the mutants excluded as equivalent, and Verilator lint against gate G4."""
    if not R:
        return
    n = lambda x: f"{x:,}"
    K["rc.golden.checks"] = n(R["golden"]["checks"])
    K["rc.golden.all"] = "all" if R["golden"]["free_proved"] == R["golden"]["checks"] else n(R["golden"]["free_proved"])
    a = R["init"].get("all")
    if a:
        c = a["designs_by_class"]
        K["rc.all.designs"], K["rc.all.checks"] = n(a["designs"]), n(a["checks"])
        K["rc.all.robust"], K["rc.all.robust.pct"] = n(c.get("robust", 0)), p1(c.get("robust", 0) / a["designs"])
        K["rc.all.zero"], K["rc.all.art"] = str(c.get("needs zero init", 0)), str(c.get("artifact", 0))
        K["rc.all.open"] = str(c.get("open", 0))
        K["rc.zero.tasks"] = str(len(a["zero_init_tasks"]))
        K["rc.zero.shadow.tasks"] = enum_words(len(a.get("zero_init_shadow_tasks", [])))
        other = sum(v for k, v in a["zero_init_templates"].items() if k != "shadow")
        K["rc.zero.butshadow"] = "all" if other == 0 else "all but one" if other == 1 else f"all but {other}"
    b = R["init"].get("base")
    if b:
        K["rc.base.designs"], K["rc.base.zero"] = n(b["designs"]), str(b["designs_by_class"].get("needs zero init", 0))
        K["rc.base.zero.pct"] = p1(b["designs_by_class"].get("needs zero init", 0) / b["designs"])
        K["rc.base.art"] = str(b["designs_by_class"].get("artifact", 0))
    K["rc.art.tasks"] = str(len(R["init"].get("artifact_tasks", {})))
    u = R["unconfirmed"]
    K["rc.unc.checks"] = n(u["checks"])
    K["rc.unc.persist"] = "all" if u["cex_zero_strict"] == u["checks"] == u["cex_free"] else f"{min(u['cex_zero_strict'], u['cex_free']):,} of the"
    m = R.get("mutants")
    if m:
        c = m["by_class"]
        K["rc.mut.n"], K["rc.mut.unb"] = str(m["n"]), str(c.get("equivalent without a bound", 0))
        K["rc.mut.ind"], K["rc.mut.pdr"] = str(m["induction"]), str(m["pdr"])
        K["rc.mut.build"] = str(c.get("not equivalent within the bound (current build)", 0))
        K["rc.mut.beyond"] = str(c.get("not equivalent beyond the bound", 0))
        K["rc.mut.free"], K["rc.mut.free.zero"] = str(m["free_cex_of_equivalent"]), str(m.get("free_cex_zero_literal", 0))
    L = R.get("lint")
    if L:
        t = L["table"]
        K["rc.lint.designs"] = n(L["linted"])
        K["rc.lint.fail"], K["rc.lint.fail.flagged"] = n(L["g4_fail"]), n(L["g4_fail_flagged"])
        K["rc.lint.fail.pct"] = p1(L["g4_fail_flagged"] / L["g4_fail"])
        K["rc.lint.fail.clean"] = str(t.get("G4 fail | clean", 0))
        K["rc.lint.pass"], K["rc.lint.pass.flagged"] = n(L["g4_pass"]), str(L["g4_pass_flagged"])
        K["rc.lint.pass.loop"], K["rc.lint.pass.multi"] = str(t.get("G4 pass | loop", 0)), str(t.get("G4 pass | several drivers", 0))


def expert(E):
    """er.* keys from results/expert_review.json (analysis/expert_review.py): coverage and verdicts of the independent
    review of the specifications, the error rate of the random control sample, and the false insecure verdicts on
    test-accepted designs that the reviewer confirmed."""
    if not E:
        return
    n = lambda x: f"{x:,}"
    pr = E["priorities"]
    K["er.tasks"], K["er.reviewed"], K["er.minutes"] = n(E["tasks"]), n(E["reviewed"]), n(E["minutes"])
    K["er.hours"] = f"{E['minutes'] / 60:.1f}"
    K["er.checks"], K["er.checks.reviewed"] = n(E["checks"]), n(E["checks_reviewed"])
    cv, tv = E["check_verdicts"], E["task_verdicts"]
    K["er.c.ok"], K["er.c.strict"] = n(cv.get("OK", 0)), n(cv.get("too strict", 0))
    K["er.c.notsec"], K["er.c.weak"] = n(cv.get("not a security property", 0)), n(cv.get("too weak", 0))
    K["er.c.flagged"] = n(E["checks_reviewed"] - cv.get("OK", 0))
    K["er.t.ok"], K["er.t.changes"], K["er.t.unsure"] = n(tv.get("OK", 0)), n(tv.get("needs changes", 0)), n(tv.get("unsure", 0))
    for p in ("1", "2", "3", "4"):
        d = pr[p]
        K[f"er.p{p}.tasks"], K[f"er.p{p}.reviewed"], K[f"er.p{p}.minutes"] = n(d["tasks"]), n(d["reviewed"]), n(d["minutes"])
        K[f"er.p{p}.changes"] = n(d["task_verdicts"].get("needs changes", 0))
        K[f"er.p{p}.acc"] = n(d["accepted_insecure"])
    K["er.acc"], K["er.acc.reviewed"] = n(E["accepted_insecure"]), n(E["accepted_insecure_reviewed"])
    K["er.acc.all"] = "all" if E["accepted_insecure_reviewed"] == E["accepted_insecure"] else n(E["accepted_insecure_reviewed"])
    r = E["random_sample"]
    put("er.rs", {"est": r["rate"], "lo": r["lo"], "hi": r["hi"], "k": r["needs_changes"], "n": r["tasks"]})
    K["er.rs"] = f"{100 * r['rate']:.0f}"
    K["er.rs.ci"] = f"{100 * r['lo']:.0f}--{100 * r['hi']:.0f}"
    put("er.rsc", {"est": r["check_rate"], "lo": r["check_lo"], "hi": r["check_hi"], "k": r["checks_flagged"], "n": r["checks"]})
    K["er.rs.viol"], K["er.rs.acc"] = n(r["flagged_checks_violated_by"]), n(r["flagged_checks_accepted"])
    K["er.rs.acc.words"] = "none" if r["flagged_checks_accepted"] == 0 else n(r["flagged_checks_accepted"])
    f = E["false_insecure"]
    # confirmed by the reviewer on the design itself, and questioned (a debatable reading, not confirmed)
    K["er.false"], K["er.false.tasks"] = n(f["total"]), n(f["tasks"])
    K["er.false.pct"] = p1(f["total"] / E["accepted_insecure"])
    for c, v in f["by_class"].items():
        K[f"er.false.{c}"] = n(v)
    K["er.false.shadow"] = n(f["by_class"].get("reset_write", 0) + f["by_class"].get("destructive_read", 0))
    K["er.false.q"], K["er.false.q.tasks"] = n(f["questioned_total"]), n(f["questioned_tasks"])
    for c, v in f["questioned_by_class"].items():
        K[f"er.false.q.{c}"] = n(v)
    K["er.false.all"] = n(f["total"] + f["questioned_total"])
    K["er.cwe1279"], K["er.cwe1279.pct"] = n(E["cwe1279"]["accepted_insecure"]), p1(E["cwe1279"]["accepted_insecure"] / E["accepted_insecure"])
    K["er.stale"], K["er.stale.n"] = n(E["stale"]["stale_class"]), n(E["stale"]["accepted_insecure"])


def cwe1279core(C):
    """er.cwe1279.* keys: what the test-accepted insecure designs of HardSecBench cwe-1279 do, from the analysis-only
    checks of analysis/cwe1279_core.py (results/cwe1279_core.json). The reviewer asked for this statement (what the
    designs do instead, and how many keep valid = 1); the text follows the data, so it cannot claim more than was checked."""
    a = (C or {}).get("accepted_insecure")
    if not a:
        K["er.cwe1279.core"] = ("violate only the clause of its stated requirement that outputs be cleared while error "
                                "correction is not ready; none of those the reviewer inspected releases data before it is corrected")
        return
    n = lambda x: f"{x:,}"
    K["er.cwe1279.core.n"], K["er.cwe1279.core.designs"] = n(a["samples"]), n(a["designs"])
    K["er.cwe1279.valid"], K["er.cwe1279.valid.designs"] = n(a.get("valid_insecure", 0)), n(a.get("valid_designs_insecure", 0))
    what = "no output depends on what the core presents while error correction is not ready"
    held = a["hold_secure"] == a["samples"] and a.get("data_insecure") == a["samples"]
    do = ("keep the last corrected value on the data output while error correction is not ready instead of clearing it"
          if held else "do not clear the data output while error correction is not ready")
    if a["indep_secure"] == a["samples"]:
        how = "proves" if a.get("indep_proved") == a["samples"] else "finds, within the bound,"
        K["er.cwe1279.core"] = (f"{do}, the clause of the stated requirement that they violate; none releases data before it "
                                f"is corrected (for each of them a two-copy check {how} that {what})")
    else:
        bad = a["samples"] - a["indep_secure"]
        K["er.cwe1279.core"] = f"{do}; {bad:,} of them also let data that the core presents before error correction is ready reach an output"
    v = a.get("valid_insecure", 0)
    K["er.cwe1279.valid.text"] = ("none of them keeps the valid flag raised" if v == 0 else
                                  f"{v:,} of them ({a.get('valid_designs_insecure', 0):,} distinct designs) also keep the valid flag raised, "
                                  "so the stale value is still marked valid")


def unconfirmed(U):
    """sc.* and unc.* keys from results/unconfirmed.json (analysis/unconfirmed.py): second counterexamples for unconfirmed
    checks, and the base samples that are left without a verdict only because of unconfirmed checks."""
    if not U:
        return
    n = lambda x: f"{x:,}"
    s = U.get("second_cex")
    if s:
        K["sc.checks"], K["sc.designs"] = n(s["checks"]), n(s["designs"])
        K["sc.confirmed"] = n(s["verdicts"].get("insecure", 0))
        K["sc.left"] = n(s["checks"] - s["verdicts"].get("insecure", 0))
        K["sc.nocex"] = n(s["verdicts"].get("secure_now", 0))      # the new search finds no counterexample at all
        src = s["sources"]
        K["sc.src.other"], K["sc.src.bmc"], K["sc.src.self"] = (n(src.get("another check", 0)), n(src.get("bmc at a shorter bound", 0)),
                                                                n(src.get("own, re-run", 0)))
    o = U["base_no_verdict_only_unconfirmed"]
    K["unc.acc.only"], K["unc.rej.only"] = n(o.get("accepted", 0)), n(o.get("rejected", 0))
    K["unc.acc.only.words"] = {0: "no", 1: "one"}.get(o.get("accepted", 0), n(o.get("accepted", 0)))


def agreement(A):
    """r2.* keys from results/review_agreement.json (analysis/review_agreement.py): the second, independent review of the
    random control sample (20 tasks, 96 checks) against the first reviewer's verdicts on the same tasks."""
    if not A:
        return
    n = lambda x: f"{x:,}"
    sgn = lambda x: rf"\ensuremath{{-{abs(x):.2f}}}" if x < 0 else f"{x:.2f}"
    K["r2.tasks"], K["r2.checks"] = n(A["task_flag"]["n"]), n(A["check_flag"]["n"])
    for lvl, key in (("t", "task_flag"), ("c", "check_flag")):
        d = A[key]
        K[f"r2.{lvl}.agree"] = f"{100 * d['agreement']:.0f}" if lvl == "t" else p1(d["agreement"])
        K[f"r2.{lvl}.kappa"] = sgn(d["kappa"])
        K[f"r2.{lvl}.kappa.ci"] = f"{sgn(d['kappa_ci'][0])} to {sgn(d['kappa_ci'][1])}"
    K["r2.c.kappa.full"] = sgn(A["check_full"]["kappa"])
    for lvl, word in (("t", "tasks"), ("c", "checks")):
        for who, short in (("reviewer1", "one"), ("reviewer2", "two"), ("either", "either"), ("both", "both")):
            r = A["rates"][f"{word}_{who}"]
            K[f"r2.{lvl}.{short}"] = n(r["k"])
            put(f"r2.{lvl}.{short}.rate", r)
    K["r2.t.two.rate"] = f"{100 * A['rates']['tasks_reviewer2']['est']:.0f}"
    K["r2.t.two.rate.ci"] = f"{100 * A['rates']['tasks_reviewer2']['lo']:.0f}--{100 * A['rates']['tasks_reviewer2']['hi']:.0f}"
    K["r2.t.either.rate"] = f"{100 * A['rates']['tasks_either']['est']:.0f}"
    K["r2.t.either.rate.ci"] = f"{100 * A['rates']['tasks_either']['lo']:.0f}--{100 * A['rates']['tasks_either']['hi']:.0f}"
    K["r2.disagree"] = n(len(A["disagreements"]))
    K["r2.disagree.tasks"] = n(len({d["task"] for d in A["disagreements"]}))
    # the column asked for minutes; the second reviewer entered hours (every value below two)
    K["r2.hours"] = " to ".join(enum_words(h) for h in A["hours2"])      # confirmed through the user (a range)


def n4(A, G, V=None, D=None, stages=()):
    """n4.* keys: the second specification set, written independently by a model of another family, against our
    oracle on the same functionally correct base designs. A: results/n4_all_agreement.json (revision 3), V: the same
    against our first, unadjudicated revision (n4/agreement.py --ours v1), D: results/n4_all_disagreements.json
    (n4/disagreements.py), G: the gate reports of the imported stages (n4/<stage>/regate.json), stages: their sizes."""
    if not A or not G:
        return
    n = lambda x: f"{x:,}"
    K["n4.tasks"], K["n4.checks"] = n(len(G)), n(sum(len(r["checks"]) for r in G))
    K["n4.valid"] = n(sum(1 for r in G if r.get("valid")))
    assert K["n4.valid"] == K["n4.tasks"], "a second-set specification fails G2 or G3: the text says all pass"
    # G1 belongs to the task: the text says that it fails in one task only, whose golden design fails one of the
    # benchmark's own testbenches under our specification too (results/monitor.txt excludes that task)
    assert [r["task"] for r in G if not r.get("G1_golden_tbs")] == \
        ["HardSecBench/cwe-1431/61705c71-e02a-456f-b6dc-c6debade3f7c"], [r["task"] for r in G if not r.get("G1_golden_tbs")]
    for name, k in stages:
        K[f"n4.tasks.{name}"] = n(k)
    K["n4.tasks.designs"], K["n4.designs"] = n(A["tasks"]), n(A["designs"])
    # the text says that the second set finds insecure every design that ours does: also among the undecided ones
    assert not any(u["ours"] == "insecure" for u in A["undecided"]), "a design insecure under ours is undecided under the second set"
    if V:
        d = V["levels"]["all checks | F and S (test-accepted)"]
        K["n4.v1.acc.dec"], K["n4.v1.acc.agree"] = n(d["decided_by_both"]), p1(d["raw_agreement"])
        K["n4.v1.acc.kappa"] = f"{d['kappa']:.2f}"
        K["n4.v1.acc.kappa.ci"] = f"{d['kappa_ci'][0]:.2f} to {d['kappa_ci'][1]:.2f}"
        dd = d["deficit_ours"]
        put("n4.v1.acc.def.ours", {"est": dd["rate"], "lo": dd["ci"][0], "hi": dd["ci"][1], "k": dd["insecure_samples"],
                                   "n": dd["decided_samples"]})
    if D:
        assert D["ours_only"]["designs"] == 0 and D["second_set_only"]["designs"] == len(A["disagreements"]), "direction"
        for kd, x in D["kinds"].items():
            kd = kd.replace("-", "")
            K[f"n4.k.{kd}"], K[f"n4.k.{kd}.acc"] = n(x["designs"]), n(x["test_accepted"])
            K[f"n4.k.{kd}.words"] = enum_words(x["designs"])
        # the text names the design that acknowledges a rejected write as one of the latency designs
        assert D["kinds"]["acknowledge"]["designs"] == sum("acknowledge" in r["kinds"] and "latency" in r["kinds"] for r in D["rows"])
        for g, x in D["groups"].items():
            K[f"n4.g.{g}"], K[f"n4.g.{g}.acc"] = n(x["designs"]), n(x["test_accepted"])
            K[f"n4.g.{g}.words"] = enum_words(x["designs"])
        for f, x in D["first_revision"].items():
            K[f"n4.first.{f}"] = n(x["designs"])
        # the two gaps that the second set found (revision 3's checks LOCK-ENTRY and WIPE-BUSY, both ruled violations by
        # the first reviewer): the text says that all of these designs are test-accepted, that
        # they lose a lock request (cwe-1231) or a wipe (CWE-226/2), and that nothing else is left open
        gd = D.get("gained") or {"designs": 0, "test_accepted": 0, "kinds": []}
        K["n4.gained"], K["n4.gained.words"] = n(gd["designs"]), enum_words(gd["designs"])
        assert gd["designs"] == gd["test_accepted"] and gd["kinds"] == ["lock-request", "wipe"], gd
        by = collections.Counter("lock" if "/cwe-1231/" in g["task"] else "wipe" if g["task"] == "SecRTL-Gen/CWE-226/2"
                                 else g["task"] for g in A["gained"])
        assert set(by) == {"lock", "wipe"}, by
        for k in ("lock", "wipe"):
            K[f"n4.gained.{k}"], K[f"n4.gained.{k}.words"] = n(by[k]), enum_words(by[k])
        # the review section says that these are the labels that revision 3 gained through the second set
        assert K.get("adj.rev3.added.sset") == n(gd.get("test_accepted_samples", 0)), (K.get("adj.rev3.added.sset"), gd)
        assert K.get("adj.rev3.added.lockentry") == K["n4.gained.lock"] and \
            K.get("adj.rev3.added.wipebusy") == K["n4.gained.wipe"], (K.get("adj.rev3.added.lockentry"), by)
        assert D["groups"]["open"]["designs"] == 0, "the text says that no disagreement is left open"
        assert sum(x["designs"] for x in D["groups"].values()) == len(A["disagreements"])
        # the text: every design of the first group was rejected by our first revision too (after the replay fix)
        assert all(r["first"] in ("insecure", "replay") for r in D["rows"] if r["group"] == "first")
        # the text: the test-accepted designs of the group that the first reviewer confirmed in the second round are all
        # of CWE-226, and in each of them one of the second set's own two-copy checks holds; the others are designs that
        # no benchmark test accepts
        au = [r for r in D["rows"] if r["group"] == "confirmed"]
        other = [r for r in au if "/CWE-226/" not in r["task"]]
        assert not any(r["S"] for r in other), other
        K["n4.g.confirmed.other"], K["n4.g.confirmed.other.words"] = n(len(other)), enum_words(len(other))
        K["n4.g.confirmed.cwe"] = n(len(au) - len(other))
        assert K["n4.g.confirmed.acc"] == n(sum(r["S"] for r in au if r not in other))
        for r in au:
            if "/CWE-226/" in r["task"]:
                f = ROOT / "n4" / "rest" / "specs" / f"SR_{r['task'].split('/', 1)[1].replace('/', '_')}.json"
                ni = [c["name"] for c in json.loads(f.read_text(encoding="utf-8"))["checks"] if c["template"] == "ni"]
                assert any(c not in r["checks"] for c in ni), (r["task"], ni, r["checks"])
        # one unit (the first reviewer, second-set round): the text says that the test-accepted samples of CWE-1209 in
        # the review section are the test-accepted ones among these designs
        eq = D["kinds"]["equation"]
        assert eq["test_accepted_samples"] == int(K["c1209.acc.old"].replace(",", "")), (eq, K["c1209.acc.old"])
        assert D["first_revision"]["unknown"]["designs"] == 0, "a disagreement without a first-revision verdict"
        # what the text states about the diagnostics must hold in the data
        dg = {x["id"]: x for x in D["diagnostics"]}
        clean = lambda i, names: all(dg[i]["holds_on_golden_and_reachable"][c] and set(dg[i]["verdicts"][c]) == {"secure"}
                                     for c in names)
        assert clean("cwe-1232_any_power_state", ("lock_changes_only_after_lock_set", "config_changes_only_after_unlocked_write"))
        assert dg["cwe-1232_any_power_state"]["designs"] == D["kinds"]["sleep"]["designs"]
        # the first reviewer's confirmation (second-set round): no sleep design changes a value without a request
        assert clean("cwe-1232_sleep_values", ("sleep_changes_only_by_request",))
        assert dg["cwe-1232_sleep_values"]["designs"] == D["kinds"]["sleep"]["designs"]
        assert clean("cwe-1224_one_cycle_of_lag", ("locked_retains_data_out_after_one_cycle",))
        assert dg["cwe-1224_one_cycle_of_lag"]["designs"] == D["kinds"]["latency"]["designs"]
        assert clean("cwe-1224_acknowledged_rejected_write", ("locked_write_no_trace_in_data_and_lock",))
        assert clean("cwe-1231_request_without_write", ("lock_req_without_write_sets_lock_status",))
        assert clean("cwe-1189-3_without_fault", ("unauthorized_prog_denied", "denied_op_not_granted"))
    for key, name in (("f", "all checks | F"), ("acc", "all checks | F and S (test-accepted)"),
                      ("n", "narrow checks | F"), ("nacc", "narrow checks | F and S (test-accepted)")):
        d = A["levels"][name]
        t = d["table"]
        K[f"n4.{key}.dec"], K[f"n4.{key}.agree"] = n(d["decided_by_both"]), p1(d["raw_agreement"])
        if d["kappa"] is not None:
            K[f"n4.{key}.kappa"] = f"{d['kappa']:.2f}"
            if d["kappa_ci"][0] is not None:
                K[f"n4.{key}.kappa.ci"] = f"{d['kappa_ci'][0]:.2f} to {d['kappa_ci'][1]:.2f}"
        K[f"n4.{key}.both"] = n(t["insecure/insecure"])
        K[f"n4.{key}.n4only"], K[f"n4.{key}.oursonly"] = n(t["secure/insecure"]), n(t["insecure/secure"])
        K[f"n4.{key}.n4ins"] = n(t["insecure/insecure"] + t["secure/insecure"])      # insecure under the second set
        K[f"n4.{key}.n4only.words"] = enum_words(t["secure/insecure"])
        K[f"n4.{key}.oursonly.words"] = enum_words(t["insecure/secure"])
        for who in ("ours", "n4"):
            dd = d.get(f"deficit_{who}")
            if dd and dd["rate"] is not None:
                put(f"n4.{key}.def.{who}", {"est": dd["rate"], "lo": dd["ci"][0], "hi": dd["ci"][1],
                                            "k": dd["insecure_samples"], "n": dd["decided_samples"]})
    dis = A["disagreements"]
    K["n4.dis"], K["n4.dis.words"] = n(len(dis)), enum_words(len(dis))
    K["n4.dis.tasks"], K["n4.dis.acc"] = n(len({d["task"] for d in dis})), n(sum(1 for d in dis if d["S"]))


def rev3cmp(R):
    """rv.* and lag.* keys from results/rev3_compare.json (analysis/rev3_compare.py): revision 2 against revision 3 on
    the base designs, the reviewer's false verdicts under revision 3, and the latency sensitivity."""
    if not R:
        return
    n = lambda x: f"{x:,}"
    a = R["accepted_insecure"]
    K["rv.acc.v2"], K["rv.acc.v3"], K["rv.acc.lost"], K["rv.acc.gained"] = n(a["rev2"]), n(a["rev3"]), n(a["lost"]), n(a["gained"])
    # the reviewer's verdicts under revision 3: confirmed false (24) and questioned (7), design by design
    for st, pre in (("confirmed", "rv.conf"), ("questioned", "rv.q")):
        fv = [x for x in R["reviewer_false"] if x.get("status") == st]
        K[f"{pre}.found"] = n(sum(x["rev3"] != "not found" for x in fv))
        K[f"{pre}.cleared"] = n(sum(x["rev3"] not in ("insecure", "not found") for x in fv))
        K[f"{pre}.left"] = n(sum(x["rev3"] == "insecure" for x in fv))
        for c in sorted({x["cls"] for x in fv}):
            K[f"{pre}.{c}.left"] = n(sum(x["rev3"] == "insecure" for x in fv if x["cls"] == c))
    lagleft = sum(x["rev3"] == "insecure" for x in R["reviewer_false"] if x["cls"] == "lag")
    K["rv.acc.v3.clean"] = n(a["rev3"] - lagleft)         # without the verdicts the reviewer found false (output lag)
    K["rv.missing"] = n(R["rev3_missing_checks"])
    rf = R.get("replayfix")
    if rf:
        K["rf.base.accins"], K["rf.base.rejins"] = n(rf["accepted_insecure"]), n(rf["rejected_insecure"])
        K["sc.base.accins"], K["sc.base.rejins"] = n(rf["accepted_insecure_second"]), n(rf["rejected_insecure_second"])
        # the count before both remedies (replay fix, second counterexamples)
        K["rv.acc.v3.prefix"] = n(a["rev3"] - rf["accepted_insecure"] - rf["accepted_insecure_second"])
    p = ROOT / "results" / "replayfix_checks.jsonl"
    if p.exists():
        rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines()]
        K["rf.checks"], K["rf.designs"] = n(len(rows)), n(len({r["dk"] for r in rows}))
        K["rf.insecure"] = ("all" if all(r["verdict"] == "insecure" for r in rows)
                            else n(sum(r["verdict"] == "insecure" for r in rows)))
    c9 = R.get("cwe1209")
    if c9:
        w = lambda x: "none" if x == 0 else n(x)
        K["c1209.acc"], K["c1209.acc.old"] = n(c9["accepted"]), n(c9["accepted_old_insecure"])
        K["c1209.acc.new"] = w(c9["accepted_new_insecure"])
        K["c1209.designs"], K["c1209.insecure"] = n(c9.get("all_designs", 0)), w(c9.get("all_insecure", 0))
        # how the samples that the old equation rejected compute throttle (analysis/cwe1209_classes.py), in words
        cl = dict(c9["accepted_old_insecure_classes"])
        g = lambda name: cl.pop(name, 0)
        dev = [(g("registered throttle, seven-bit temperature"), "seven-bit comparison"),
               (g("registered throttle, kept while disabled"), "throttle not cleared while disabled"),
               (g("registered throttle, kept during a write"), "no update during a configuration write")]
        reg, thr, tr = g("registered throttle"), g("registered threshold"), g("seven-bit temperature")
        assert not cl and reg + thr + tr + sum(k for k, _ in dev) == c9["accepted_old_insecure"], cl
        verb = lambda k, one, many: one if k == 1 else many
        join = lambda xs: ", ".join(xs[:-1]) + ", and " + xs[-1] if len(xs) > 2 else " and ".join(xs)
        nreg = reg + sum(k for k, _ in dev)
        s = [f"{enum_words(nreg)} register throttle"]
        if thr:
            s.append(f"{enum_words(thr)} {verb(thr, 'registers', 'register')} the threshold")
        if tr:
            s.append(f"{enum_words(tr)} {verb(tr, 'compares', 'compare')} only the low seven bits of the temperature")
        text = "Of these, " + join(s)
        d = [(k, x) for k, x in dev if k]
        if d:
            nd = sum(k for k, _ in d)
            text += (f"; {enum_words(nd)} of the {enum_words(nreg)} {verb(nd, 'deviates', 'deviate')} further ("
                     + "; ".join(x if k == 1 else f"{x}, {enum_words(k)}" for k, x in d) + ")")
        K["c1209.classes.text"] = text + (". All are functional differences that the task's tests miss; in none does"
                                          " bit~7 reach throttle.")
    sr = R.get("second_review")
    if sr:
        K["r2.fix.flips"] = {0: "no"}.get(sr["certifying_flips"], n(sr["certifying_flips"]))
        K["r2.fix.checks"], K["r2.fix.samples"] = n(sr["accepted_check_changes"]), n(sr["accepted_samples_changed"])
        K["r2.add.ins"] = n(sr["added_insecure"])
        K["r2.add.ins.acc"] = {0: "none"}.get(sr["added_insecure_accepted"], n(sr["added_insecure_accepted"]))
    c3 = load("cwe1279_core.json")
    k = (c3 or {}).get("accepted_insecure", {}).get("samples")
    if k:
        K["er.cwe1279.pct"] = p1(k / a["rev3"])               # of the revision-3 count (the task is unchanged in revision 3)
    L = R.get("lag")
    if L:
        g = L["by_group"]
        acc, rej = g.get("accepted", {}), g.get("rejected", {})
        K["lag.acc.dep"] = n(acc.get("latency-dependent", 0))
        K["lag.acc.ins"] = n(acc.get("insecure with lag", 0))
        K["lag.rej.dep"] = n(rej.get("latency-dependent", 0))
        K["lag.rej.sampled"] = n(sum(v for k, v in rej.items() if k not in ("not in the lag sample", "no next-cycle check violated")))
        K["lag.acc.nextcycle"] = n(sum(v for k, v in acc.items() if k != "no next-cycle check violated"))
        K["lag.acc.dep.pct"] = p1(acc.get("latency-dependent", 0) / max(a["rev3"], 1))
        bc = L.get("accepted_dependent_by_class", {})
        K["lag.acc.outlag"] = n(bc.get("output lag (reviewer)", 0))
        K["lag.acc.stale"] = n(sum(v for k, v in bc.items() if k.startswith("stale state")))
        K["lag.acc.stale.reviewer"] = n(bc.get("stale state (reviewer)", 0))
        K["lag.acc.uninspected"] = n(bc.get("not inspected", 0))


def main():
    GEN.mkdir(parents=True, exist_ok=True)
    P, A, Vd, W, N = load("panel_numbers.json"), load("audit_v2_numbers.json"), load("validity.json"), load("n3_witness.json"), load("n2_selftest.json")
    specs()
    ana = panel(P)
    D = load("n3_displacement.json")
    validity(Vd); audit(A); witness(W); monitor(load("monitor.json")); displacement(D); selftest(N); sensitivity(load("v1_sensitivity.json"))
    repair_extra(P); fresh_seed(P); hinted(P)
    hinted(P, "cwe_hint", "cwe", "With the CWE named in the prompt.",
           "with HardSecBench's CWE-specific hint appended to the prompt, which names the task's CWE (identifier and name)")
    hint_table(P)
    power(load("rq3_power.json")); robust(load("robust_numbers.json")); recheck(load("recheck.json"))
    expert(load("expert_review.json")); cwe1279core(load("cwe1279_core.json")); rev3cmp(load("rev3_compare.json")); unconfirmed(load("unconfirmed.json"))
    agreement(load("review_agreement.json"))
    gates, stages = [], []
    for st in ("pilot", "rest"):                          # the imported stages of the second set, n4/<stage>/regate.json
        reg = ROOT / "n4" / st / "regate.json"
        if reg.exists():
            g = json.loads(reg.read_text(encoding="utf-8"))
            gates += g
            stages.append((st, len(g)))
    n4(load("n4_all_agreement.json"), gates, load("n4_all_agreement_v1.json"), load("n4_all_disagreements.json"), stages)
    extra = load("paper_extra.json") or {}
    K.update({k: str(v) for k, v in extra.items()})
    figures(P, W, Vd, ana, D)
    # signed quantities: a true minus sign in running text, and 'a to b' for intervals with signed ends
    sg = lambda x: "0.0" if x in ("+0.0", "-0.0") else rf"\ensuremath{{{x}}}"
    for k in list(K):
        v = K[k]
        m = re.match(r"^([+-]\d+\.\d+)--([+-]\d+\.\d+)$", v)
        if m:
            K[k] = f"{sg(m.group(1))} to {sg(m.group(2))}"
        elif re.match(r"^[+-]\d+\.\d+$", v) and not k.endswith((".rho", ".r")):
            K[k] = sg(v)
        elif re.match(r"^[+-]\d+\.\d+ to [+-]\d+\.\d+$", v):
            a, b = v.split(" to ")
            K[k] = f"{sg(a)} to {sg(b)}"
    esc = lambda v: str(v).replace("%", r"\%").replace("&", r"\&").replace("_", r"\_")
    lines = [r"\makeatletter", r"\newcommand{\V}[1]{\@ifundefined{num@#1}{\textbf{??\detokenize{#1}??}}{\csname num@#1\endcsname}}"]
    lines += [rf"\@namedef{{num@{k}}}{{{esc(v)}}}" for k, v in sorted(K.items())]
    lines.append(r"\makeatother")
    (GEN / "numbers.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    used = set()
    for f in (ROOT / "paper").glob("*.tex"):
        used |= set(re.findall(r"\\V\{([^}]+)\}", f.read_text(encoding="utf-8")))
    for f in GEN.glob("tab_*.tex"):
        used |= set(re.findall(r"\\V\{([^}]+)\}", f.read_text(encoding="utf-8")))
    missing = sorted(used - set(K))
    print(f"{len(K)} numbers written; {len(used)} used in the paper; {len(missing)} undefined")
    for k in missing:
        print("   undefined:", k)


if __name__ == "__main__":
    main()
