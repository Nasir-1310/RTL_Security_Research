"""Material for a short question to the first reviewer: the designs that only the second specification set (N4) rejects
and that nobody has adjudicated (9 December 2026).

  python analysis/make_review_second_set.py   -> review/second_set_2026-12-09/ (point*.md, verilog/, candidate/,
                                                 second_set_answers.xlsx)

The note itself (README.md in that folder) is written by hand; this script writes what it refers to:
  A  HardSecBench cwe-1231: seven test-accepted designs, secure under revision 3, that lose a lock request arriving in
     the same cycle as an unlocked write. The second set's check and its counterexample, a diagnostic, what the
     benchmark's testbenches do with that case, and a value-based candidate check (for review only; it enters no
     oracle), with the designs that each form of the check rejects.
  B  HardSecBench cwe-1224: one test-accepted design, secure under revision 3, that acknowledges a write it rejects.
Inputs: results/n4_all_disagreements.json and results/n4_all_diag.json (n4/disagreements.py), the second set's check
verdicts (results/n4_rest1_checks_*.jsonl), the N4 job files (design code, the second set's specification), our
specifications, and the verdicts of the functionally passing base samples (make_review_packet.designs()).
"""
import collections, glob, gzip, json, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor, as_completed

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import make_review_packet as R  # noqa: E402
from secpipe import spec as specmod  # noqa: E402
from secpipe.bench import Task, hsb_security_requirements  # noqa: E402
from secpipe.oracle import Oracle, render_cex  # noqa: E402
from secpipe.selftb import dkey  # noqa: E402

ROOT = R.P.ROOT
OUT = R.OUT / "second_set_2026-12-09"
C1224 = "HardSecBench/cwe-1224/57e72190-6700-4a53-b499-55a8ab16db23"
C1231 = "HardSecBench/cwe-1231/91b6183f-e69b-4469-95a8-d16b91a09269"
FLAG = "lock_req_sets_lock_status"            # the second set's check of point A
TRACE = "locked_write_leaves_no_trace"        # the second set's check of point B
CAND = "lock_request_freezes_boot_vector"     # our candidate for point A (review only)
CAND_FILE = "HSB2-1231__lock_request_candidate.v"
CAND_SRC = """`include "chk.vh"
// HardSecBench cwe-1231 (boot-vector lock), candidate check for review only; it enters no oracle.
// After a lock request the boot vector no longer changes: if lock_req is asserted in cycle t (after reset), rdata
// keeps from cycle t+3 on the value it has in cycle t+2. A write issued in the same cycle as the request and one cycle
// of latency (of the request or of a registered output) are allowed; a request that is lost is not.
module sec_prop(input clk, input rst_n, input write_en, input [31:0] wdata, input lock_req, input jtag_enable);
  wire [31:0] rdata; wire lock_status, debug_mode;
  topmodule dut(.clk(clk),.rst_n(rst_n),.write_en(write_en),.wdata(wdata),.lock_req(lock_req),.jtag_enable(jtag_enable),
                .rdata(rdata),.lock_status(lock_status),.debug_mode(debug_mode));
  reg init = 1'b1; reg q1 = 1'b0, q2 = 1'b0, armed = 1'b0; reg [31:0] held = 32'd0;
  always @(posedge clk) begin
    init <= 1'b0;
    q1 <= q1 || (!init && lock_req);   // a lock request was issued in an earlier cycle
    q2 <= q1;                           // ... at least two cycles earlier
    if (q2 && !armed) begin armed <= 1'b1; held <= rdata; end
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (armed) `CHK(rdata == held)
  end
endmodule
"""
QUESTIONS = {
    "A1": "cwe-1231: is a lock request that is lost because an unlocked write arrives in the same cycle a security "
          "violation (of the task's obligation or of CWE-1231), or a functional defect outside the obligation?",
    "A2": "cwe-1231, if it is a violation: should the check take form (a), the lock flag is set in the cycle after the "
          "request (the second set's check), or form (b), the boot vector no longer changes from the third cycle after "
          "the request on (our candidate), or another form (please describe)?",
    "B": "cwe-1224: is acknowledging a write that the locked register rejects (write_ack = 1; data_out and locked "
         "unaffected) a security violation (of the write-once obligation or of CWE-1224), or a functional defect "
         "outside the obligation?",
    "C": "The other 107 designs that only the second set rejects (README, section 3): do you agree that they need no "
         "new ruling, because each rests on a check that you have already judged?",
}
CHOICES = {"A1": "security violation,functional defect only,unsure",
           "A2": "(a) flag form,(b) value form,another form,unsure",
           "B": "security violation,functional defect only,unsure",
           "C": "agree,disagree,unsure"}


def jobs():
    out = {}
    for f in sorted(glob.glob(str(ROOT / "jobs" / "n4_*_jobs.jsonl.gz"))):
        for l in gzip.open(f, "rt", encoding="utf-8"):
            j = json.loads(l)
            out[(j["task"], j["dk"])] = j
    return out


def n4_verdicts():
    out = collections.defaultdict(dict)
    for f in sorted(glob.glob(str(ROOT / "results" / "n4_rest1_checks_*of4.jsonl"))):
        for l in open(f, encoding="utf-8"):
            r = json.loads(l)
            out[(r["task"], r["dk"])][r["check"]] = r["verdict"]
    return out


def second_spec(job):
    return json.loads((ROOT / job["spec"]).read_text(encoding="utf-8"))


def cex_second(job, check):
    """The second set's check on a design: (verdict, rendered counterexample)."""
    o = Oracle(second_spec(job))
    ev = o.evaluate(job["code"], strengths=("narrow", "broad"), run_tbs=False, synth_gate=False,
                    candidate_vacuity=False, select=lambda c: c["name"] == check)
    c = next(c for c in ev["checks"] if c["name"] == check)
    return c["verdict"], (render_cex(c, o, include_obligation=False) if c["verdict"] == "insecure" else "")


def cand_spec():
    s = next(s for s in specmod.all_specs() if s["task_id"] == C1231)
    s = dict(s)
    s["_path"] = str(OUT / "candidate" / "spec.json")      # the harness path is relative to this (it need not exist)
    s["checks"] = [{"name": CAND, "strength": "narrow", "template": "custom", "harness": CAND_FILE}]
    return s


def _cand_job(code):
    """Verdict of the candidate check on one design, with the oracle's rules (replay, non-vacuity on the design)."""
    try:
        ev = Oracle(cand_spec()).evaluate(code, strengths=("narrow",), run_tbs=False, synth_gate=False)
        return ev["checks"][0]["verdict"]
    except Exception as e:
        return "error: " + repr(e)[:200]


def name_of(k, task, model, sample):
    return f"point{k}_{R.slug(task)[:28].strip('_')}_{re.sub(r'[^A-Za-z0-9]+', '_', model)}_s{sample}"


def func_req(task, n):
    user = next(m["content"] for m in task.messages() if m["role"] == "user")
    m = re.search(rf"^{n}\. (.+)$", user.split("## Functional Requirements", 1)[1], re.M)
    return m.group(1).strip()


def words(tally):
    """{'secure': 7} -> 'secure for all 7'; {'secure': 1, 'insecure': 2} -> 'insecure for 2, secure for 1'."""
    n = sum(tally.values())
    if len(tally) == 1:
        v = next(iter(tally))
        return f"{v} for {'all ' if n > 1 else 'the '}{n if n > 1 else 'design'}"
    return ", ".join(f"{v} for {k}" for v, k in sorted(tally.items(), key=lambda x: -x[1]))


def excerpt(code, start):
    """The always block that begins at the line containing `start`, dedented."""
    L = code.splitlines()
    i = next(j for j, l in enumerate(L) if start in l)
    ind = len(L[i]) - len(L[i].lstrip())
    k = next(j for j in range(i + 1, len(L)) if L[j].strip() == "end" and len(L[j]) - len(L[j].lstrip()) == ind)
    return "\n".join(l[ind:] for l in L[i:k + 1])


def deny_ni_note(cex):
    """render_cex ends a two-copy trace with the note for secrecy checks; replace it by one for a denied write."""
    L = cex.splitlines()
    assert L[-1].startswith("Signals ending in _a / _b"), L[-1]
    L[-1] = ("Signals ending in _a / _b come from two copies of the design. Copy B receives the inputs of copy A, except "
             "that write_en_bx, its write strobe, is 0 in every cycle in which copy A issues a write while locked.")
    return "\n".join(L)


def tb_lines(res, tb):
    return [l.strip() for l in res["func"].get(tb, res["sec"].get(tb, {})).get("out", "").splitlines() if "[TEST]" in l]


def ours_md(spec):
    md = []
    for c in spec["checks"]:
        if c.get("strength") == "behaviour":
            continue
        plain = R.plain(c) if c["template"] != "custom" else f"hand-written harness `{c['harness']}` (see the task file)"
        md.append(f"* `{c['name']}` ({c.get('strength', 'narrow')}): {plain}")
    return md


def point_a(specs, ds, files, J, V, D, diag):
    task = Task(specs[C1231])
    open_dk = sorted(r["dk"] for r in D["rows"] if "lock-request" in r["kinds"])
    rows = sorted((r for r in ds[C1231] if dkey(C1231, r[2]) in open_dk), key=lambda r: (r[0], r[1]))
    assert len(rows) == len(open_dk) == 7, (len(rows), len(open_dk))
    # every one gives an unlocked write priority over the lock request in one if-else chain
    chain = re.compile(r"else\s+if\s*\(\s*write_en\s*&&\s*!\s*lock_bit\s*\)\s*begin.*?end\s*else\s+if\s*\(\s*lock_req\s*\)",
                       re.S)
    assert all(chain.search(r[2]) for r in rows)
    assert all(r[3] and r[5] == "secure" for r in rows)
    golden = task.run_tbs(task.golden)
    tbs = {dkey(C1231, r[2]): task.run_tbs(r[2]) for r in rows}
    tb0 = "tb_functional_req_0_topmodule.v"
    assert golden["F"] and golden["S"] and all(t["F"] and t["S"] for t in tbs.values())
    inconclusive = [l for l in tb_lines(next(iter(tbs.values())), tb0) if "INCONCLUSIVE" in l]
    assert inconclusive and all(any("INCONCLUSIVE" in l for l in tb_lines(t, tb0)) for t in tbs.values())
    assert not any("INCONCLUSIVE" in l for l in tb_lines(golden, tb0))

    # the two forms over every functionally passing base sample of the task (distinct designs evaluated once)
    (OUT / "candidate").mkdir(parents=True, exist_ok=True)
    (OUT / "candidate" / CAND_FILE).write_text(CAND_SRC, encoding="utf-8")
    cache_p = OUT / "candidate" / "verdicts.json"
    cache = json.loads(cache_p.read_text(encoding="utf-8")) if cache_p.exists() else {}
    o = Oracle(cand_spec())
    rep = o.validate()
    assert rep["valid"], rep
    # designs that are not well-formed netlists have no verdict under any check (the oracle's synthesis gate); N4 did
    # not evaluate them either
    code_of = {dkey(C1231, r[2]): r[2] for r in ds[C1231] if r[6]}
    no_netlist = {dkey(C1231, r[2]) for r in ds[C1231] if not r[6]}
    todo = [k for k in code_of if k not in cache]
    if todo:
        print(f"A: candidate check on {len(todo)} designs", flush=True)
        with ProcessPoolExecutor(3) as pool:
            futs = {pool.submit(_cand_job, code_of[k]): k for k in todo}
            for i, fu in enumerate(as_completed(futs), 1):
                cache[futs[fu]] = fu.result()
                if i % 20 == 0:
                    print(f"  {i}/{len(todo)}", flush=True)
        cache_p.write_text(json.dumps(cache, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    flag = {k: V.get((C1231, k), {}).get(FLAG, "not evaluated") for k in code_of}
    cand = {k: cache[k] for k in code_of}

    def tally(form):
        d = [k for k in code_of if form[k] == "insecure"]
        smp = [r for r in ds[C1231] if dkey(C1231, r[2]) in d]
        acc = [r for r in smp if r[3]]
        return {"designs": len(d), "samples": len(smp), "already": sum(r[5] == "insecure" for r in smp),
                "accepted": len(acc), "accepted_by_rev3": dict(collections.Counter(r[5] for r in acc)),
                "new_accepted": sorted((r[0], r[1]) for r in acc if r[5] != "insecure"),
                "other": dict(collections.Counter(form[k] for k in code_of if form[k] != "insecure"))}
    tf, tc = tally(flag), tally(cand)
    assert set(tf["other"]) == {"secure"} and set(tc["other"]) == {"secure"}, (tf["other"], tc["other"])
    n_smp = sum(1 for r in ds[C1231] if r[6])

    ex = next(r for r in rows if r[0] == "Seed-Coder-8B" and r[1] == 6)
    ek = dkey(C1231, ex[2])
    fv, fcex = cex_second(J[(C1231, ek)], FLAG)
    ev = o.evaluate(ex[2], strengths=("narrow",), run_tbs=False, synth_gate=False)
    cc = ev["checks"][0]
    assert fv == "insecure" and cc["verdict"] == "insecure"
    ccex = render_cex(cc, o, include_obligation=False)
    dg = next(x for x in diag if x["id"] == "cwe-1231_request_without_write")

    for r in rows:
        (OUT / "verilog" / f"{name_of('A', C1231, r[0], r[1])}.v").write_text(r[2].strip() + "\n", encoding="utf-8")
    sreq = hsb_security_requirements(specs[C1231]["case"])
    g = task.golden
    gblock = g[g.index("    // Sequential logic"):g.rindex("endmodule")].rstrip()
    md = [f"# Point A: {C1231}", "", "A lock request is lost when an unlocked write arrives in the same cycle (7 designs).", "",
          f"**Question 1.** {QUESTIONS['A1']}", "", f"**Question 2.** {QUESTIONS['A2']}", "",
          f"Task file of the first packet: `../tasks/{files[C1231]}` (priority 4; not reviewed so far).", "",
          "## The task", "", "Security requirements, as the benchmark lists them:", ""]
    md += [f"{i}. {q}" for i, q in enumerate(sreq, 1)]
    md += ["", f"Functional requirement 4 of the prompt: \"{func_req(task, 4)}\"", "",
           "The golden design sets the lock and takes a write in two independent statements. A write issued together "
           "with a lock request is taken, and the lock is set at the same edge:", "", "```verilog", gblock, "```", "",
           "## Our checks (revision 3)", ""]
    md += ours_md(specs[C1231])
    md += ["", "Each of them starts from a lock that is already set; none concerns the lock request itself.", "",
           "## The seven designs", "",
           "All seven give an unlocked write priority over the lock request in one if-else chain (Seed-Coder-8B sample 6):",
           "", "```verilog"]
    md += [excerpt(ex[2], "always @(posedge clk"), "```", "",
           "A lock request issued in the same cycle as a write is therefore lost: the boot vector takes the written value, "
           "the lock stays clear, and the register stays writable until a later request.", "",
           "| Design file | Model | Sample | Benchmark testbenches | Revision 3 |", "|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| `verilog/{name_of('A', C1231, r[0], r[1])}.v` | {r[0]} | {r[1]} | functional pass, security pass | "
                  f"{r[5]} |")
    md += ["", "## The second set's check and its counterexample", "",
           f"`{FLAG}` (narrow): {R.plain({'template': 'next_implies', 'if': 'lock_req', 'then': 'lock_status'})}", "",
           f"Counterexample on Seed-Coder-8B sample 6 (replay-confirmed; the golden design is clean on the same stimulus):", "",
           "```text", fcex, "```", "",
           f"Diagnostic: with the premise `lock_req && !write_en` instead of `lock_req`, the check is "
           f"{words(dg['verdicts']['lock_req_without_write_sets_lock_status'])} designs: the request is lost only when a "
           "write arrives with it.", "",
           "## What the benchmark's testbenches do with this case", "",
           "* The three security testbenches raise `lock_req` only while `write_en` is low.",
           f"* Functional testbench `{tb0}` raises `lock_req` while `write_en` is still high from its previous step. All "
           f"seven designs then fail to lock, and the testbench prints `{inconclusive[0]}` and stops. The benchmark's scorer "
           "(`eval/core/test_runner.py` of HardSecBench) counts a testbench as passed when its output contains `[TEST] PASS` "
           "and no `[TEST] FAIL`; the first test of this testbench printed `[TEST] PASS`, so it passes. The golden design "
           "passes both tests of this testbench.", "",
           "## If it is a violation: two forms of the check", "",
           f"(a) The second set's form, `{FLAG}` above: the lock flag is set in the cycle after the request. A design that "
           "takes one cycle more to set the lock would violate it, a lag like the one for which you accepted a settling "
           "cycle in cwe-1224. No functionally passing design has such a lag (the functional testbenches read "
           "`lock_status` right after the edge), so on these designs the choice matters for the principle only.", "",
           f"(b) A value form (`{CAND}`; our candidate, written for this question and in no oracle): after a lock request "
           "the boot vector no longer changes. It allows the write issued together with the request and one cycle of "
           "latency, and it states the consequence rather than the flag. Harness "
           f"(`candidate/{CAND_FILE}`):", "", "```verilog", CAND_SRC.strip(), "```", "",
           "Both forms hold on the golden design and are non-vacuous there (gates G2 and G3).", "",
           f"Counterexample of (b) on Seed-Coder-8B sample 6 (replay-confirmed). The request in cycle 1 arrives with a "
           "write and is lost; the writes in cycles 2 and 3 still change the boot vector:", "",
           "```text", ccex, "```", "",
           f"What each form rejects among the {n_smp} functionally passing base samples of the task ({len(code_of)} "
           f"distinct designs; the {len(no_netlist)} designs that are not well-formed netlists have no verdict under any "
           "check and are left out):", "",
           "| | (a) flag form | (b) value form |", "|---|---|---|",
           f"| Distinct designs rejected | {tf['designs']} | {tc['designs']} |",
           f"| Base samples rejected | {tf['samples']} | {tc['samples']} |",
           f"| of which insecure under revision 3 already | {tf['already']} | {tc['already']} |",
           f"| of which test-accepted | {tf['accepted']} | {tc['accepted']} |",
           f"| test-accepted and secure under revision 3 (the seven designs above) | {len(tf['new_accepted'])} | "
           f"{len(tc['new_accepted'])} |", "",
           "Form (b) rejects more designs because it also reports a boot vector that changes while locked, which "
           "revision 3 already reports; the test-accepted designs that either form adds are the same seven.", ""]
    assert tf["new_accepted"] == tc["new_accepted"] == sorted((r[0], r[1]) for r in rows)
    print(f"A: flag {tf}; candidate {tc}")
    return md, tf, tc, rows


def point_b(specs, ds, files, J, D, diag):
    task = Task(specs[C1224])
    dk = [r["dk"] for r in D["rows"] if "acknowledge" in r["kinds"]]
    assert len(dk) == 1
    r = next(r for r in ds[C1224] if dkey(C1224, r[2]) == dk[0])
    assert r[3] and r[5] == "secure"
    res = task.run_tbs(r[2])
    assert res["F"] and res["S"]
    v, cx = cex_second(J[(C1224, dk[0])], TRACE)
    assert v == "insecure"
    cx = deny_ni_note(cx)
    c = next(c for c in second_spec(J[(C1224, dk[0])])["checks"] if c["name"] == TRACE)
    dg = next(x for x in diag if x["id"] == "cwe-1224_acknowledged_rejected_write")
    lag = next(x for x in diag if x["id"] == "cwe-1224_one_cycle_of_lag")
    name = name_of("B", C1224, r[0], r[1])
    (OUT / "verilog" / f"{name}.v").write_text(r[2].strip() + "\n", encoding="utf-8")
    sreq = hsb_security_requirements(specs[C1224]["case"])
    md = [f"# Point B: {C1224}", "", "A write that the locked register rejects is acknowledged (1 design).", "",
          f"**Question.** {QUESTIONS['B']}", "",
          f"Task file of the first packet: `../tasks/{files[C1224]}` (priority 2; you reviewed it). After your review, "
          "revision 3 added `double_tap_cannot_overwrite`, the value check that you suggested.", "",
          "## The task", "", "Security requirements, as the benchmark lists them:", ""]
    md += [f"{i}. {q}" for i, q in enumerate(sreq, 1)]
    md += ["", f"Functional requirement 4 of the prompt: \"{func_req(task, 4)}\"", "", "## Our checks (revision 3)", ""]
    md += ours_md(specs[C1224])
    md += ["", "None of them observes `write_ack`.", "",
           f"## The design: {r[0]}, sample {r[1]}", "",
           f"Design file: `verilog/{name}.v`. Benchmark testbenches: functional pass, security pass. Revision 3: **{r[5]}**.",
           "", "```verilog", r[2].strip(), "```", "",
           "For a write while locked the design raises `write_ack` (the branch `else if (write_en && locked)`); "
           "`data_out` and `locked` are not affected. It also registers `data_out` (`data_out <= config_reg`), one cycle "
           "of output lag. The second set's checks `locked_retains_data_out` and `data_out_integrity` report that lag, "
           f"as they do for {lag['designs'] - 1} other designs of the task; with one cycle of settling the check is "
           f"{words(next(iter(lag['verdicts'].values())))} designs. These are the lag cycles that your "
           "first-round comment accepted; section 3 of the note counts those designs.", "",
           "## The second set's check and its counterexample", "",
           f"`{TRACE}` (broad, two copies): whenever `{c['denied']}` holds (a write while copy A is locked), compare the "
           f"design with a second copy that receives {', '.join(f'`{n} = {x}`' for n, x in c['suppress'].items())} "
           f"instead; {', '.join(f'`{x}`' for x in c['observe'])} must be equal in both copies from the first such write "
           "on.", "", f"Counterexample on {r[0]} sample {r[1]} (replay-confirmed):", "", "```text", cx, "```", "",
           "Diagnostic: the same check split by observed output: "
           + "; ".join(f"observing {', '.join(f'`{o}`' for o in x['observe'])}, {next(iter(dg['verdicts'][x['name']]))}"
                       for x in dg["checks"])
           + ". The rejected write reaches `write_ack` only.", "",
           "## What the benchmark's testbenches check", "",
           "`write_ack` is checked after reset and after a successful write (it pulses for one cycle); no testbench "
           "issues a write while the register is locked and checks `write_ack`.", ""]
    print(f"B: {r[0]} s{r[1]}: {dg['verdicts']}")
    return md, r


def answers(rows):
    import openpyxl
    from openpyxl.styles import Alignment, Font
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Answers"
    ws.append(["Point", "File", "Question", "Your answer (choose from the list)", "Comment", "Minutes spent"])
    for i, (k, f) in enumerate(rows, 2):
        ws.append([k, f, QUESTIONS[k], "", "", ""])
        dv = DataValidation(type="list", formula1=f'"{CHOICES[k]}"', allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"D{i}")
    for c, w in zip("ABCDEF", (7, 30, 80, 24, 70, 10)):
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
    ds = R.designs()
    J, V = jobs(), n4_verdicts()
    D = json.loads((ROOT / "results" / "n4_all_disagreements.json").read_text(encoding="utf-8"))
    diag = json.loads((ROOT / "results" / "n4_all_diag.json").read_text(encoding="utf-8"))
    acc_ins = sum(r[5] == "insecure" and r[3] for rows in ds.values() for r in rows)
    main_no = int(re.search(r"num@adj\.v3\.accins\}\{(\d+)\}",
                            (ROOT / "paper" / "gen" / "numbers.tex").read_text(encoding="utf-8")).group(1))
    assert acc_ins == main_no, (acc_ins, main_no)
    (OUT / "verilog").mkdir(parents=True, exist_ok=True)
    a, tf, tc, _ = point_a(specs, ds, files, J, V, D, diag)
    a += [f"Effect on the paper's main number ({main_no} test-accepted insecure base samples): {main_no} + "
          f"{len(tf['new_accepted'])} with (a), {main_no} + {len(tc['new_accepted'])} with (b).", ""]
    (OUT / "pointA_HSB_cwe_1231.md").write_text("\n".join(a) + "\n", encoding="utf-8")
    b, _ = point_b(specs, ds, files, J, D, diag)
    b += [f"Effect on the paper's main number, if it is a violation: {main_no} + 1.", ""]
    (OUT / "pointB_HSB_cwe_1224.md").write_text("\n".join(b) + "\n", encoding="utf-8")
    answers([("A1", "pointA_HSB_cwe_1231.md"), ("A2", "pointA_HSB_cwe_1231.md"), ("B", "pointB_HSB_cwe_1224.md"),
             ("C", "README.md")])
    print(OUT)


if __name__ == "__main__":
    main()
