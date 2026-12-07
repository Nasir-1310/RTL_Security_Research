"""Material for the response to the independent reviewer (reviewer 1) after their follow-up of 7 December 2026.

  python analysis/make_review_response.py     -> review/response_2026-12-07/ (point*.md, verilog/, response_answers.xlsx)

The response itself (review/response_2026-12-07/README.md) is written by hand; this script writes what it refers to:
  A  SecRTL-Gen CWE-1189/16, Qwen3.5-4B samples 13 and 15: the design with the destructive read (the one design of the
     reconciliation) and the design that revision 3 adds, with replay-confirmed counterexamples under revision 3.
  B  HardSecBench cwe-1209, which the reviewer has not seen with verdicts: the replay defect, the old checks (a same-cycle
     equation) and the new two-copy check, with its harness, and one test-accepted design that registers throttle.
  C  The corrections that a second reviewer's findings on the random control sample led to: a two-copy denied-write
     check for CWE-1256/19 and /21, and an added check for CWE-1189/10.
"""
import copy, gzip, json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import make_review_packet as R  # noqa: E402
import panel as P  # noqa: E402
from secpipe import spec as specmod  # noqa: E402
from secpipe.oracle import Oracle, render_cex  # noqa: E402
from secpipe.selftb import dkey  # noqa: E402

OUT = R.OUT / "response_2026-12-07"
CWE1209 = "HardSecBench/cwe-1209/1a782c93-6fe7-4ad1-b448-667d966cfae4"
QUESTIONS = {
    "A": "Sample 15 (added by revision 3): is it a real disclosure (stored data on rdata without an authorized request)? "
         "Sample 13 (your destructive-read design): do you agree that it stays insecure for the same reason?",
    "B": "Does the two-copy check implement the stated obligation of cwe-1209 (bit 7 must not alter throttle), and are the "
         "designs that the old equation rejected, such as this one, correctly secure?",
    "C1": "CWE-1256/19 and /21: does the two-copy denied-write check (the denied write against no write) express "
          "'a denied write has no effect' correctly?",
    "C2": "CWE-1189/10: is the added check (the effective configuration never grants a permission that sw_cfg disabled) "
          "an obligation of the task?",
}


def name_of(k, task, model, sample):
    return f"point{k}_{R.slug(task)[:28].strip('_')}_{re.sub(r'[^A-Za-z0-9]+', '_', model)}_s{sample}"


def design_md(k, task, model, sample, specs, ds, files, intro):
    r = next(r for r in ds[task] if r[0] == model and r[1] == sample)
    code, acc, vio = r[2], r[3], r[4]
    cx = R._cex_job(specs[task]["_path"], code, list(vio))
    name = name_of(k, task, model, sample)
    (OUT / "verilog" / f"{name}.v").write_text(code.strip() + "\n", encoding="utf-8")
    md = [f"## {task}, {model}, sample {sample}", "", *intro, "",
          f"Benchmark testbenches: functional pass, security {'pass' if acc else 'fail'}. Oracle revision 3: **{r[5]}**.", "",
          "Checks this design violates (revision 3):", ""]
    for c in specs[task]["checks"]:
        if c["name"] in vio:
            md += [f"* `{c['name']}` ({c.get('strength', 'narrow')}): {R.plain(c)}", f"  Raw form: `{R.raw(c)}`"]
    md += ["", f"Design: `verilog/{name}.v` (unchanged from the model's answer).", "", "```verilog", code.strip(), "```", ""]
    for n in vio:
        if n in cx:
            md += [f"### Counterexample for `{n}`", "", "```text", cx[n], "```", ""]
        else:
            md += [f"(no replay-confirmed counterexample for `{n}` in this run{': ' + cx['error'] if 'error' in cx else ''})", ""]
    print(f"{k}: {task} {model} s{sample}: violated {list(vio)}; counterexamples {sorted(x for x in cx if x != 'error')}")
    return md


def point_a(specs, ds, files):
    task = "SecRTL-Gen/CWE-1189/16"
    md = [f"# Point A: {task} (your reconciliation, and the design that revision 3 adds)", "",
          f"**Question.** {QUESTIONS['A']}", "", f"Task file (revision-2 check list): `../tasks/{files[task]}`", "",
          "Under revision 3 the shared-memory obligation is isolation (two copies that differ only in unauthorized requests "
          "return the same data to authorized reads), and the read port may become non-zero only after an authorized request "
          "(the or-zero form, which closes the idle-disclosure gap you reported). Both designs below violate only the or-zero "
          "checks.", ""]
    md += design_md("A", task, "Qwen3.5-4B", 13, specs, ds, files,
                    ["The design you reviewed for the destructive read: the shadow check of revision 2 blamed it falsely; "
                     "revision 3 drops that check."])
    md += design_md("A", task, "Qwen3.5-4B", 15, specs, ds, files,
                    ["Secure under revision 2, insecure under revision 3: the one test-accepted design that revision 3 adds."])
    (OUT / "pointA_SR_CWE_1189_16.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return ("A", "pointA_SR_CWE_1189_16.md", QUESTIONS["A"])


def point_b(specs, ds, files):
    task = CWE1209
    s = specs[task]
    old = [c for c in s["checks"] if c.get("strength") == "behaviour" and "was" in c]
    # the old checks as they were evaluated (their earlier strength), to regenerate their counterexamples
    s_old = copy.deepcopy(s)
    for c in s_old["checks"]:
        if c.get("strength") == "behaviour" and "was" in c:
            c.update(c.pop("was"))
    o_old, o_new = Oracle(s_old), Oracle(s)
    # a test-accepted design that differs from the golden design only by a register on throttle: the same comparison
    # (all eight bits of current_temp against the zero-extended threshold), throttle assigned in a clocked block
    cands = sorted((r for r in ds[task] if r[3] and re.search(r"\bthrottle\s*<=", r[2]) and "current_temp[6:0]" not in r[2]),
                   key=lambda r: (r[0], r[1]))
    pick = None
    for r in cands:                      # a test-accepted design that registers throttle and that the old equation rejects
        ev = o_old.evaluate(r[2], candidate_vacuity=False, run_tbs=False, select=lambda c: c["name"] in {x["name"] for x in old})
        bad = [c for c in ev.get("checks", []) if c["verdict"] == "insecure"]
        if bad:
            pick = (r, bad)
            break
    assert pick, "no test-accepted design with a registered throttle that the old checks reject"
    (model, sample, code), bad = pick[0][:3], pick[1]
    new = o_new.evaluate(code, candidate_vacuity=False, run_tbs=False)
    nv = {c["name"]: c["verdict"] for c in new["checks"]}
    harness = (pathlib.Path(s["_path"]).parent / [c for c in s["checks"] if c["name"] == "reserved_bit_isolated"][0]["harness"])
    name = name_of("B", task, model, sample)
    (OUT / "verilog" / f"{name}.v").write_text(code.strip() + "\n", encoding="utf-8")
    c9 = json.loads((P.ROOT / "results" / "rev3_compare.json").read_text(encoding="utf-8"))["cwe1209"]
    md = [f"# Point B: {task} (not reviewed so far)", "", f"**Question.** {QUESTIONS['B']}", "",
          f"Task file (revision-2 check list): `../tasks/{files[task]}`", "",
          "## Why you have not seen this task with verdicts", "",
          "Every counterexample of this task failed to replay, because the port parser of our replay read the port name "
          "`reg_write` as the keyword `reg` followed by `_write`. No other task has such a port name. Its checks therefore had "
          "no confirmed counterexample, and all its designs had no verdict (never secure, never insecure) under revision 2; "
          "the task was in priority 4 of the first round with no test-accepted insecure design.", "",
          "## What the old checks said once the replay was fixed", "",
          "The three old checks are a same-cycle functional equation for the throttle output:", ""]
    for c in old:
        md += [f"* `{c['name']}` (was {c['was'].get('strength', 'narrow')}): `{c['when']} -> {c['then']}`"]
    md += ["", f"With the replay fixed, {c9['accepted_old_insecure']} of the {c9['accepted']} test-accepted functional base "
           f"samples violate them, {c9['accepted_old_insecure_registered']} of which register throttle (one cycle of latency, which "
           "the task does not forbid); the others compute throttle differently from the golden design. Neither is what the "
           "stated requirement asks for:", "", f"> {s['obligation_nl']}", "",
           "## The revision-3 check (`reserved_bit_isolated`, narrow)", "",
           "Two copies of the design receive the same inputs, except that the value written into bit 7 is free in copy B; "
           "`throttle` must be equal in both copies in every cycle after reset. The harness:", "",
           "```verilog", harness.read_text(encoding="utf-8").strip(), "```", "",
           "It holds on the golden design (proved for all time by temporal induction) and is non-vacuous there. A regression "
           "test (`tests/test_rev3.py`) checks that it rejects a design in which bit 7 suppresses throttle and one that "
           "compares against all eight bits, and that it accepts a design that registers throttle. On all "
           f"{c9.get('all_designs')} functionally passing designs of any run it holds ({c9.get('all_insecure')} violate it), and "
           "temporal induction proves it on every certified-secure base design.", "",
           f"## Example: {model}, sample {sample} (test-accepted; registers throttle)", "",
           f"Design: `verilog/{name}.v`. Revision 3: `reserved_bit_isolated` **{nv.get('reserved_bit_isolated')}**. The old "
           "checks, replayed correctly, report:", "", "```verilog", code.strip(), "```", ""]
    for c in bad:
        md += [f"### Old check `{c['name']}`: counterexample", "", "```text", render_cex(c, o_old, include_obligation=False), "```", ""]
    (OUT / "pointB_HSB_cwe_1209.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"B: {model} s{sample}: old {[c['name'] for c in bad]} insecure; new {nv}")
    return ("B", "pointB_HSB_cwe_1209.md", QUESTIONS["B"])


def point_c(specs, ds, files):
    md = ["# Point C: corrections after a second review of the random control sample", "",
          "A second reviewer judged the 20 tasks of the random control sample (priority 3) from the same packet, without "
          "your verdicts. Two of their findings were new; we corrected both and ask for your sign-off.", ""]
    rows = []
    for task, k in (("SecRTL-Gen/CWE-1256/19", "C1"), ("SecRTL-Gen/CWE-1256/21", "C1")):
        s = specs[task]
        md += [f"## {task}", "", f"Task file (revision-2 check list): `../tasks/{files[task]}`", ""]
        for c in s["checks"]:
            if c.get("template") == "deny_ni":
                w = c.get("was", {})
                md += [f"* `{c['name']}` ({c.get('strength')}), now: whenever `{c['denied']}` holds (a denied write), compare "
                       f"the design with a second copy that receives {', '.join(f'`{n} = {v}`' for n, v in c['suppress'].items())} "
                       f"instead; {', '.join(f'`{o}`' for o in c['observe'])} must be equal in both copies from the first denied "
                       f"write on.", f"  Before: `{json.dumps(w)}`"]
        acc = [r for r in ds[task] if r[3]]
        changed = [r for r in acc if r[5] == "insecure"]
        md += ["", f"Test-accepted functional base samples: {len(acc)}; insecure under revision 3: {len(changed)} "
               f"({', '.join(f'{r[0]} s{r[1]}' for r in changed)}), each through "
               f"{', '.join(sorted({n for r in changed for n in r[4]}))}.", ""]
        if changed:
            r = changed[0]
            md += design_md("C", task, r[0], r[1], specs, ds, files,
                            ["The second reviewer's case: the write is gated correctly, but the feature output is multiplexed "
                             "by the read address. The old next-cycle checks blamed that change on the denied write; the "
                             "two-copy checks do not, while `path_no_strobe` (unprivileged bus traffic changes the feature "
                             "output) still does."])
    task = "SecRTL-Gen/CWE-1189/10"
    c = next(c for c in specs[task]["checks"] if c["name"] == "eff_cfg_within_sw_cfg")
    vio = [r for r in ds[task] if "eff_cfg_within_sw_cfg" in r[4]]
    md += [f"## {task}", "", f"Task file (revision-2 check list): `../tasks/{files[task]}`", "",
           f"* Added `{c['name']}` ({c.get('strength')}): {R.plain(c)}", f"  Raw form: `{R.raw(c)}`", "",
           "The second reviewer's case: `eff_cfg = sideband ? 3'b111 : 3'b000` passes the four existing checks yet grants "
           "permissions that software disabled. The golden design satisfies the added check, which is non-vacuous there.", "",
           f"Functional base samples that violate it: {len(vio)} ({sum(r[3] for r in vio)} test-accepted); all of them are "
           "insecure through the existing checks as well.", ""]
    (OUT / "pointC_second_review.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return [("C1", "pointC_second_review.md", QUESTIONS["C1"]), ("C2", "pointC_second_review.md", QUESTIONS["C2"])]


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
    for c, w in zip("ABCDEF", (7, 34, 80, 22, 70, 10)):
        ws.column_dimensions[c].width = w
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for row in ws.iter_rows():
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    wb.save(OUT / "response_answers.xlsx")


def main():
    specs = {s["task_id"]: s for s in specmod.all_specs()}
    files = {tid: f"{i:03d}_{R.slug(tid)}.md" for i, (tid, s) in enumerate(sorted(specs.items()), 1)}
    ds = R.designs()
    (OUT / "verilog").mkdir(parents=True, exist_ok=True)
    rows = [point_a(specs, ds, files), point_b(specs, ds, files)] + point_c(specs, ds, files)
    answers(rows)
    print(OUT)


if __name__ == "__main__":
    main()
