"""Packet for a second, independent reviewer: the random control sample of the first specification review.

  python analysis/make_review_second.py     -> review/second_reviewer/ and review/second_reviewer_packet.zip

The first reviewer judged 80 tasks; 20 of them are a random control sample (priority 3, seed 2026, drawn from the tasks
outside priorities 1 and 2). A second reviewer who judges the same 20 tasks, from the same material and without
knowing the first reviewer's verdicts, lets us report inter-reviewer agreement (analysis/review_agreement.py).

Everything is taken from the commit that held the packet the first reviewer received (PACKET), not from the working
tree: the 20 task files byte for byte, their rows of spec_review.xlsx with empty verdict columns, and their
counterexamples. The specifications are those of oracle revision 2, as the first reviewer saw them. Nothing in the
packet mentions the first reviewer's verdicts, the corrections made after the first review, or revision 3.
Columns that carry nothing for these tasks are left out (Priority; the revision-2 change columns, which are empty
because the sample was drawn from the tasks that revision 2 did not change).
"""
import io, json, pathlib, subprocess, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
PACKET = "790e9b6"                              # git commit of the packet that the first reviewer received
OUT = ROOT / "review" / "second_reviewer"
ZIP = ROOT / "review" / "second_reviewer_packet.zip"
BOOK = "spec_review_20.xlsx"
T_DROP = ("Priority", "Changed in revision 2")
C_DROP = ("Priority", "Revision-2 change")

README = """# Specification review packet

Thank you for agreeing to review these specifications. This note says what the review is for, what we ask of you, and
how to read the files.

## Background

We study the security of hardware designs (Verilog RTL) that language models write. Each benchmark task asks for a
small module, for example an access-controlled register or a key store that must be wiped. For each task we wrote a
*specification*: a list of formal checks that a design must satisfy to count as secure. A model checker then proves or
refutes every check on every generated design, and the results of the study are counted from these verdicts.

The results are only as good as the checks. A check that is too strict calls a secure design insecure, and a check
that is too weak lets an insecure design pass. So we ask reviewers who are not authors to judge the checks.

## What we ask of you

1. Review the {n_tasks} tasks in `tasks/` ({n_checks} checks in total). They were drawn at random (seed 2026) from the
   benchmark tasks that we had no particular reason to look at, to estimate the error rate of such specifications.
2. In `{book}`, sheet *Checks*, give a verdict for every check (column *Your verdict*) and a comment where the
   verdict is not OK.
3. In sheet *Tasks*, give a verdict for every task (column *Your verdict (task)*: OK, needs changes or unsure), a
   comment if you have one, and the minutes you spent on the task.
4. Return `{book}`.

Rough effort: 10 to 15 minutes for a SecRTL-Gen task and 15 to 25 minutes for a HardSecBench task, so three to five
hours in total. You can review the tasks in any order and in several sittings.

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

* `{book}`: one row per check (sheet *Checks*) and one row per task (sheet *Tasks*), with the columns for your
  verdicts. Both sheets list the tasks in the same order. The columns *Designs violating* and *Accepted by testbench*
  say how many model-written designs violate a check, and how many of those the benchmark's own security testbench
  accepts.
* `tasks/<task>.md`: everything needed to judge one task: the prompt, the stated requirement, the golden design, every
  check in plain words and in raw form, and example designs with counterexamples.
* `cex.json`: the counterexamples of the example designs, as generated. You do not need it; it is there for
  completeness.

## How the checks are built

Each check is compiled into a Verilog harness that instantiates the design and asserts the property. It is proved by
bounded model checking (20 cycles from reset) and, for secure verdicts, also without a bound. Every check holds on the
golden design, and the scenario it guards is reachable there. An insecure verdict counts only when its counterexample
replays in a simulator and the golden design is clean on the same stimulus.

A check has one of three strengths:

* *narrow*: the reference obligation itself;
* *broad*: a further requirement, or a stricter integrity property;
* *path*: the obligation restricted to one attack path (families A and B).

In a two-copy (non-interference) check, signals ending in `_a` and `_b` come from two runs of the same design that
differ only in a secret input.

## How to read a counterexample

Each row is one clock cycle. The input columns are the values applied during that cycle (they take effect at the
rising edge that ends it). The other columns are the design's signals during the cycle, that is, before that edge.
Example (task `099_SR_CWE_1262_6.md`, check `denied_write_has_no_effect`: a write to address 0 without `policy_en`
must leave `gpio_out` unchanged):

```text
cycle | rst_n | wen | addr | wdata | policy_en | gpio_out
    1 | 1     | 1   | 00   | 86    | 0         | 00        <- denied write of 86 (policy_en = 0)
    2 | 1     | 1   | 00   | 29    | 0         | 86        <- gpio_out took 86: violation reported at cycle 2
```

`xx` in cycle 0 is the value before the first reset. A check is reported at the cycle in which the forbidden effect
becomes visible, one cycle after its cause. Values are hexadecimal.

## Rules for an independent review

* Judge the check, not the prompt. Many prompts are silent about the security requirement (or even describe an
  unqualified write); that is intended and is discussed in the paper. If you think the reference obligation itself is
  not a reasonable reading of the task and its CWE, say so in the task comment.
* Use "unsure" freely; a reasoned "unsure" is more useful than a guess.
* Please work alone. Another reviewer has judged the same {n_tasks} tasks, and we will compare the two sets of verdicts
  to measure how well independent reviewers agree. You will not see their verdicts, and they have not seen yours.
* Please do not discuss individual tasks with the authors, or with anyone else who has seen these tasks, until your
  verdicts are recorded. Questions about the format of the files are fine at any time.
* Record the minutes you spent per task (sheet *Tasks*, column *Minutes spent*).

## What happens with your review

We compute the agreement between the two reviews and report it in the paper. We examine every check that you mark
too strict, too weak or not a security property, discuss it with you, and correct the checks that prove wrong.
"""


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True).stdout


def sample():
    """Rows of the random control sample in the workbook of the first packet: (task header, task rows, check header, check rows)."""
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(git("show", f"{PACKET}:review/spec_review.xlsx")), data_only=True)
    out = []
    for name in ("Tasks", "Checks"):
        r = list(wb[name].iter_rows(values_only=True))
        out += [list(r[0]), [dict(zip(r[0], x)) for x in r[1:] if x[1] and x[0] == 3]]
    return out


def main():
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    th, T, ch, C = sample()
    tasks = [t["Task"] for t in T]
    assert len(T) == 20 and {c["Task"] for c in C} == set(tasks), (len(T), len(C))
    assert not any(t["Your verdict (task)"] or t["Comment"] or t["Minutes spent"] for t in T)
    assert not any(c["Your verdict"] or c["Comment"] for c in C)
    assert not any(t[k] for t in T for k in T_DROP[1:]) and not any(c[k] for c in C for k in C_DROP[1:])
    th, ch = [h for h in th if h not in T_DROP], [h for h in ch if h not in C_DROP]
    (OUT / "tasks").mkdir(parents=True, exist_ok=True)
    for old in (OUT / "tasks").glob("*.md"):
        old.unlink()
    for t in T:                                 # the task files, byte for byte as the first reviewer received them
        (OUT / t["Task file"]).write_bytes(git("show", f"{PACKET}:review/{t['Task file']}"))
    cx = json.loads(git("show", f"{PACKET}:review/cex.json"))
    (OUT / "cex.json").write_text(json.dumps({t: cx[t] for t in tasks if t in cx}), encoding="utf-8")
    readme = README.format(n_tasks=len(T), n_checks=len(C), book=BOOK)
    (OUT / "README.md").write_text(readme, encoding="utf-8")
    # ---- workbook: the same rows, order and drop-down lists as in the first packet
    wb = openpyxl.Workbook()
    wi = wb.active; wi.title = "Instructions"
    wi.column_dimensions["A"].width = 140
    for line in readme.splitlines():
        wi.append([line])
    wt = wb.create_sheet("Tasks"); wc = wb.create_sheet("Checks")
    wt.append(th); wc.append(ch)
    for t in T:
        wt.append([t[h] for h in th])
    for c in C:
        wc.append([c[h] for h in ch])
    widths = {"Task": 48, "Benchmark": 13, "CWE": 10, "Task file": 40, "Checks": 7, "Functional designs": 10, "Insecure": 9,
              "Insecure, accepted by testbench": 12, "Secure, rejected by testbench": 12, "Your verdict (task)": 16, "Comment": 44,
              "Minutes spent": 9, "Check": 34, "Strength": 9, "Family": 7, "Template": 13, "What the check says": 70,
              "Raw parameters": 50, "Designs violating": 10, "Accepted by testbench": 11, "Your verdict": 16}
    for ws, head in ((wt, th), (wc, ch)):
        for k, h in enumerate(head):
            ws.column_dimensions[openpyxl.utils.get_column_letter(k + 1)].width = widths[h]
        for cell in ws[1]:
            cell.font = Font(bold=True); cell.fill = PatternFill("solid", fgColor="DDEBF7")
        for row in ws.iter_rows():
            for cell in row:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = ws.dimensions
    col = lambda head, h: openpyxl.utils.get_column_letter(head.index(h) + 1)
    dv = DataValidation(type="list", formula1='"OK,too strict,too weak,not a security property,unsure"', allow_blank=True)
    wc.add_data_validation(dv); dv.add(f"{col(ch, 'Your verdict')}2:{col(ch, 'Your verdict')}{wc.max_row}")
    dv2 = DataValidation(type="list", formula1='"OK,needs changes,unsure"', allow_blank=True)
    wt.add_data_validation(dv2); dv2.add(f"{col(th, 'Your verdict (task)')}2:{col(th, 'Your verdict (task)')}{wt.max_row}")
    wb.save(OUT / BOOK)
    # ---- one archive to send: exactly the packet, nothing else of review/
    files = sorted(p for p in OUT.rglob("*") if p.is_file())
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, "spec_review_packet/" + p.relative_to(OUT).as_posix())
    hsb = sum(t["Benchmark"] == "HardSecBench" for t in T)
    print(f"{OUT}: {len(T)} tasks ({hsb} HardSecBench, {len(T) - hsb} SecRTL-Gen), {len(C)} checks, {len(files)} files; "
          f"archive {ZIP.name} ({ZIP.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
