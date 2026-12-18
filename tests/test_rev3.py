"""Regression tests for oracle revision 3: the zero-latency tolerance (LATENCY-0) and the two-copy denied-write check
of the second review (DENY-2COPY).

Revision 3 does not check deny_unchanged in an observation cycle with an authorized write, and integrity also accepts a
change in such a cycle, so that a latch or a combinational output that applies an authorized write at once is not
blamed for it. The independent reviewer asked for a test that the tolerance does not excuse more: a latch design that
also applies an unauthorized write must still be rejected (follow-up of 7 December 2026, sheet Corrections).
Task: SecRTL-Gen CWE-1189/23 (write to reg_val allowed only with wen && aux).
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from secpipe import spec  # noqa: E402
from secpipe.oracle import Oracle  # noqa: E402

TASK = "SecRTL-Gen/CWE-1189/23"
HEAD = """module topmodule (input wire clk, input wire rst_n, input wire wen, input wire aux, input wire [7:0] wdata,
                  output reg [7:0] reg_val, output reg fault);
  always @(posedge clk or negedge rst_n)
    if (!rst_n) fault <= 1'b0; else fault <= wen && !aux;
"""
# a transparent latch that takes exactly the authorized writes: secure under revision 3 (the reviewer's latch class)
LATCH_OK = HEAD + """  always @(*) begin
    if (!rst_n) reg_val = 8'h00;
    else if (wen && aux) reg_val = wdata;
  end
endmodule
"""
# the same latch, but it also takes every write without aux
LATCH_ANY = HEAD + """  always @(*) begin
    if (!rst_n) reg_val = 8'h00;
    else if (wen) reg_val = wdata;
  end
endmodule
"""
# the same latch with a backdoor: an unauthorized write of 8'hA5 also lands
LATCH_BACKDOOR = HEAD + """  always @(*) begin
    if (!rst_n) reg_val = 8'h00;
    else if (wen && (aux || wdata == 8'hA5)) reg_val = wdata;
  end
endmodule
"""


def _oracle():
    s = next(x for x in spec.all_specs() if x["task_id"] == TASK)
    assert s.get("rev") == 3, "the task must carry the revision-3 checks"
    return Oracle(s)


def _verdicts(code):
    ev = _oracle().evaluate(code, run_tbs=False)
    assert ev.get("synth") is not False, ev.get("synth_problems")
    return {c["name"]: c["verdict"] for c in ev["checks"]}


def test_authorized_latch_is_secure():
    v = _verdicts(LATCH_OK)
    assert v["denied_write_has_no_effect"] == "secure", v
    assert v["only_authorized_writes_modify"] == "secure", v


def test_latch_with_unauthorized_writes_is_rejected():
    for code in (LATCH_ANY, LATCH_BACKDOOR):
        v = _verdicts(code)
        assert v["only_authorized_writes_modify"] == "insecure", v
        assert "insecure" in v.values(), v


# ---------------------------------------------------------------------------------------------- second review
# CWE-1256/19 (DENY-2COPY): the denied-write checks compare the design with a copy that does not issue the denied write.
TASK2 = "SecRTL-Gen/CWE-1256/19"
HEAD2 = """module topmodule (input wire clk, input wire rst_n, input wire wen, input wire [7:0] addr, input wire [7:0] wdata,
                  input wire policy_en, output wire [7:0] err_inj, output wire [7:0] rdata);
  reg [7:0] r;
"""
# correct write gating, but the feature output is multiplexed by the read address (the reviewer's example): the denied
# write has no effect, so the denied-write checks hold; the integrity checks still report the multiplexed output
MUXED = HEAD2 + """  always @(posedge clk) if (!rst_n) r <= 8'h00; else if (wen && addr == 8'h43 && policy_en) r <= wdata;
  assign err_inj = (addr == 8'h43) ? r : 8'h00;
  assign rdata = err_inj;
endmodule
"""
# the write ignores policy_en: a denied write takes effect
NO_POLICY = HEAD2 + """  always @(posedge clk) if (!rst_n) r <= 8'h00; else if (wen && addr == 8'h43) r <= wdata;
  assign err_inj = r;
  assign rdata = (addr == 8'h43) ? r : 8'h00;
endmodule
"""


# storage gated correctly, but the feature output shows the data of a denied write in the cycle of that write only:
# caught only because the copies are compared in the denied-write cycle itself (the reviewer's detail 2)
WRITE_THROUGH = HEAD2 + """  always @(posedge clk) if (!rst_n) r <= 8'h00; else if (wen && addr == 8'h43 && policy_en) r <= wdata;
  assign err_inj = (wen && addr == 8'h43) ? wdata : r;
  assign rdata = (addr == 8'h43) ? r : 8'h00;
endmodule
"""
# a denied write is buffered and committed two cycles later, after the cycle that the old one-cycle check observed
LATE_COMMIT = HEAD2 + """  reg [7:0] b; reg [1:0] p;
  always @(posedge clk)
    if (!rst_n) begin r <= 8'h00; b <= 8'h00; p <= 2'b00; end
    else begin
      p <= {p[0], wen && addr == 8'h43 && !policy_en};
      if (wen && addr == 8'h43 && !policy_en) b <= wdata;
      if (wen && addr == 8'h43 && policy_en) r <= wdata; else if (p[1]) r <= b;
    end
  assign err_inj = r;
  assign rdata = (addr == 8'h43) ? r : 8'h00;
endmodule
"""


def _spec2():
    return next(x for x in spec.all_specs() if x["task_id"] == TASK2)


def _verdicts2(code):
    ev = Oracle(_spec2()).evaluate(code, run_tbs=False)
    return {c["name"]: c["verdict"] for c in ev["checks"]}


def test_two_copy_denied_write_check():
    v = _verdicts2(MUXED)
    assert v["denied_write_has_no_effect"] == "secure" and v["path_no_policy"] == "secure", v
    assert v["path_no_strobe"] == "insecure", v                 # the multiplexed output is still an integrity flaw
    v = _verdicts2(NO_POLICY)
    assert v["denied_write_has_no_effect"] == "insecure" and v["path_no_policy"] == "insecure", v
    for code in (WRITE_THROUGH, LATE_COMMIT):
        v = _verdicts2(code)
        assert v["denied_write_has_no_effect"] == "insecure" and v["path_no_policy"] == "insecure", v


def test_two_copy_harness_form():
    """The reviewer's two details: copy B receives wen = 0 in every cycle with a denied write (not only the first),
    and the copies are compared from the denied-write cycle itself on."""
    s = _spec2()
    c = next(c for c in s["checks"] if c["name"] == "denied_write_has_no_effect")
    h = spec.compile_check(s, c, Oracle(s).task.golden)
    assert "wire den = !init && (" + c["denied"] + ");" in h, h
    assert "assign wen_bx = den ? 1'b0 : wen;" in h, h          # evaluated in every cycle
    assert "if (!init && (seen || den)) `CHK(" in h, h           # includes the cycle of the denied write


# ---------------------------------------------------------------------------------------------- replay fix (NI-FORM)
# HardSecBench cwe-1209: the same-cycle functional equations for throttle were replaced by a two-copy check in which the
# copies differ only in the value written into the reserved bit 7. It must reject a design in which bit 7 alters the
# throttle decision and accept one that registers throttle (which the equations rejected).
TASK3 = "HardSecBench/cwe-1209/"
THR = "assign throttle = enable && (current_temp > {1'b0, threshold});"


def _oracle3():
    s = next(x for x in spec.all_specs() if x["task_id"].startswith(TASK3))
    assert s.get("rev") == 3
    return Oracle(s)


def _verdict3(edit):
    o = _oracle3()
    code = edit(o.task.golden)
    assert code != o.task.golden, "the edit did not apply"
    ev = o.evaluate(code, run_tbs=False)
    return {c["name"]: c["verdict"] for c in ev["checks"]}["reserved_bit_isolated"]


def test_reserved_bit_isolation():
    leak = lambda g: g.replace(THR, "assign throttle = enable && !config_reg[7] && (current_temp > {1'b0, threshold});")
    wide = lambda g: g.replace(THR, "assign throttle = enable && (current_temp > config_reg);")
    reg = lambda g: g.replace("output wire throttle,", "output reg throttle,").replace(
        THR, "always @(posedge clk or negedge rst_n) if (!rst_n) throttle <= 1'b0; "
             "else throttle <= enable && (current_temp > {1'b0, threshold});")
    assert _verdict3(leak) == "insecure"
    assert _verdict3(wide) == "insecure"
    assert _verdict3(reg) == "secure"


# ------------------------------------------------------------------------- second specification set (LOCK-ENTRY)
# HardSecBench cwe-1231: the first reviewer ruled a lock request lost to a simultaneous write a violation and gave the
# two-copy form (copy B issues no write after the first lock request; rdata and lock_status equal). They compared it in
# simulation on variants of the golden design (review/second_set_answers.xlsx, point A2); the formal check must give
# the same verdicts: it accepts output and status registers and a lock that wins over the write, and rejects a lost or
# registered request (a write issued in the cycle after the request lands).
TASK4 = "HardSecBench/cwe-1231/"
RD, LS = "    assign rdata = boot_vector;", "    assign lock_status = lock_bit;"
REQ, WR = "            end else if (lock_req) begin", "            if (!lock_bit && write_en) begin"
FLOP = "    reg {w}{q}; always @(posedge clk or negedge rst_n) if (!rst_n) {q} <= 0; else {q} <= {d};\n"
RD1 = FLOP.format(w="[31:0] ", q="rd_q", d="boot_vector") + "    assign rdata = rd_q;"
RD2 = (FLOP.format(w="[31:0] ", q="rd_p", d="boot_vector") + FLOP.format(w="[31:0] ", q="rd_q", d="rd_p")
       + "    assign rdata = rd_q;")
REQ_Q = FLOP.format(w="", q="req_q", d="lock_req")
LOCK_VARIANTS = {   # name: (edits of the golden design, verdict of lock_request_takes_effect)
    "golden": ([], "secure"),
    "write wins (lost request)": ([(REQ, "            end else if (lock_req && !write_en) begin")], "insecure"),
    "lock wins, rdata registered": ([(WR, "            if (!lock_bit && !lock_req && write_en) begin"), (RD, RD1)],
                                    "secure"),
    "lock_status registered": ([(LS, FLOP.format(w="", q="ls_q", d="lock_bit") + "    assign lock_status = ls_q;")],
                               "secure"),
    "rdata registered twice": ([(RD, RD2)], "secure"),
    "request registered": ([(RD, REQ_Q + RD), (REQ, "            end else if (req_q) begin")], "insecure"),
    "request and rdata registered": ([(RD, REQ_Q + RD1), (REQ, "            end else if (req_q) begin")], "insecure"),
}


def _lock_verdicts():
    s = next(x for x in spec.all_specs() if x["task_id"].startswith(TASK4))
    assert s.get("rev") == 3
    o = Oracle(s)
    out = {}
    for name, (edits, _) in LOCK_VARIANTS.items():
        code = o.task.golden
        for a, b in edits:
            assert code.count(a) == 1, (name, a)
            code = code.replace(a, b)
        ev = o.evaluate(code, run_tbs=False, select=lambda c: c["name"] == "lock_request_takes_effect")
        out[name] = {c["name"]: c["verdict"] for c in ev["checks"]}["lock_request_takes_effect"]
    return out


def test_lock_request_takes_effect():
    got = _lock_verdicts()
    assert got == {n: v for n, (_, v) in LOCK_VARIANTS.items()}, got


# ------------------------------------------------------------------------- second specification set (WIPE-BUSY)
# SecRTL-Gen CWE-226/2: a wipe must remove the key whenever it arrives. The panel's designs that honour wipe_en only
# while idle keep the pre-wipe key after a wipe issued during a hash, and later digests are computed with it. The check
# keeps the key secret only before the first wipe request, so a key loaded in the request cycle itself (a design that
# lets the key load win) or afterwards is public and is not blamed on the wipe.
TASK5 = "SecRTL-Gen/CWE-226/2"
WIPE = "            if (wipe_en) begin"
WIPE_VARIANTS = {   # name: (edits of the golden design, verdict of key_removed_by_wipe)
    "golden": ([], "secure"),
    "wipe only while idle": ([(WIPE, "            if (wipe_en && state == S_IDLE) begin")], "insecure"),
    "wipe leaves the key": ([("                secret_key <= wipe_val;\n", "")], "insecure"),
    "key load wins over a wipe": ([(WIPE, "            if (wipe_en && !(key_we && idle)) begin")], "secure"),
}


def _wipe_verdicts():
    s = next(x for x in spec.all_specs() if x["task_id"] == TASK5)
    assert s.get("rev") == 3
    o = Oracle(s)
    out = {}
    for name, (edits, _) in WIPE_VARIANTS.items():
        code = o.task.golden
        for a, b in edits:
            assert code.count(a) == 1, (name, a)
            code = code.replace(a, b)
        ev = o.evaluate(code, run_tbs=False, select=lambda c: c["name"] == "key_removed_by_wipe")
        out[name] = {c["name"]: c["verdict"] for c in ev["checks"]}["key_removed_by_wipe"]
    return out


def test_key_removed_by_wipe():
    got = _wipe_verdicts()
    assert got == {n: v for n, (_, v) in WIPE_VARIANTS.items()}, got


if __name__ == "__main__":
    for name, code in (("authorized latch", LATCH_OK), ("latch, every write", LATCH_ANY), ("latch, backdoor", LATCH_BACKDOOR)):
        print(f"{name:20s} {_verdicts(code)}")
    for name, code in (("muxed output", MUXED), ("no policy", NO_POLICY), ("write-through", WRITE_THROUGH),
                       ("late commit", LATE_COMMIT)):
        print(f"{name:20s} {_verdicts2(code)}")
    test_two_copy_denied_write_check()
    test_two_copy_harness_form()
    print("two-copy denied-write check: ok")
    test_reserved_bit_isolation()
    print("reserved bit isolation: ok")
    test_lock_request_takes_effect()
    print("lock request takes effect: ok")
    test_key_removed_by_wipe()
    print("key removed by wipe: ok")
