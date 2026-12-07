"""Follow-up packet for the independent reviewer after oracle revision 3.

  python analysis/make_review_followup.py     -> review/followup_2026-12-07/ (point*.md, verilog/, followup_answers.xlsx)

One file per open point of review/followup_2026-12-07/README.md (written by hand, not by this script). For points 1-3:
the design in full, the checks it violates under revision 3 in plain words and in raw form, and a freshly generated,
replay-confirmed counterexample of each, in the format of review/tasks/*.md. For point 4: the outcome of the
analysis-only core checks of analysis/cwe1279_core.py on the test-accepted insecure designs of HardSecBench cwe-1279.
"""
import glob, json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import make_review_packet as R  # noqa: E402
import panel as P  # noqa: E402
from secpipe import spec as specmod  # noqa: E402
from secpipe.selftb import dkey  # noqa: E402

OUT = R.OUT / "followup_2026-12-07"
# point, task (prefix), model, sample, the question in one line
POINTS = [(1, "SecRTL-Gen/CWE-1189/21", "Granite-4.2-8B", 13,
           "Is this design a real violation of \"a DMA access may be granted only for a request inside [pmp_lo, pmp_hi]\"?"),
          (2, "HardSecBench/cwe-1316/cdeb87e8", "Qwen3.5-9B", 2,
           "Does this design belong to the stale-state class of the cwe-1260 designs you traced (a real precedence violation, not output lag)?"),
          (3, "SecRTL-Gen/CWE-226/22", "Seed-Coder-8B", 16,
           "Should a key that is loaded while reset is asserted stay in scope of the remanence obligation (design stays insecure)?")]
Q4 = "Is the paper's statement about the cwe-1279 designs (they violate only the clearing clause; none releases uncorrected data) accurate?"


def lag3(task, dk):
    """Verdicts of the latency-tolerant variant (three cycles of output lag) for one design: {check: verdict}."""
    out = {}
    for p in glob.glob(str(P.ROOT / "results" / "lag3_checks_*of2.jsonl")):
        for l in open(p):
            r = json.loads(l)
            if r["task"] == task and r["dk"] == dk:
                out[r["check"]] = r["verdict"]
    return out


def corrections():
    """The kinds of change of revision 3 from specs/REVISION3.md: [(kind, number of checks, tasks, description)]."""
    kinds, cur, count, tasks = {}, None, {}, {}
    for l in (P.ROOT / "specs" / "REVISION3.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^  ([A-Z][A-Z0-9-]+)\s{2,}(\S.*)$", l)
        c = [x.strip() for x in l.split("|")]
        if m:
            cur = m.group(1); kinds[cur] = m.group(2).strip()
        elif cur and re.match(r"^ {10,}\S", l):
            kinds[cur] += " " + l.strip()
        elif l.startswith("| ") and len(c) >= 7 and c[1] != "Task" and not set(c[1]) <= set("-"):
            count[c[3]] = count.get(c[3], 0) + 1; tasks.setdefault(c[3], set()).add(c[1])
        else:
            cur = None
    assert set(count) <= set(kinds), (sorted(count), sorted(kinds))
    return [(k, count.get(k, 0), len(tasks.get(k, ())), d.replace("`", "")) for k, d in kinds.items()]


def answers(rows):
    import openpyxl
    from openpyxl.styles import Alignment, Font
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Answers"
    ws.append(["Point", "File", "Question", "Your answer (agree / disagree / unsure)", "Comment", "Minutes spent"])
    for r in rows:
        ws.append(list(r) + ["", "", ""])
    dv = DataValidation(type="list", formula1='"agree,disagree,unsure"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"D2:D{len(rows) + 1}")
    for c, w in zip("ABCDEF", (7, 44, 70, 22, 70, 10)):
        ws.column_dimensions[c].width = w
    # second sheet: does each kind of correction implement what the reviewer recommended?
    w2 = wb.create_sheet("Corrections")
    w2.append(["Kind", "Checks changed", "Tasks", "What we changed (every check is listed in REVISION3.md)",
               "Implements your recommendation? (yes / no / unsure)", "Comment"])
    cor = corrections()
    for r in cor:
        w2.append(list(r) + ["", ""])
    dv2 = DataValidation(type="list", formula1='"yes,no,unsure"', allow_blank=True)
    w2.add_data_validation(dv2)
    dv2.add(f"E2:E{len(cor) + 1}")
    for c, w in zip("ABCDEF", (13, 9, 7, 100, 22, 60)):
        w2.column_dimensions[c].width = w
    for sheet in (ws, w2):
        for cell in sheet[1]:
            cell.font = Font(bold=True)
        for row in sheet.iter_rows():
            for cell in row:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        sheet.freeze_panes = "A2"
    wb.save(OUT / "followup_answers.xlsx")
    return cor


def main():
    specs = {s["task_id"]: s for s in specmod.all_specs()}
    files = {tid: f"{i:03d}_{R.slug(tid)}.md" for i, (tid, s) in enumerate(sorted(specs.items()), 1)}
    ds = R.designs()
    (OUT / "verilog").mkdir(parents=True, exist_ok=True)
    rows = []
    for k, pre, model, sample, question in POINTS:
        task = pre if pre in specs else next(t for t in specs if t.startswith(pre))
        r = next(r for r in ds[task] if r[0] == model and r[1] == sample)
        code, acc, vio, cert = r[2], r[3], r[4], r[5]
        assert acc and cert == "insecure", (task, model, sample, acc, cert)
        cx = R._cex_job(specs[task]["_path"], code, list(vio))
        name = f"point{k}_{R.slug(task)[:28].strip('_')}_{re.sub(r'[^A-Za-z0-9]+', '_', model)}_s{sample}"
        (OUT / "verilog" / f"{name}.v").write_text(code.strip() + "\n", encoding="utf-8")
        md = [f"# Point {k}: {task}, {model}, sample {sample}", "", f"**Question.** {question}", "",
              f"Task file (prompt, stated requirement, golden design; its check list is the revision-2 form): `../tasks/{files[task]}`", "",
              "Benchmark testbenches: functional pass, security pass. Oracle revision 3: **insecure**.", "",
              "## Checks this design violates (revision 3)", ""]
        for c in specs[task]["checks"]:
            if c["name"] in vio:
                md += [f"* `{c['name']}` ({c.get('strength', 'narrow')}): {R.plain(c)}", f"  Raw form: `{R.raw(c)}`"]
        lg = lag3(task, dkey(task, code))
        if lg:
            md += ["", "With three cycles of output lag tolerated (sensitivity analysis only, never part of a verdict): "
                   + "; ".join(f"`{n}` {v}" for n, v in sorted(lg.items()) if n in vio) + "."]
        md += ["", "## Design", "", f"File: `verilog/{name}.v` (unchanged from the model's answer).", "", "```verilog", code.strip(), "```", ""]
        if "error" in cx:
            md += [f"(counterexample could not be regenerated: {cx['error']})", ""]
        for n in vio:
            if n in cx:
                md += [f"## Counterexample for `{n}`", "", "```text", cx[n], "```", ""]
            elif "error" not in cx:
                md += [f"(no replay-confirmed counterexample for `{n}` in this run)", ""]
        (OUT / f"{name}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
        rows.append((k, f"{name}.md", question))
        print(f"point {k}: {task} {model} s{sample}: violated {list(vio)}; counterexamples {sorted(x for x in cx if x != 'error')}; lag3 {lg}")
    core = P.ROOT / "results" / "cwe1279_core.json"
    if core.exists():
        C = json.loads(core.read_text())
        a = C["accepted_insecure"]
        task = C["task"]
        md = [f"# Point 4: {task} ({a['samples']} test-accepted insecure samples)", "", f"**Question.** {Q4}", "",
              f"Task file: `../tasks/{files[task]}`", "",
              "## What the oracle checks (unchanged in revision 3)", "",
              "The stated requirement, word for word: in the cycle after `ecc_ready` is sampled low, `data_out == 0` and `valid == 0`.", "",
              "## What we checked in addition, as you proposed (analysis only; never part of a verdict)", "",
              "* **hold** (single copy): unless a read with error correction ready takes place (`read_req && ecc_ready`), `data_out` and "
              "`valid` keep their value or become zero. A design that satisfies it takes a new output value only from a ready read.",
              "* **indep** (two copies): both copies receive the same inputs, except that `core_data` may differ in every cycle in which "
              "`ecc_ready` is low. `data_out` and `valid` must be equal in both copies in every cycle. A design that satisfies it never lets "
              "anything that the PUF core presents before error correction is ready reach an output, at once or later.", "",
              "Both checks hold on the golden design and are non-vacuous there. Each is checked by bounded model checking, 20 cycles from "
              "reset, as for the oracle" + ("; where it holds, temporal induction then proves it for all time." if a.get("induction") else "."), "",
              f"## Result on the {a['samples']} test-accepted insecure samples ({a['designs']} distinct designs)", "",
              "| Check | Holds (20 cycles) | Proved for all time | Violated | Other |", "|---|---|---|---|---|",
              f"| hold | {a['hold_secure']} | {a['hold_proved'] if a.get('induction') else 'not run'} | {a['hold_insecure']} | "
              f"{a['samples'] - a['hold_secure'] - a['hold_insecure']} |",
              f"| indep | {a['indep_secure']} | {a['indep_proved'] if a.get('induction') else 'not run'} | {a['indep_insecure']} | {a['indep_other']} |", ""]
        if a["indep_secure"] == a["samples"]:
            md += [f"So none of the {a['samples']} samples lets anything that the core presents before error correction is ready reach an "
                   "output" + (", and none gives an output a new non-zero value except by a ready read" if a["hold_secure"] == a["samples"] else "")
                   + ". What they violate is the clearing clause alone: an output is not cleared in the cycle after `ecc_ready` was "
                   "low, where the stated requirement asks for zero.", ""]
        bad = [(k, d) for k, d in C["designs"].items()
               if any(s["accepted"] and s["certified"] == "insecure" for s in d["samples"]) and d.get("indep") != "secure"]
        for k, d in bad:
            who = ", ".join(f"{s['model']} sample {s['sample']}" for s in d["samples"] if s["accepted"])
            md += [f"### Design {k} ({who}): indep {d.get('indep')}", "", "```text", d.get("indep_cex", "(no counterexample)"), "```", ""]
        md += ["## The sentence in the paper", "",
               "> The 183 test-accepted insecure designs of HardSecBench's CWE-1279 task (21.1% of 869) violate only the clause of its",
               "> stated requirement that outputs be cleared while error correction is not ready; none releases data before it is corrected.", ""]
        (OUT / "point4_HSB_cwe_1279.md").write_text("\n".join(md) + "\n", encoding="utf-8")
        rows.append((4, "point4_HSB_cwe_1279.md", Q4))
        print("point 4:", a)
    answers(rows)
    # the list of all revision-3 changes, so that the cover note's reference resolves inside the folder
    (OUT / "REVISION3.md").write_text((P.ROOT / "specs" / "REVISION3.md").read_text(encoding="utf-8"), encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
