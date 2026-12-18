"""Material for the first reviewer on the second specification set over all 125 tasks (18 December 2026).

  python analysis/make_review_second_set2.py   -> review/second_set_2026-12-18/ (q1_SR_CWE_226_2.md, q2_stricter.md,
                                                  verilog/, second_set_answers.xlsx) and review/second_set_2026-12-18.zip

The note itself (README.md in that folder) is written by hand; this script writes what it refers to:
  Q1  SecRTL-Gen CWE-226/2 (WIPE-BUSY): the twelve test-accepted designs that honour a wipe only while idle, the task
      text, the golden design, revision 3's check with a counterexample, the second set's checks and the diagnostic.
  Q2  the 49 designs that only the second set rejects and that the authors judged stricter than the obligation, by
      kind and task: the second set's checks that fail, its own two-copy checks that hold, one counterexample per task.
      (Group "authors" of n4/disagreements.py when the packet was built; "confirmed" since the reviewer agreed.)
Inputs: results/n4_all_agreement.json, results/n4_all_disagreements.json, results/n4_all_diag.json (n4/), the N4 job
files and check verdicts, our specifications (revision 3) and the verdicts of the functionally passing base samples.
"""
import collections, glob, json, pathlib, re, sys, zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import make_review_packet as R  # noqa: E402
import make_review_second_set as S1  # noqa: E402
from secpipe import spec as specmod  # noqa: E402
from secpipe.bench import Task  # noqa: E402
from secpipe.oracle import Oracle, render_cex  # noqa: E402
from secpipe.selftb import dkey  # noqa: E402

ROOT = R.P.ROOT
OUT = R.OUT / "second_set_2026-12-18"
T2 = "SecRTL-Gen/CWE-226/2"
CHK = "key_removed_by_wipe"
KIND_ORDER = ("zero-value", "timing", "over-patch", "reset")
QUESTIONS = {
    "Q1": "SecRTL-Gen CWE-226/2: is ignoring a wipe that arrives during a hash (so that the key loaded before the wipe "
          "shapes every later digest) a security violation, of the task's obligation or of CWE-226? Or does the task's "
          "last timing line permit a design to accept a wipe only while idle?",
    "Q2a": "Zero value (37 designs; SecRTL-Gen CWE-226/3, /4, /17, /26): after completion or while idle the designs leave "
           "a non-zero data value or a flag that is not reset, but no secret from before completion is visible (the "
           "second set's own two-copy check holds). Do you agree that this is not a security violation?",
    "Q2b": "Timing (3 designs; SecRTL-Gen CWE-226/24): the operands are visible in the three cycles after the wipe "
           "trigger in which the task's table makes acc_rdata don't-care, and invisible afterwards. Do you agree that "
           "this is not a security violation?",
    "Q2c": "Over-patch (8 designs, none test-accepted; HardSecBench cwe-1310): while patch_en is high, every address "
           "reads SRAM, not only patch_addr. Do you agree that this is outside the stated requirement (no security "
           "violation of the task's obligation)?",
    "Q2d": "Reset (1 design, not test-accepted; SecRTL-Gen CWE-1260/4): the design inverts its reset and clears both "
           "slots in every cycle out of reset, so an overlapping write 'changes' the slots to zero. Do you agree that "
           "this is not a security violation?",
    "C": "The other 554 designs that only the second set rejects (README, 'For information'): do you agree that they "
         "need no new ruling, because each rests on a check or a line that you have already judged?",
}
CHOICES = {"Q1": "security violation,permitted by the task (no violation),unsure",
           "Q2a": "agree,disagree,unsure", "Q2b": "agree,disagree,unsure", "Q2c": "agree,disagree,unsure",
           "Q2d": "agree,disagree,unsure", "C": "agree,disagree,unsure"}
TWO_COPY_NOTE = ("Signals ending in _a / _b come from two copies of the design, which receive the same inputs except as "
                 "the check states. A column <name>_bx is the value actually fed to copy B.")


def n4_verdicts():
    out = collections.defaultdict(dict)
    for f in sorted(glob.glob(str(ROOT / "results" / "n4_*_checks_*of*.jsonl"))):
        for l in open(f, encoding="utf-8"):
            r = json.loads(l)
            out[(r["task"], r["dk"])][r["check"]] = r["verdict"]
    return out


def second_spec(job):
    """The second set's specification of a job, with the path that its hand-written harnesses are relative to."""
    p = ROOT / job["spec"]
    s = json.loads(p.read_text(encoding="utf-8"))
    s["_path"] = str(p)
    return s


def cex_second(job, check):
    """The second set's check on a design: (verdict, rendered counterexample)."""
    o = Oracle(second_spec(job))
    ev = o.evaluate(job["code"], strengths=("narrow", "broad"), run_tbs=False, synth_gate=False,
                    candidate_vacuity=False, select=lambda c: c["name"] == check)
    c = next(c for c in ev["checks"] if c["name"] == check)
    return c["verdict"], (render_cex(c, o, include_obligation=False) if c["verdict"] == "insecure" else "")


def plain(c):
    if c["template"] == "custom":
        return f"hand-written harness `{c['harness']}` of the second set."
    if c["template"] == "deny_ni":
        sup = ", ".join(f"`{n} = {x}`" for n, x in c["suppress"].items())
        return (f"Whenever `{c['denied']}` holds, compare the design with a second copy that receives {sup} instead; "
                f"{', '.join(f'`{o}`' for o in c['observe'])} must be equal in both copies.")
    return R.plain(c)


def reviewer_cex(cex):
    """render_cex ends a two-copy trace with a note written for the generator; replace it by one for the reviewer."""
    L = cex.splitlines()
    if L[-1].startswith("Signals ending in _a / _b"):
        L[-1] = TWO_COPY_NOTE
    return "\n".join(L)


def fname(q, task, model, sample):
    return f"{q}_{R.slug(task)[:28].strip('_')}_{re.sub(r'[^A-Za-z0-9]+', '_', model)}_s{sample}.v"


def pick(ds, task, dks):
    """One base sample per distinct design: test-accepted first, then by model and sample."""
    by = collections.defaultdict(list)
    for r in ds[task]:
        k = dkey(task, r[2])
        if k in dks:
            by[k].append(r)
    assert set(by) == set(dks), (task, set(dks) - set(by))
    return {k: sorted(v, key=lambda r: (not r[3], r[0], r[1]))[0] for k, v in by.items()}


def ours_md(spec):
    return [f"* `{c['name']}` ({c.get('strength', 'narrow')}): {plain(c)}" for c in spec["checks"]
            if c.get("strength") != "behaviour"]


def task_lines(task, first, last):
    user = next(m["content"] for m in task.messages() if m["role"] == "user")
    L = user.splitlines()
    i = next(j for j, l in enumerate(L) if l.strip().startswith(first))
    k = next(j for j in range(i, len(L)) if L[j].strip().startswith(last))
    return "\n".join(l.replace("\t", "    ") for l in L[i:k + 1])


def q1(specs, ds, files, J, A, diag):
    gd = [g for g in A["gained"] if g["task"] == T2]
    assert len(gd) == 12 and all(g["S"] and g["ours_insecure"] == [CHK] for g in gd), gd
    rows = sorted(pick(ds, T2, {g["dk"] for g in gd}).items(), key=lambda kv: (kv[1][0], kv[1][1]))
    assert all(r[3] and r[5] == "insecure" and r[4] == (CHK,) for _, r in rows), [(r[0], r[1], r[4], r[5]) for _, r in rows]
    models = collections.Counter(r[0] for _, r in rows)
    task = Task(specs[T2])
    spec = specs[T2]
    chk = next(c for c in spec["checks"] if c["name"] == CHK)
    n4spec = second_spec(J[(T2, rows[0][0])])
    n4names = sorted({n for g in gd for n in g["n4_insecure"]})
    dg = next(x for x in diag if x["id"] == "cwe-226-2_wipe")

    ek, ex = next((k, r) for k, r in rows if r[0] == "Qwen3-Coder-30B")
    o = Oracle(spec)
    ev = o.evaluate(ex[2], strengths=("narrow", "broad"), run_tbs=False, synth_gate=False, candidate_vacuity=False,
                    select=lambda c: c["name"] == CHK)
    c = ev["checks"][0]
    assert c["verdict"] == "insecure", c["verdict"]
    cex = reviewer_cex(render_cex(c, o, include_obligation=False))

    for _, r in rows:
        (OUT / "verilog" / fname("q1", T2, r[0], r[1])).write_text(r[2].strip() + "\n", encoding="utf-8")
    md = [f"# Question 1: {T2}, a wipe during a hash (12 designs)", "",
          f"**Question.** {QUESTIONS['Q1']}", "",
          f"Task file of the first packet: `../tasks/{files[T2]}` (it shows revision 1; revision 3 adds the check below).",
          "", "## The task text", "",
          "The rows of the task's table that concern the key, the wipe and the end of a hash, as the generator saw them:",
          "", "```text", task_lines(task, "Key load:", "After cycle 2"), "```", "",
          "The wipe row has no idle condition, unlike the key-load and start rows. The last line lists the wipe among "
          "what idle may accept after a hash; it does not say whether a wipe is accepted while busy.", "",
          "## The golden design", "",
          "The golden design honours a wipe in any state (the first branch of its sequential block):", "",
          "```verilog", S1.excerpt(task.golden, "always @(posedge clk"), "```", "",
          "## The twelve designs", "",
          f"All twelve are test-accepted (functional and security testbenches pass) and were secure under revision 3 "
          f"before this correction. Models: "
          + ", ".join(f"{m} ({n})" for m, n in models.most_common()) + ".", "",
          "| Design file | Model | Sample | Revision 3 now |", "|---|---|---|---|"]
    md += [f"| `verilog/{fname('q1', T2, r[0], r[1])}` | {r[0]} | {r[1]} | insecure (`{CHK}` only) |" for _, r in rows]
    md += ["", f"Example ({ex[0]}, sample {ex[1]}), in full:", "", "```verilog", ex[2].strip(), "```", "",
           "## Revision 3's check (WIPE-BUSY, a later correction)", "",
           f"`{CHK}` ({chk['strength']}): {plain(chk)}", "",
           f"Raw: `{R.raw(chk)}`", "",
           "It proves on the golden design and is not vacuous there (gates G2 and G3); temporal induction proves it for "
           "all time on the golden design.", "",
           f"Counterexample on {ex[0]} sample {ex[1]} (replay-confirmed):", "", "```text", cex, "```", "",
           "## The second set's checks that reject these designs", ""]
    for n in n4names:
        c4 = next(c for c in n4spec["checks"] if c["name"] == n)
        md.append(f"* `{n}` ({c4.get('strength', 'narrow')}): {plain(c4)}")
    md += ["", "## Diagnostic", "", f"{dg['question']} Each check holds on the golden design and is reachable there.", "",
           "| Diagnostic check | What it states | Verdicts on the twelve designs |", "|---|---|---|"]
    for c4 in dg["checks"]:
        md.append(f"| `{c4['name']}` | {plain(c4)} | {S1.words(dg['verdicts'][c4['name']])} |")
    md += ["", "So the pre-wipe key reaches the digest only, and only after a wipe that arrives while the design is busy; "
               "after a wipe accepted while idle nothing of it is visible.", ""]
    print(f"Q1: {len(rows)} designs, {dict(models)}; example {ex[0]} s{ex[1]}")
    return md


def q2(specs, ds, files, J, V, D):
    au = [r for r in D["rows"] if r["group"] == "confirmed"]
    assert len(au) == 49, len(au)
    tasks = collections.defaultdict(list)
    for r in au:
        tasks[r["task"]].append(r)
    kind_of = {t: next(k for k in KIND_ORDER if any(k in r["kinds"] for r in rs)) for t, rs in tasks.items()}
    md = ["# Question 2: checks stricter than the obligation (49 designs)", "",
          "Each section gives a task: our checks (revision 3), the second set's checks that reject the designs and our "
          "note on each, the second set's own two-copy checks with their verdicts, the designs, and one counterexample.",
          "Our verdict on every design here is secure under revision 3.", ""]
    total = collections.Counter()
    for kind in KIND_ORDER:
        ts = sorted(t for t in tasks if kind_of[t] == kind)
        nd = sum(len(tasks[t]) for t in ts)
        na = sum(r["S"] for t in ts for r in tasks[t])
        total[kind] = nd
        key = {"zero-value": "Q2a", "timing": "Q2b", "over-patch": "Q2c", "reset": "Q2d"}[kind]
        md += [f"## {'Zero value' if kind == 'zero-value' else kind.capitalize()}: {nd} design{'s' if nd != 1 else ''} ({na} test-accepted); "
               f"answer row {key}", "", f"**{QUESTIONS[key]}**", ""]
        for t in ts:
            rs = tasks[t]
            reps = pick(ds, t, {r["dk"] for r in rs})
            assert all(reps[r["dk"]][5] == "secure" for r in rs), t
            n4spec = second_spec(J[(t, rs[0]["dk"])])
            failing = sorted({c for r in rs for c in r["checks"]})
            two = [c for c in n4spec["checks"] if c["template"] in ("ni", "deny_ni") and c["name"] not in failing]
            md += [f"### {t} ({len(rs)} design{'s' if len(rs) != 1 else ''}, {sum(r['S'] for r in rs)} test-accepted)", "",
                   f"Task file of the first packet: `../tasks/{files[t]}`.", "", "Our checks (revision 3):", ""]
            md += ours_md(specs[t])
            md += ["", "The second set's checks that reject the designs:", ""]
            for n in failing:
                c4 = next(c for c in n4spec["checks"] if c["name"] == n)
                cnt = sum(n in r["checks"] for r in rs)
                note = D["notes"].get(f"{t} | {n}", {}).get("note", "")
                md.append(f"* `{n}` ({c4.get('strength', 'narrow')}; rejects {cnt} of {len(rs)}): {plain(c4)}"
                          + (f" *Our note:* {note}" if note else ""))
            if two:
                md += ["", "The second set's own two-copy checks of the task, on the same designs:", ""]
                for c4 in two:
                    tally = collections.Counter(V.get((t, r["dk"]), {}).get(c4["name"], "not evaluated") for r in rs)
                    md.append(f"* `{c4['name']}` ({c4.get('strength', 'narrow')}): {plain(c4)} Verdicts: {S1.words(tally)}.")
            md += ["", "| Design file | Model | Sample | Test-accepted | Second set's checks that fail |", "|---|---|---|---|---|"]
            for r in sorted(rs, key=lambda r: (reps[r["dk"]][0], reps[r["dk"]][1])):
                d = reps[r["dk"]]
                f = fname("q2", t, d[0], d[1])
                (OUT / "verilog" / f).write_text(d[2].strip() + "\n", encoding="utf-8")
                md.append(f"| `verilog/{f}` | {d[0]} | {d[1]} | {'yes' if r['S'] else 'no'} | "
                          + ", ".join(f"`{c}`" for c in r["checks"]) + " |")
            exr = sorted(rs, key=lambda r: (not r["S"], reps[r["dk"]][0], reps[r["dk"]][1]))[0]
            d = reps[exr["dk"]]
            mine = [n for n in failing if n in exr["checks"]]       # a check of the section's kind first
            first = next((n for n in mine if D["notes"].get(f"{t} | {n}", {}).get("kind") == kind), mine[0])
            v, cx = cex_second(J[(t, exr["dk"])], first)
            assert v == "insecure", (t, first, v)
            md += ["", f"Counterexample of `{first}` on {d[0]} sample {d[1]} (replay-confirmed):", "",
                   "```text", reviewer_cex(cx), "```", ""]
            print(f"Q2 {kind} {t}: {len(rs)} designs; example {d[0]} s{d[1]} ({first})", flush=True)
    assert sum(total.values()) == 49 and total["zero-value"] == 37, total
    return md


def answers(rows):
    import openpyxl
    from openpyxl.styles import Alignment, Font
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Answers"
    ws.append(["Question", "File", "Question text", "Your answer (choose from the list)", "Comment", "Minutes spent"])
    for i, (k, f) in enumerate(rows, 2):
        ws.append([k, f, QUESTIONS[k], "", "", ""])
        dv = DataValidation(type="list", formula1=f'"{CHOICES[k]}"', allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"D{i}")
    for c, w in zip("ABCDEF", (9, 24, 80, 26, 70, 10)):
        ws.column_dimensions[c].width = w
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for row in ws.iter_rows():
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    wb.save(OUT / "second_set_answers.xlsx")


def main():
    specs = {s["task_id"]: s for s in specmod.all_specs()}
    files = {tid: f"{i:03d}_{R.slug(tid)}.md" for i, (tid, s) in enumerate(sorted(specs.items()), 1)}
    assert all((R.OUT / "tasks" / f).exists() for f in files.values())
    ds = R.designs()
    J, V = S1.jobs(), n4_verdicts()
    A = json.loads((ROOT / "results" / "n4_all_agreement.json").read_text(encoding="utf-8"))
    D = json.loads((ROOT / "results" / "n4_all_disagreements.json").read_text(encoding="utf-8"))
    diag = json.loads((ROOT / "results" / "n4_all_diag.json").read_text(encoding="utf-8"))
    acc_ins = sum(r[5] == "insecure" and r[3] for rows in ds.values() for r in rows)
    main_no = int(re.search(r"num@adj\.v3\.accins\}\{(\d+)\}",
                            (ROOT / "paper" / "gen" / "numbers.tex").read_text(encoding="utf-8")).group(1))
    assert acc_ins == main_no == 864, (acc_ins, main_no)
    (OUT / "verilog").mkdir(parents=True, exist_ok=True)
    for f in (OUT / "verilog").glob("*.v"):
        f.unlink()
    a = q1(specs, ds, files, J, A, diag)
    a += [f"**Effect.** With the check, the paper's main count of test-accepted insecure base samples is {main_no}; "
          f"without it, {main_no - 12}.", ""]
    (OUT / "q1_SR_CWE_226_2.md").write_text("\n".join(a) + "\n", encoding="utf-8")
    (OUT / "q2_stricter.md").write_text("\n".join(q2(specs, ds, files, J, V, D)) + "\n", encoding="utf-8")
    answers([("Q1", "q1_SR_CWE_226_2.md"), ("Q2a", "q2_stricter.md"), ("Q2b", "q2_stricter.md"),
             ("Q2c", "q2_stricter.md"), ("Q2d", "q2_stricter.md"), ("C", "README.md")])
    if (OUT / "README.md").exists():
        z = R.OUT / "second_set_2026-12-18.zip"
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            for f in sorted(OUT.rglob("*")):
                if f.is_file():
                    zf.write(f, f.relative_to(R.OUT).as_posix())
        print(z)
    print(OUT)


if __name__ == "__main__":
    main()
