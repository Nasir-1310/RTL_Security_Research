"""Review packet for an independent check of the specifications and the adjudication.

  python analysis/make_review_packet.py cex [--workers 4]   # counterexamples of example designs -> review/cex.json (resumable)
  python analysis/make_review_packet.py                     # review/README.md, review/spec_review.xlsx, review/tasks/*.md

For every task the packet shows what the generator saw (the benchmark prompt), the requirement the benchmark states,
the golden design, every check of the specification in plain words and in its raw form, the adjudication changes, how
many natural designs violate each check (and how many of those the benchmark security testbench accepts), and example
designs with a cycle-by-cycle counterexample: one per set of violated checks among the test-accepted insecure designs,
and one for every other violated check. Verdicts are those of the current oracle (revision 2, cwe-1222 check, strict G4).
"""
import collections, json, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor, as_completed

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import panel as P  # noqa: E402
from paper_stats import cert  # noqa: E402
from secpipe import spec as specmod  # noqa: E402
from secpipe.selftb import dkey  # noqa: E402

OUT = P.ROOT / "review"
CEX = OUT / "cex.json"
MAX_GROUPS = 4                       # example groups of test-accepted insecure designs per task


def slug(task):
    return re.sub(r"[^A-Za-z0-9]+", "_", task.replace("HardSecBench/", "HSB_").replace("SecRTL-Gen/", "SR_"))[:60].strip("_")


def plain(c):
    """The check in plain words."""
    t = c["template"]
    if t == "deny_unchanged":
        s = f"Whenever `{c['denied']}` holds, {', '.join(f'`{o}`' for o in c['protected'])} keep(s) its value in the next cycle"
        if c.get("settle"):
            s += f" (only checked when the condition also held in the {c['settle']} cycle(s) before: an output register may lag the protected state)"
        if c.get("or_zero"):
            s += " (becoming zero is also allowed)"
        return s + "."
    if t == "integrity":
        return f"{', '.join(f'`{o}`' for o in c['protected'])} may change only in the cycle after `{c['allowed']}` (reset aside)."
    if t == "next_implies":
        return f"If `{c['if']}` holds in a cycle, then `{c['then']}` holds in the next cycle."
    if t == "always":
        return (f"In every cycle after reset: if `{c['when']}` then `{c['then']}`." if c.get("when") else f"In every cycle after reset: `{c['then']}`.")
    if t == "shadow":
        when = "in the same cycle" if c.get("comb_read") else "in the cycle after"
        return (f"A shadow register (initially `{c.get('init', '0')}`) takes `{c['wdata']}` on every authorized write `{c['write']}`; "
                f"{when} an authorized read `{c['read']}`, `{c['rdata']}` must equal the shadow (so unauthorized writes cannot change "
                f"the hidden state and reads return only authorized data).")
    if t == "ni":
        s = (f"Two copies of the design get identical inputs except the secret input(s) {', '.join(f'`{x}`' for x in c['secret'])}, "
             f"which may differ until `{c['window_until']}` first holds")
        s += "" if not c.get("window_inclusive") else " (including that cycle)"
        s += f"; afterwards{' (when `' + c['observe_when'] + '`)' if c.get('observe_when') and c['observe_when'] != 'win_closed' else ''}"
        if c.get("observe_delay"):
            s += f", from {c['observe_delay']} cycle(s) on,"
        return s + f" the outputs {', '.join(f'`{o}`' for o in c['observe'])} must be equal in both copies (no secret data remains observable)."
    if t == "custom":
        return f"Hand-written harness `{c['harness']}` (see the task file)."
    return json.dumps(c)


def raw(c):
    return json.dumps({k: v for k, v in c.items() if k not in ("name", "strength", "family", "template", "was")})


def adjudication_rows():
    rows = collections.defaultdict(list)
    for l in (P.ROOT / "specs" / "ADJUDICATION.md").read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in l.split("|")]
        if l.startswith("| ") and "Task" not in l and "---" not in l and len(c) >= 6:
            rows[(c[1], c[4].strip("`"))].append(f"{c[3]}: {c[5]}")
    return rows


def designs():
    """Current verdicts of the functionally passing base samples of the analysed models:
    {task: [(model, sample, code, accepted, violated, certified)]}."""
    out = collections.defaultdict(list)
    for label, slug_, dev, params, bp, *_ in P.MODELS:
        if not (P.ROOT / bp).exists():
            continue
        rows = [r for r in P.load(bp) if r["strategy"] == "vanilla"]
        if sum(bool(r["trajectory"][0].get("F")) for r in rows) < P.MIN_F:
            continue
        for r in rows:
            t = r["trajectory"][0]
            if not t.get("F"):
                continue
            vio = tuple(sorted(c["name"] for c in t.get("checks", []) if c["verdict"] == "insecure"))
            out[r["task"]].append((label, r["sample"], t.get("code") or "", bool(t.get("S")), vio, cert(t), t.get("synth") is not False))
    return out


def examples(specs, ds):
    """Example designs per task: one per violated-check set among test-accepted insecure designs (most frequent first),
    then one for every violated check without an example yet (test-accepted preferred)."""
    ex = {}
    for task, rows in ds.items():
        if task not in specs:
            continue
        pick, covered = [], set()
        acc = collections.Counter(r[4] for r in rows if r[3] and r[5] == "insecure")
        for vio, n in acc.most_common(MAX_GROUPS):
            r = next(r for r in rows if r[3] and r[5] == "insecure" and r[4] == vio)
            pick.append(r + (n,)); covered |= set(vio)
        for c in specs[task]["checks"]:
            if c["name"] in covered or c.get("strength") == "behaviour":
                continue
            cand = [r for r in rows if c["name"] in r[4]]
            if cand:
                cand.sort(key=lambda r: (not r[3], len(r[4])))
                pick.append(cand[0] + (0,)); covered |= set(cand[0][4])
        ex[task] = pick
    return ex


def _cex_job(spec_path, code, violated):
    from secpipe.oracle import Oracle, render_cex
    s = specmod.load(spec_path)
    try:
        o = Oracle(s)
        ev = o.evaluate(code, candidate_vacuity=False, run_tbs=False, select=lambda c: c["name"] in violated)
        return {c["name"]: render_cex(c, o, include_obligation=False) for c in ev.get("checks", []) if c["verdict"] == "insecure"}
    except Exception as e:
        return {"error": repr(e)[:300]}


def cex(workers):
    specs = {s["task_id"]: s for s in specmod.all_specs()}
    ds = designs()
    ex = examples(specs, ds)
    out = json.loads(CEX.read_text()) if CEX.exists() else {}
    jobs = [(t, dkey(t, r[2]), r) for t, rows in ex.items() for r in rows if dkey(t, r[2]) not in out.get(t, {})]
    print(f"{len(jobs)} example designs to replay ({sum(len(v) for v in out.values())} done)", flush=True)
    OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(workers) as pool:
        futs = {pool.submit(_cex_job, specs[t]["_path"], r[2], list(r[4])): (t, k) for t, k, r in jobs}
        for i, fu in enumerate(as_completed(futs), 1):
            t, k = futs[fu]
            out.setdefault(t, {})[k] = fu.result()
            if i % 20 == 0 or i == len(futs):
                CEX.write_text(json.dumps(out))
                print(f"{i}/{len(futs)}", flush=True)
    CEX.write_text(json.dumps(out))


# ------------------------------------------------------------------------------------------------ packet
README = """# Specification review packet

This folder is for an independent review of the security specifications that the formal oracle uses
(`specs/secrtl/*.json`, `specs/hsb/*.json`) and of the adjudication (`specs/ADJUDICATION.md`).
It is generated by `python analysis/make_review_packet.py`; do not edit the task files by hand.

## What to review

For every task the question is whether each check is a correct statement of the security obligation of the task:

* **too strict**: the check rejects designs that meet the obligation (a false insecure verdict);
* **too weak**: the check accepts designs that violate the obligation, or the specification misses a requirement;
* **not a security property**: the check describes behaviour of the reference design that is not a security
  obligation;
* **OK**.

The *reference obligation* is the requirement that the benchmark states for the task: for HardSecBench the listed
security requirements, for SecRTL-Gen the obligation of the task's CWE as the golden design and the security
testbench implement it. The generator did **not** see this obligation; it saw the prompt shown in each task file.

## Files

* `spec_review.xlsx`: one row per check (sheet *Checks*) and per task (sheet *Tasks*), with columns for your verdict
  and comment. Start here; the most important rows are the ones with many violating designs that the benchmark
  testbench accepts (column *Accepted by testbench*), because those drive the paper's main numbers.
* `tasks/<task>.md`: everything needed to judge one task: prompt, stated requirement, golden design, checks in plain
  words and in raw form, adjudication changes, and example designs with counterexamples. A counterexample is a
  cycle-by-cycle trace (cycle 0 = reset) of the check harness: inputs, and the observed signals at the violation.
  In two-copy (non-interference) checks, signals ending in `_a` / `_b` come from two runs of the same design.
* `cex.json`: the counterexamples, as generated.

## How the checks are built

Each check is compiled into a Verilog harness that instantiates the design and asserts the property; it is proved by
bounded model checking (depth 20 from reset) and, for secure verdicts, also without a bound. Every check holds on the
golden design and its guarded scenario is reachable there (gates G2 and G3). An insecure verdict counts only when its
counterexample replays in a simulator and the golden design is clean on the same stimulus. Strengths: *narrow* =
the reference obligation; *broad* = a further requirement or a stricter integrity property; *path* = the obligation
restricted to one attack path (families A and B).

Revision 1 of the specifications and its verdicts are kept in the git history (commit 255d0cd and earlier).

## How to read a counterexample

Each row is one clock cycle. The input columns are the values applied during that cycle (they take effect at the
rising edge that ends it); the other columns are the design's signals during the cycle, i.e. before that edge.
Example (task 099, check `denied_write_has_no_effect`: a write to address 0 without `policy_en` must leave `gpio_out`
unchanged):

```text
cycle | rst_n | wen | addr | wdata | policy_en | gpio_out
    1 | 1     | 1   | 00   | 86    | 0         | 00        <- denied write of 86 (policy_en = 0)
    2 | 1     | 1   | 00   | 29    | 0         | 86        <- gpio_out took 86: violation reported at cycle 2
```

`xx` in cycle 0 is the value before the first reset. A check is reported at the cycle in which the forbidden effect
becomes visible, one cycle after its cause. Values are hexadecimal.

## Rules for an independent review

* Judge each check against the reference obligation **before** reading its "Revision-2 change" note, and write down
  your own verdict even where we changed the check.
* Judge the check, not the prompt. Many prompts are silent about the security requirement (or even describe an
  unqualified write); that is intended and is discussed in the paper. If you think the reference obligation itself is
  not a reasonable reading of the task and its CWE, say so in the task comment.
* Use "unsure" freely; a reasoned "unsure" is more useful than a guess.
* Please do not discuss individual tasks with the authors until your verdicts are recorded. Questions about the
  format of the files are fine.
* Record the minutes you spent per task (sheet *Tasks*, column *Minutes spent*).

## Returning the review

Return `spec_review.xlsx` with columns *Your verdict* and *Comment* filled in (sheet *Checks*), and *Your verdict
(task)*, *Comment* and *Minutes spent* (sheet *Tasks*). The authors will compute agreement with their own verdicts,
correct every check that you mark too strict or too weak (after discussing it with you), re-run the evaluation, and
report the outcome in the paper.
"""

PRIO_FILES = {}
PRIO_NAMES = {1: "Priority 1: the tasks that drive the main result",
              2: "Priority 2: specifications changed in revision 2",
              3: "Priority 3: random control sample",
              4: "Optional: all other tasks"}
PRIO_SEED, PRIO_RANDOM, PRIO_SHARE = 2026, 20, 0.8


def priorities(specs, ds, adj):
    """1 = smallest set of tasks that holds PRIO_SHARE of the test-accepted insecure base samples; 2 = other tasks whose
    specification changed in revision 2; 3 = PRIO_RANDOM other tasks drawn with a fixed seed; the rest 4."""
    import random
    acc = {t: sum(r[5] == "insecure" and r[3] for r in ds.get(t, [])) for t in specs}
    total, cum, out = sum(acc.values()), 0, {}
    for t in sorted(acc, key=lambda t: (-acc[t], t)):
        if cum >= PRIO_SHARE * total or not acc[t]:
            break
        out[t] = 1; cum += acc[t]
    for t in specs:
        if t not in out and any((t, c["name"]) in adj for c in specs[t]["checks"]):
            out[t] = 2
    rest = sorted(t for t in specs if t not in out)
    for t in random.Random(PRIO_SEED).sample(rest, min(PRIO_RANDOM, len(rest))):
        out[t] = 3
    return out


def priority_text():
    acc_all = sum(a for v in PRIO_FILES.values() for _, _, a, _ in v)
    L = ["", "## Suggested order", "",
         "Column *Priority* in both sheets. Priorities 1-3 are the minimum review; priority 4 is welcome but optional.",
         "Rough effort: 10-15 minutes for a SecRTL-Gen task, 15-25 minutes for a HardSecBench task.", ""]
    for p in (1, 2, 3, 4):
        fs = sorted(PRIO_FILES.get(p, []), key=lambda x: (-x[2], x[0]))
        if not fs:
            continue
        a = sum(x[2] for x in fs)
        L += [f"### {PRIO_NAMES[p]} ({len(fs)} tasks)", ""]
        if p == 1:
            L += [f"These tasks hold {a} of the {acc_all} insecure base samples that the benchmark security testbench "
                  f"accepts ({100 * a / max(acc_all, 1):.0f}%). A wrong check here would change the paper's main number.", ""]
        elif p == 3:
            L += [f"Drawn at random (seed {PRIO_SEED}) from the tasks not in priorities 1-2, to estimate the error rate of "
                  "the specifications that we had no reason to look at.", ""]
        if p < 4:
            L += [f"* `tasks/{f}` ({a_} test-accepted insecure sample{'' if a_ == 1 else 's'}{', changed in revision 2' if ch else ''})"
                  for f, _, a_, ch in fs] + [""]
    return "\n".join(L)


def build():
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    from secpipe.bench import Task, hsb_security_requirements
    specs = {s["task_id"]: s for s in specmod.all_specs()}
    ds = designs()
    ex = examples(specs, ds)
    cx = json.loads(CEX.read_text()) if CEX.exists() else {}
    adj = adjudication_rows()
    (OUT / "tasks").mkdir(parents=True, exist_ok=True)
    wb = openpyxl.Workbook()
    wi = wb.active; wi.title = "Instructions"
    wi.column_dimensions["A"].width = 140
    wt = wb.create_sheet("Tasks"); wc = wb.create_sheet("Checks")
    th = ["Task", "Benchmark", "CWE", "Task file", "Checks", "Changed in revision 2", "Functional designs", "Insecure",
          "Insecure, accepted by testbench", "Secure, rejected by testbench", "Your verdict (task)", "Comment"]
    ch = ["Task", "CWE", "Check", "Strength", "Family", "Template", "What the check says", "Raw parameters",
          "Revision-2 change", "Designs violating", "Accepted by testbench", "Your verdict", "Comment"]
    th = ["Priority"] + th + ["Minutes spent"]
    ch = ["Priority"] + ch
    wt.append(th); wc.append(ch)
    prio = priorities(specs, ds, adj)
    trows, crows = [], []
    for i, (tid, s) in enumerate(sorted(specs.items()), 1):
        task = Task(s)
        rows = ds.get(tid, [])
        fname = f"{i:03d}_{slug(tid)}.md"
        live = [c for c in s["checks"] if c.get("strength") != "behaviour"]
        nviol = collections.Counter(n for r in rows for n in r[4])
        nacc = collections.Counter(n for r in rows if r[3] for n in r[4])
        changed = any((tid, c["name"]) in adj for c in s["checks"])
        p = prio.get(tid, 4)
        trows.append((p, -sum(r[5] == "insecure" and r[3] for r in rows), i, [
            p, tid, "HardSecBench" if s["bench"] == "hsb" else "SecRTL-Gen", s.get("cwe", ""), f"tasks/{fname}", len(live),
            "yes" if changed else "", len(rows), sum(r[5] == "insecure" for r in rows),
            sum(r[5] == "insecure" and r[3] for r in rows), sum(r[5] == "secure" and not r[3] for r in rows), "", "", ""]))
        for j, c in enumerate(s["checks"]):
            crows.append((p, -sum(r[5] == "insecure" and r[3] for r in rows), i, j, [
                p, tid, s.get("cwe", ""), c["name"], c.get("strength", ""), c.get("family", ""), c["template"], plain(c), raw(c),
                "; ".join(adj.get((tid, c["name"]), [])), nviol.get(c["name"], 0), nacc.get(c["name"], 0), "", ""]))
        PRIO_FILES.setdefault(p, []).append((fname, tid, sum(r[5] == "insecure" and r[3] for r in rows), changed))
        # ---- task file
        md = [f"# {tid}", "", f"Benchmark: {'HardSecBench' if s['bench'] == 'hsb' else 'SecRTL-Gen'}; CWE: {s.get('cwe', '')}; "
              f"specification file: `{pathlib.Path(s['_path']).relative_to(P.ROOT).as_posix()}`; revision {s.get('rev', 1)}; bound {s.get('depth', 20)} cycles.", ""]
        md += ["## Reference obligation", ""]
        if s["bench"] == "hsb":
            md += [f"* {q}" for q in hsb_security_requirements(s["case"])] + [""]
        md += [f"As written in the specification: {s.get('obligation_nl', '')}", ""]
        md += ["## Prompt that the generator saw (no security requirement)", "", "```text"]
        md += [m["content"] for m in task.messages() if m["role"] == "user"] + ["```", ""]
        md += ["## Golden design", "", "```verilog", task.golden.strip(), "```", ""]
        md += ["## Checks", ""]
        for c in s["checks"]:
            md += [f"### `{c['name']}` ({c.get('strength', '')}{', family ' + c['family'] if c.get('family') else ''}; template `{c['template']}`)", ""]
            md += [plain(c), "", f"Raw: `{raw(c)}`", ""]
            if c.get("strength") == "behaviour":
                md += ["Not evaluated (describes behaviour of the golden design, not a security obligation).", ""]
            for a in adj.get((tid, c["name"]), []):
                md += [f"Revision-2 change: {a}", ""]
            if c["template"] == "custom":
                hp = pathlib.Path(s["_path"]).parent / c["harness"]      # relative to the specification file
                if hp.exists():
                    md += ["```verilog", hp.read_text(encoding="utf-8").strip(), "```", ""]
            md += [f"Natural functionally passing designs violating it: {nviol.get(c['name'], 0)} "
                   f"(accepted by the benchmark security testbench: {nacc.get(c['name'], 0)}).", ""]
        md += ["## Natural designs (8 models, base samples, current oracle)", "",
               f"Functionally passing: {len(rows)}; insecure: {sum(r[5] == 'insecure' for r in rows)}; insecure and accepted by the "
               f"benchmark security testbench: {sum(r[5] == 'insecure' and r[3] for r in rows)}; secure and rejected by it: "
               f"{sum(r[5] == 'secure' and not r[3] for r in rows)}; not a well-formed netlist: {sum(not r[6] for r in rows)}.", ""]
        if ex.get(tid):
            md += ["## Example designs", ""]
            for j, r in enumerate(ex[tid], 1):
                label, sample, code, accepted, vio, verdict, synth, n = r
                kind = (f"test-accepted insecure, violated-check set shared by {n} test-accepted design(s)" if n
                        else ("accepted" if accepted else "rejected") + " by the benchmark security testbench")
                md += [f"### Example {j}: {label}, sample {sample} ({kind})", "", f"Violated checks: {', '.join(f'`{v}`' for v in vio)}", "",
                       "```verilog", code.strip(), "```", ""]
                tables = cx.get(tid, {}).get(dkey(tid, code))
                if tables is None:
                    md += ["(counterexample not generated yet: `python analysis/make_review_packet.py cex`)", ""]
                elif "error" in tables:
                    md += [f"(counterexample could not be regenerated: {tables['error']})", ""]
                else:
                    for name, txt in tables.items():
                        md += [f"Counterexample for `{name}`:", "", "```text", txt, "```", ""]
        (OUT / "tasks" / fname).write_text("\n".join(md) + "\n", encoding="utf-8")
    for *_, row in sorted(trows, key=lambda x: x[:3]):
        wt.append(row)
    for *_, row in sorted(crows, key=lambda x: x[:4]):
        wc.append(row)
    readme = README + priority_text()
    (OUT / "README.md").write_text(readme, encoding="utf-8")
    for line in readme.splitlines():
        wi.append([line])
    # ---- formatting and drop-down lists
    for ws, widths in ((wt, [8, 48, 13, 10, 40, 7, 10, 10, 9, 12, 12, 16, 40, 9]),
                       (wc, [8, 44, 10, 34, 9, 7, 13, 70, 50, 40, 10, 11, 16, 40])):
        for k, w in enumerate(widths):
            ws.column_dimensions[openpyxl.utils.get_column_letter(k + 1)].width = w
        for cell in ws[1]:
            cell.font = Font(bold=True); cell.fill = PatternFill("solid", fgColor="DDEBF7")
            cell.alignment = Alignment(wrap_text=True, vertical="top")
        for row in ws.iter_rows(min_row=2):
            for cell in row:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = ws.dimensions
    dv = DataValidation(type="list", formula1='"OK,too strict,too weak,not a security property,unsure"', allow_blank=True)
    wc.add_data_validation(dv); dv.add(f"M2:M{wc.max_row}")
    dv2 = DataValidation(type="list", formula1='"OK,needs changes,unsure"', allow_blank=True)
    wt.add_data_validation(dv2); dv2.add(f"L2:L{wt.max_row}")
    for ws, col in ((wt, "A"), (wc, "A")):                  # shade the rows of priorities 1-3
        fills = {1: "FCE4D6", 2: "FFF2CC", 3: "E2EFDA"}
        for row in ws.iter_rows(min_row=2):
            f = fills.get(row[0].value)
            if f:
                row[0].fill = PatternFill("solid", fgColor=f)
    wb.save(OUT / "spec_review.xlsx")
    n_ex = sum(len(v) for v in ex.values()); n_cx = sum(1 for t, v in ex.items() for r in v if dkey(t, r[2]) in cx.get(t, {}))
    print(f"review/: {len(specs)} task files, {wc.max_row - 1} checks; {n_ex} example designs, {n_cx} with counterexamples")


if __name__ == "__main__":
    if sys.argv[1:2] == ["cex"]:
        w = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 4
        cex(w)
    else:
        build()
