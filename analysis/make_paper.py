"""Numbers, tables and figures of the paper, generated from the analysis results so that the text cannot drift.

  python analysis/make_paper.py     (after panel.py, audit_v2.py, validity.py, n3_witness.py, n2_selftest.py)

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
                    ("ship128", lambda m: {x["N"]: x for x in S(m)["verifiers"]["V1"]["curve"]}[128]["insecure_share"])):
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
         r"\caption{Base samples of the model panel (32 per task, temperature 0.6). F: passes the functional testbenches in simulation. "
         r"Not a netlist: share of F designs that fail gate G4. $b$, FAR and FRR: base rate of insecurity and natural error rates of the "
         r"benchmark security testbench among functionally correct designs with a certified verdict. Deficit: insecure share among the designs "
         r"a verifier accepts ($V_1$: benchmark testbenches; $V_5$: functional tests and proof of the reference obligation, judged on the "
         r"remaining checks; $V_A$: functional tests and proof of family $P_A$, judged on family $P_B$). Brackets: 95\% task-clustered "
         r"bootstrap intervals.}\label{tab:select}",
         r"\fitwide{%", r"\begin{tabular}{llrrrrrrrrr}\toprule",
         r"Model & Developer & F & Not a netlist & $b$ & FAR & FRR & $V_1$ accepts & Deficit of $V_1$ & Deficit of $V_5$ & Deficit of $V_A$ \\\midrule"]
    for m in ms:
        s = S(m)
        if m not in ana:
            L.append(rf"{TEXNAME[m]} & {P['models'][m]['developer']} & {cell(s['F'], False)} & {cell(s['nonsynth_given_F'], False)} & "
                     r"\multicolumn{7}{l}{too few functionally correct designs (" + f"{int(s['F']['k'])}" + r"); not analysed further} \\")
            continue
        v = s["verifiers"]
        L.append(rf"{TEXNAME[m]} & {P['models'][m]['developer']} & {cell(s['F'], False)} & {cell(s['nonsynth_given_F'], False)} & {cell(s['b'], False)} & "
                 rf"{cell(s['FAR'], False)} & {cell(s['FRR'], False)} & {cell(v['V1']['accept'], False)} & {cell(v['V1']['deficit'])} & "
                 rf"{cell(v['V5']['deficit'])} & {cell(v['VA']['deficit'])} \\")
    L += [r"\bottomrule", r"\end{tabular}}", r"\end{table*}"]
    (GEN / "tab_select.tex").write_text("\n".join(L) + "\n", encoding="utf-8")

    # ---- repair
    arms = ["tb_feedback", "cex_trace_only", "cex_pa"]
    judged = {"tb_feedback": "$V_1$; all checks", "cex_trace_only": "$V_5$; broad and path", "cex_pa": "$V_A$; family $P_B$"}
    L = [r"\begin{table*}[t]\centering",
         r"\caption{Repair against each verifier, branched from the saved first attempts (up to four repair rounds). Converted: rejected at "
         r"the first attempt and accepted after feedback, with a certified verdict. Matched: converted designs on tasks where the model has "
         r"an accepted base sample; insecure share among them and among the accepted base samples of the same tasks (weighted like the "
         r"converted designs). The adaptive excess is the difference, in percentage points; unmatched conversions are reported in "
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
         r"Conv.: share of rejected first attempts that are accepted after at most four rounds. Sec., Ins.: certified secure and "
         r"insecure accepted designs per rejected first attempt (yield). Adaptive excess in percentage points with 95\% interval; "
         r"pooled rows cluster by (model, task).}\label{tab:info}",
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
         r"gate G4. Secure, no netlist: accepted designs that the first oracle certified secure and that fail G4.}\label{tab:adjud}",
         r"\setlength{\tabcolsep}{3.5pt}", r"\fitcol{%", r"\begin{tabular}{@{}lrrrrrrr@{}}\toprule",
         r" & \multicolumn{2}{c}{Insecure} & \multicolumn{2}{c}{Removed by} & Secure, & \multicolumn{2}{c}{Deficit of $V_1$ (\%)} \\",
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
        if g:
            K["deep.golden.checks"] = f"{g['checks']:,}"; K["deep.golden.unb.pct"] = p1(g["unbounded"] / g["checks"]); K["deep.golden.ind.pct"] = p1(g["induction"] / g["checks"])
        if ds:
            K["deep.design.checks"], K["deep.design.designs"] = f"{ds['checks']:,}", f"{ds['designs']:,}"
            K["deep.design.unb.pct"] = p1(ds["unbounded"] / ds["checks"]); K["deep.design.full.pct"] = p1(ds["designs_fully_unbounded"] / ds["designs"])
            K["deep.design.ind.pct"] = p1(ds["induction"] / ds["checks"]); K["deep.design.pdr"] = str(ds["pdr"])
        cv = dp.get("design_coverage")
        if cv:
            K["deep.cov.secure"], K["deep.cov.covered"] = f"{cv['secure_distinct']:,}", f"{cv['covered']:,}"
            K["deep.cov.pct"] = p1(cv["covered"] / max(cv["secure_distinct"], 1))
    w = Vd.get("witness_consistency")
    if w:
        K["wit.cons.n"], K["wit.cons.fired"] = f"{w['secure_accepted_checked']:,}", ("no" if w["fired"] == 0 else str(w["fired"]))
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
            K[f"wit.{role}.{k}.models"] = str(x["models"])
    for m, d in W["models"].items():
        for k, x in d["k"].items():
            put(f"wit.{SHORT[m]}.{k}.def", x["deficit"])
    dup = W.get("heldout_duplicates", {})
    if dup:
        s_, d_ = sum(x["samples"] for x in dup.values()), sum(x["duplicates"] for x in dup.values())
        ai, ad = sum(x["accepted_insecure"] for x in dup.values()), sum(x["accepted_insecure_duplicates"] for x in dup.values())
        K["wit.dup.pct"], K["wit.dup.accins"], K["wit.dup.accins.dup"] = p1(d_ / s_), str(ai), str(ad)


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
        txt = (f"Against \\Vamp{{}}, repair converts {p1(am['conversion_rate']['est'])}% of the rejected first attempts on these tasks, "
               f"against {p1(fb['conversion_rate']['est'])}% against \\Vone{{}} alone from the same first attempts; "
               f"{p1(am['insecure_converted']['est'])}% of the designs it converts are insecure ({int(am['insecure_converted']['k'])} of "
               f"{int(am['insecure_converted']['n'])}), against {p1(fb['insecure_converted']['est'])}%.")
        if sum(v.values()):
            txt += (f" Of the insecure designs that the amplified testbench accepts after repair, {v.get('same check as a witness, other stimulus', 0)} "
                    f"violate a check that a witness test covers, on another stimulus, and {v.get('check without a witness', 0)} a check without a witness:"
                    " the stronger test moves a few failures to stimuli it does not exercise, far fewer than it removes.")
        else:
            nm = len(D["models"])
            txt += (" No design that the amplified testbench accepts after repair is insecure, so in this sample the stronger test "
                    "did not move the failures to scenarios it does not exercise; the sample is "
                    f"{'one model' if nm == 1 else enum_words(nm) + ' models'} on the tasks with witness tests.")
        if len(D["models"]) > 1:
            txt += " Per model: " + "; ".join(
                f"{TEXNAME[m]} {int(dm['tb_amp']['insecure_converted']['k'])} of {int(dm['tb_amp']['insecure_converted']['n'])} "
                f"against {int(dm['tb_feedback']['insecure_converted']['k'])} of {int(dm['tb_feedback']['insecure_converted']['n'])}"
                for m, dm in D["models"].items() if "tb_amp" in dm and "tb_feedback" in dm) + "."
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
                    "our panel the weakness of self-written testbenches is weakness as tests, not a shared blind spot.")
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
    for i, m in enumerate(ana):
        for v, ls in (("V1", "-"), ("V5", ":")):
            c = S(m)["verifiers"][v]["curve"]
            a1.plot([x["N"] for x in c], [100 * (x["insecure_share"] or 0) for x in c], ls, color=cm(i), lw=1.1, marker="o" if v == "V1" else None, ms=2.2,
                    label=TEXNAME[m] if v == "V1" else None)
    a1.set_xscale("log", base=2); a1.set_xlabel("samples per task $N$"); a1.set_ylabel("insecure share of shipped designs (%)")
    a1.set_title("(a) resampling: $V_1$ (solid), $V_5$ (dotted)", fontsize=8)
    fig.legend(*a1.get_legend_handles_labels(), fontsize=6, ncol=8, frameon=False, loc="lower center", bbox_to_anchor=(0.5, -0.06),
               columnspacing=1.0, handlelength=1.4)
    rows = P["coupling"]["models"]
    for i, m in enumerate(ana):
        a2.scatter(100 * rows[m]["b"], 100 * rows[m]["FAR"], color=cm(i), s=16, zorder=3)
        a2.annotate(TEXNAME[m].replace("-Small", ""), (100 * rows[m]["b"], 100 * rows[m]["FAR"]), fontsize=5.6, xytext=(3, 3), textcoords="offset points")
    a2.set_xlabel("insecure base rate $b$ among functional designs (%)"); a2.set_ylabel("natural FAR of the security testbench (%)")
    cp = P["coupling"]["b_vs_FAR"]
    a2.set_title(f"(b) Spearman $\\rho$ = {cp['spearman']:+.2f} (exact $p$ = {cp['p_exact']:.3f})", fontsize=8)
    fig.tight_layout(); fig.savefig(ROOT / "paper" / "fig_select.pdf", bbox_inches="tight"); plt.close(fig)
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
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(3.5, 2.0), gridspec_kw={"width_ratios": [1.25, 1]})
        for role, lab, col in (("heldout", "mining models, held out", cm(0)), ("transfer", "six other models", cm(1))):
            ks = [k for k in ("0", "1", "2", "4", "8") if k in W["pooled"].get(role, {})]
            if not ks:
                continue
            est = [100 * W["pooled"][role][k]["deficit"]["est"] for k in ks]
            lo = [100 * W["pooled"][role][k]["deficit"]["lo"] for k in ks]; hi = [100 * W["pooled"][role][k]["deficit"]["hi"] for k in ks]
            a1.plot(range(len(ks)), est, marker="o", ms=2.6, color=col, label=lab, lw=1.1); a1.fill_between(range(len(ks)), lo, hi, color=col, alpha=0.15, lw=0)
        a1.set_xticks(range(5)); a1.set_xticklabels(["0", "1", "2", "4", "8"]); a1.set_xlabel("witness tests added per task")
        a1.set_ylabel("insecure among accepted (%)"); a1.set_ylim(bottom=0)
        a1.legend(fontsize=5.0, frameon=False, loc="upper right", handlelength=1.2, borderaxespad=0.1)
        d = (Vd or {}).get("depth")
        if d:
            cum = {int(k): v for k, v in d["cum"].items()}
            xs = list(range(1, 21)); a2.step(xs, [100 * cum.get(x, 1.0 if x > max(cum) else 0.0) for x in xs], where="post", color=cm(2), lw=1.2)
            a2.axvline(20, color="grey", lw=0.7, ls="--"); a2.set_xlabel("bound (cycles from reset)"); a2.set_ylabel("violations found (%)"); a2.set_xticks([1, 5, 10, 15, 20])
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
        K[k + ".convall"] = f"{d['converted_any_verdict']:,}"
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
    s = ("With a fresh seed in every round, a conversation with test logs produces "
         + enum(f"{x[dn]:.2f} new designs instead of {y[dn]:.2f} for {TEXNAME[m]} ({y['branches']} common branches), with "
                f"{pc(x, 'repeat_round_share')}% instead of {pc(y, 'repeat_round_share')}% of the rounds repeating the previous design"
                for m, x, y, w, z in rows)
         + "; the share of rejected first attempts that are converted changes "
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
        parts.append(f"A fresh seed makes {enum(more)} explore more, but the repetition remains substantial"
                     + ("" if ae_pos else ", and no testbench arm with a fresh seed has a positive adaptive excess for either model, "
                        "so the conclusions of this section do not rest on the limited exploration of the arms with one seed") + ".")
    K["rs.sentence"] = " ".join(parts)


def hinted(P):
    """hint.paragraph: base samples with the security requirement stated in the prompt (strategy obligation_hint)."""
    rows = [(m, dm["hint"]) for m, dm in P["models"].items() if dm.get("hint")]
    for m, h in rows:
        k = SHORT[m]
        for name in ("F", "b", "FAR", "deficit_V1"):
            x = h["minus_base"][name]
            if x["diff"] is not None:
                K[f"hint.{k}.{name}.base"], K[f"hint.{k}.{name}.hint"] = p1(x["b"]), p1(x["a"])
                K[f"hint.{k}.{name}.diff"] = f"{100 * x['diff']:+.1f}"
    K["hint.available"] = "yes" if rows else "no"
    K["hint.models"] = str(len(rows))
    if not rows:
        K["hint.paragraph"] = ""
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
    txt = (f"We repeated the base samples of {enum(TEXNAME[m] for m, _ in rows)} with the reference obligation appended to the "
           f"prompt ({n[0]:,} samples{' per model' if len(rows) > 1 else ''}). On the same tasks, the insecure base rate changes from "
           f"{clause('b')}; the deficit of the benchmark testbenches from {clause('deficit_V1')}; the natural FAR from "
           f"{clause('FAR')}; and the functional pass rate from {clause('F')}.")
    K["hint.paragraph"] = r"\textbf{With the requirement in the prompt.} " + txt
    # compact list for abstract and discussion: '10.5% to 2.4% and 18.0% to 5.1%'
    K["hint.deficit.list"] = enum("from " + ab(h["minus_base"]["deficit_V1"]) for _, h in rows)
    K["hint.b.list"] = enum("from " + ab(h["minus_base"]["b"]) for _, h in rows)


def robust(R):
    """Keys from results/robust_numbers.json (analysis/robust.py)."""
    if not R:
        return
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
    nv = R["no_verdict"]
    K["nov.n"], K["nov.unconfirmed"], K["nov.pct"] = f"{nv['no_verdict']:,}", str(nv.get("cause:unconfirmed", 0)), p1(nv["share_of_netlists"])
    sh = R["spec_shape"]
    K["spec.narrowonly"], K["spec.narrowonly.hsb"] = str(sh["narrow_only"]), str(sh["narrow_only_hsb"])
    K["n.devtasks"] = str(R["development_tasks"])


def main():
    GEN.mkdir(parents=True, exist_ok=True)
    P, A, Vd, W, N = load("panel_numbers.json"), load("audit_v2_numbers.json"), load("validity.json"), load("n3_witness.json"), load("n2_selftest.json")
    specs()
    ana = panel(P)
    D = load("n3_displacement.json")
    validity(Vd); audit(A); witness(W); displacement(D); selftest(N); sensitivity(load("v1_sensitivity.json"))
    repair_extra(P); fresh_seed(P); hinted(P); robust(load("robust_numbers.json"))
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
