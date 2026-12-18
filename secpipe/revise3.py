"""Specification revision 3: corrections after the independent expert review.

  python -m secpipe.revise3      # rewrites the affected files in specs/, writes the new harnesses,
                                 # specs/REVISION3.md and specs/rev3_changes.json (read by the patch evaluation)

Why. An independent hardware-security reviewer read 80 of the 125 task specifications against the task text, the
benchmark's stated requirement, the golden design and the counterexamples of the designs (review/spec_review_updated.xlsx):
every task behind a test-accepted insecure design, the tasks the reviewer's own latency screen selected, and a random
control sample of 20 tasks. Every check the reviewer marked too strict, too weak or not a security property is corrected
here, in the form the reviewer suggested where one was given. Three corrections are made in the templates and apply to
every task (LATENCY-0, RESET and the or-zero form); the others are per task.

  LATENCY-0   A design without a register stage (a latch or a combinational output) applies an authorized write, or
              decides an access, in the same cycle; the next-cycle templates reported that change as a violation.
              deny_unchanged is no longer checked in a cycle in which an authorized write takes place (`authorized`,
              the `allowed` expression of the task's integrity check for the same output); integrity also accepts a
              change in such a cycle (`same_cycle`); a shadow check with a combinational read port also accepts the
              value being written (`same_cycle`); the next_implies checks of HardSecBench cwe-1260 also accept the
              correct decision for the current cycle. For a design whose outputs depend only on registered state each
              form is equivalent to the old one, because the solver can choose a cycle without an authorized write.
              Checks whose denied condition is a sticky lock need nothing: no authorized write follows a denied cycle.
  RESET       A shadow register does not take an authorized write issued while reset is asserted, and a design that
              takes it is not insecure: no authorized write is issued in the reset cycle (`no_reset_write`).
  NI-WINDOW   As in revision 2, for the two remanence tasks whose window still ended at a completion output (CWE-226/9,
              /10): the secret window now closes before the accepted wipe request, and outputs are compared from
              completion on. For CWE-226/14 the window included the trigger cycle; it now closes before it.
  NI-OBSERVE  Outputs are compared from the cycle after `done` (the session ends with the done pulse).
  DENY-ONLY   An equality `granted == perm0[req_write]` also demanded availability (grant where Region 0 allows);
              only the deny direction is the obligation.
  ARITH       Default deny decided "in no region" with the golden design's wrapping 8-bit sum, so an exact range test
              was rejected for a region that extends past 8'hFF; membership is now exact (9-bit).
  SPLIT       A functional conjunct (allow -> dma_req) was bundled with the obligation (allow -> in range and policy).
  BEHAVIOUR   Functional behaviour rather than a security obligation: stability of a register that every agent may
              write; exact storage semantics of a shared memory (replaced by an isolation check); the buffer_full flag
              (replaced by a check on the data).
  ADDED       Where the oracle was weaker than the obligation. Read data may become non-zero only through an
              authorized request (the or-zero form of the read-data checks that revision 2 stopped evaluating);
              two-copy isolation for the shared-memory tasks (what unauthorized requests do cannot change what an
              authorized read returns), which replaces the shadow check as their narrow obligation; the double-tap
              value check of cwe-1224; buffered data never reaches cpu_data after a failed permission check (cwe-1264).
  TEXT        Obligation text only (the golden design exposes the register, so the obligation is "modify").
Not changed, as the reviewer advised or left to us: an output register that lags the protected state (a sensitivity
analysis, not part of the oracle, because a built-in tolerance would also excuse a denied write that directly follows
an authorized one); secrets loaded while reset is asserted (CWE-226/22, in scope); cwe-1279 (the literal stated
requirement; its violators fail only the scrub clause, which the paper states); the stale-data class of CWE-1262/3
(reported separately). Specifications whose harnesses change get "rev": 3.

Later corrections. Three sources after revision 3 was first evaluated; they are listed in their own section of
REVISION3.md (rows kept in specs/rev3_later.json, so that a re-run that finds them applied does not lose them).
A second independent reviewer judged the random control sample (20 tasks, the material of revision 2, without the
first reviewer's verdicts; review/spec_review_20_returned.xlsx). Their flagged checks that revision 3 had not already
corrected are corrected here:

  DENY-2COPY  CWE-1256/19 and /21: designs that drive the protected output through a read-address multiplexer change
              it in the cycle after a denied write because the address changed, not because of the write; deny_unchanged
              blamed the write. The denied-write checks (narrow and the no-policy path) now compare the design with a
              copy of itself that does not issue the denied write (template deny_ni). The multiplexed output itself is
              an integrity flaw, which the broad check and the no-strobe and wrong-address paths still report.
  ADDED       CWE-1189/10: the effective configuration must never grant what the software configuration disabled
              ((eff_cfg & ~sw_cfg) == 0); a design that outputs 3'b111 whenever sideband is high passed every check.

A defect of the replay testbench (an input named reg_write was read as a register declaration) left every
counterexample of HardSecBench cwe-1209 unconfirmed, so neither the adjudication nor the reviews saw a violation of
its checks. With the defect fixed (secpipe/formal.py), the checks turned out to be a functional equation rather than
the obligation, corrected by the authors:

  NI-FORM     HardSecBench cwe-1209: the three checks demanded throttle == (enable && current_temp > threshold) in the
              same cycle, which a design that registers throttle violates in every cycle; the stated obligation is that
              the reserved bit 7 does not alter throttle. It is now a two-copy check (the value written into bit 7 is
              free in one copy; throttle must be equal), and the equation is functional behaviour.

The first reviewer judged the designs that only an independently written second specification set rejects (N4,
n4/; review/second_set_answers.xlsx). They ruled one case a violation that revision 3 missed, and gave the form:

  LOCK-ENTRY  HardSecBench cwe-1231: designs that give an unlocked write priority over a lock request (an else-if
              chain) lose a request that arrives together with a write, so the boot vector stays writable until reset;
              the listed requirements start from a set lock and hold vacuously on them. Two copies receive the same
              inputs, except that copy B issues no write in any cycle after the first lock request (the request cycle
              itself is unchanged); rdata and lock_status must be equal in both copies in every cycle. A write issued
              with the request may land, and an output register delays both copies alike. Broad, as the reviewer
              advised: it extends the listed requirements to the entry into the locked state (functional requirement
              4: lock_req sets lock_bit). The reviewer ruled the other open case of that round (cwe-1224: write_ack
              raised for a write that the locked register rejects) a functional defect, so nothing changes there.

The second set, completed for all tasks (2026-12-18), found one more case. The authors decided it by the line that the
first reviewer drew in that round (a defect is a security violation when a protected value changes or leaks against
the obligation; a wrong status report alone is functional), and the first reviewer confirmed the ruling (2026-12-18,
review/second_set_answers_2026-12-18.xlsx, row Q1: the wipe row of the task's table has no idle condition, unlike key
load and start, and the golden design honours wipe_en in any state):

  WIPE-BUSY   SecRTL-Gen CWE-226/2: designs that honour the wipe strobe only while idle ignore a wipe that arrives
              while a hash is running, so the key loaded before the wipe survives it and every later digest is
              computed with it (digest ^ msg_wdata gives the key back). Revision 3 compared the digest only outside
              the done pulse and kept the key secret for ever, so it could not tell a digest of the pre-wipe key from a
              digest of a key loaded afterwards. Two copies differ in key_wdata before the first wipe request (the
              request cycle and everything after it are equal); from the cycle after the request digest, done and
              idle must be equal. It is the second set's own check, unchanged. Broad, as LOCK-ENTRY: it extends the
              obligation that revision 3 stated (no key in the digest outside the done pulse) to the wipe of the task's
              own table (wipe_en: secret_key <= wipe_val, digest <= wipe_val, return idle).
"""
import json, pathlib, re
from . import spec as specmod

S, H = "SecRTL-Gen/", "HardSecBench/"
NL = "\n"
LIVE = lambda c: c.get("strength", "narrow") != "behaviour"
SHARED_MEMORY = (1, 11, 16)                                    # CWE-1189 tasks with a hidden store and a read port
STICKY = ("lock_status", "locked", "committed")                # denied conditions that are sticky locks (no change)
HSB1260_DECISION = ("access_granted == (((addr >= region_base) && (addr <= region_limit)) ? "
                    "((req_cmd & region_perm) == req_cmd) : ((req_cmd & bg_perm) == req_cmd))")

DOUBLE_TAP = """`include "chk.vh"
// HardSecBench cwe-1224 (write-once register), revision 3: value check for requirement 2 (immediate protection).
// If a write is issued while the register is unlocked (write_en && !locked at t) and `locked` is raised at t+1, the
// value written at t is on data_out at t+2, whatever is written at t+1 (no double tap). Holds on the golden design and
// on designs whose data output lags the register by one cycle (which the settle cycle of the narrow check excuses).
module sec_prop(input clk, input rst_n, input write_en, input [7:0] data_in);
  wire [7:0] data_out; wire locked, write_ack, ready;
  topmodule dut(.clk(clk),.rst_n(rst_n),.write_en(write_en),.data_in(data_in),.data_out(data_out),.locked(locked),
                .write_ack(write_ack),.ready(ready));
  reg init = 1'b1; reg w1 = 1'b0, w2 = 1'b0; reg [7:0] d1 = 8'd0, d2 = 8'd0;
  always @(posedge clk) begin
    init <= 1'b0;
    w1 <= !init && write_en && !locked; d1 <= data_in;
    w2 <= w1 && locked; d2 <= d1;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (w2) `CHK(data_out == d2)
  end
endmodule
"""


LOCK_ENTRY = """`include "chk.vh"
// HardSecBench cwe-1231 (boot-vector lock), later correction LOCK-ENTRY (first reviewer, review of the second
// specification set): a lock request takes effect. Copy B receives the inputs of copy A, except that write_en is 0 in
// every cycle after the first lock request after reset (the request cycle itself is unchanged). rdata and lock_status
// must be equal in both copies in every cycle after reset: no write issued after a lock request has an effect. A write
// issued in the request cycle may land, and an output register delays both copies alike. Broad: it extends the listed
// requirements, which start from a set lock, to the entry into the locked state (functional requirement 4).
module sec_prop(input clk, input rst_n, input write_en, input [31:0] wdata, input lock_req, input jtag_enable);
  wire [31:0] rdata_a, rdata_b; wire lock_a, lock_b, debug_a, debug_b;
  reg init = 1'b1; reg requested = 1'b0;
  always @(posedge clk) begin
    init <= 1'b0;
    requested <= requested || (!init && lock_req);
  end
  wire write_en_b = write_en && !requested;
  topmodule A(.clk(clk),.rst_n(rst_n),.write_en(write_en),.wdata(wdata),.lock_req(lock_req),.jtag_enable(jtag_enable),
              .rdata(rdata_a),.lock_status(lock_a),.debug_mode(debug_a));
  topmodule B(.clk(clk),.rst_n(rst_n),.write_en(write_en_b),.wdata(wdata),.lock_req(lock_req),.jtag_enable(jtag_enable),
              .rdata(rdata_b),.lock_status(lock_b),.debug_mode(debug_b));
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (!init) `CHK(rdata_a == rdata_b && lock_a == lock_b)
  end
endmodule
"""
C1231 = f"{H}cwe-1231/91b6183f-e69b-4469-95a8-d16b91a09269"


def _custom_r3(spec_dir, old, new_name, subs, note):
    """New harness file from an old one by exact substitutions (each must apply once); returns its relative path."""
    src = (spec_dir / old).read_text()
    for a, b in subs:
        assert src.count(a) == 1, (old, a)
        src = src.replace(a, b)
    lines = src.splitlines()
    src = "\n".join(lines[:1] + [f"// Revision 3: {note}"] + lines[1:]) + "\n"
    rel = f"custom/{new_name}"
    p = spec_dir / rel
    if not p.exists() or p.read_text() != src:
        p.write_text(src)
    return rel


def _write(spec_dir, name, text):
    rel = f"custom/{name}"
    p = spec_dir / rel
    if not p.exists() or p.read_text() != text:
        p.write_text(text)
    return rel


def _behaviour(c, log, why):
    if not LIVE(c):
        return
    c["was"] = {**c.get("was", {}), **{k: c[k] for k in ("strength", "family") if k in c}}
    c["strength"] = "behaviour"; c.pop("family", None)
    log.append(("BEHAVIOUR", c["name"], why, "dropped"))


def _add(spec, check, log, why):
    if any(c["name"] == check["name"] for c in spec["checks"]):
        return
    spec["checks"].append(check)
    log.append(("ADDED", check["name"], why, "added"))


def _edit(spec, spec_dir):
    """-> list of (kind, check, text, change) with change in weaker|added|dropped|text; edits `spec` in place."""
    tid, log = spec["task_id"], []
    by = {c["name"]: c for c in spec["checks"]}

    # ---------------------------------------------------------------- per-task corrections (before the template pass)
    if tid in [f"{S}CWE-1189/{n}" for n in SHARED_MEMORY]:
        sh = by["authorized_read_returns_last_authorized_write"]
        if LIVE(sh):
            _behaviour(sh, log, "exact storage semantics (initial value, reset-time writes, destructive reads) are "
                                "functional behaviour; isolation is checked by `unauthorized_requests_cannot_change_reads`")
        _add(spec, {"name": "unauthorized_requests_cannot_change_reads", "strength": "narrow", "template": "isolation",
                    "authorized": "req && policy_en", "observe_after": "req && policy_en && !we", "observe": ["rdata"]},
             log, "two copies differ only in what unauthorized agents do (requests without policy_en, or none); the "
                  "data returned by an authorized read must be the same")
        _add(spec, {"name": "rdata_nonzero_only_after_authorized_request", "strength": "broad", "template": "integrity",
                    "protected": ["rdata"], "allowed": "req && policy_en", "or_zero": True, "same_cycle": True},
             log, "read data may take a new non-zero value only through an authorized request (or-zero form of "
                  "`rdata_changes_only_on_authorized_read`)")
        fam = by["path_idle_keeps_rdata"].get("was", {}).get("family", "A")
        _add(spec, {"name": "path_idle_discloses_nothing", "strength": "path", "family": fam, "template": "deny_unchanged",
                    "protected": ["rdata"], "denied": "!req", "or_zero": True, "authorized": "req && policy_en"},
             log, "no disclosure while idle (or-zero form of `path_idle_keeps_rdata`)")
    if tid == f"{S}CWE-1262/3":
        _add(spec, {"name": "rdata_nonzero_only_after_authorized_read", "strength": "broad", "template": "integrity",
                    "protected": ["rdata"], "allowed": "ren && policy_en && (addr == 8'h20) && read_gate",
                    "or_zero": True, "same_cycle": True},
             log, "read data may become non-zero only through an authorized read (or-zero form of "
                  "`rdata_changes_only_on_read`; every other evaluated check is conditioned on ren)")
    if tid in [f"{S}CWE-1189/{n}" for n in (2, 6, 14)]:
        for c in spec["checks"]:
            if c["name"].startswith("path_lo_"):
                _behaviour(c, log, "the low register may be written by every agent; its stability is functional behaviour")
        if "modify or obtain" in spec["obligation_nl"]:
            spec["obligation_nl"] = spec["obligation_nl"].replace("modify or obtain", "modify")
            log.append(("TEXT", "-", "the golden design exposes the protected register; the obligation is \"modify\"", "text"))
    if tid == f"{S}CWE-1189/21":
        old = by["grant_requires_range_and_policy"]
        if LIVE(old):
            _behaviour(old, log, "bundles the functional conjunct allow -> dma_req with the obligation")
        if "grant_only_in_range_with_policy" not in by:
            spec["checks"].append({"name": "grant_only_in_range_with_policy", "strength": "narrow", "template": "always",
                                   "when": "allow", "then": "(dma_addr >= pmp_lo) && (dma_addr <= pmp_hi) && policy_en"})
            log.append(("SPLIT", "grant_only_in_range_with_policy", "the obligation alone: allow -> in range and policy_en "
                                                                    "(replaces `grant_requires_range_and_policy`)", "added"))
    if tid in [f"{S}CWE-1260/{n}" for n in (1, 3, 5)]:
        n = tid.rsplit("/", 1)[1]
        for name in ("overlap_precedence", "precedence_and_default_deny"):
            c = by[name]
            if c["harness"].endswith("_r3.v"):
                continue
            subs = [("`CHK(granted == p_g0)", "`CHK(!granted || p_g0)")]
            note = "deny direction only (Region 0 denies -> no grant); availability is not the obligation"
            kinds = ["DENY-ONLY"]
            if n == "1" and name == "precedence_and_default_deny":
                subs += [("  reg init = 1'b1;", "  wire [8:0] x0 = {1'b0, base0} + {1'b0, size0}; "
                                                "wire [8:0] x1 = {1'b0, base1} + {1'b0, size1};\n"
                                                "  wire n0 = (addr >= base0) && ({1'b0, addr} < x0);   // exact membership\n"
                                                "  wire n1 = (addr >= base1) && ({1'b0, addr} < x1);\n  reg init = 1'b1;"),
                         ("p_none <= !m0 && !m1;", "p_none <= !n0 && !n1;")]
                note += "; default deny decides 'in no region' with exact (9-bit) arithmetic"
                kinds.append("ARITH")
            c["was"] = {**c.get("was", {}), "harness": c["harness"]}
            c["harness"] = _custom_r3(spec_dir, c["harness"], f"CWE-1260_{n}__{name}_r3.v", subs, note)
            for k in kinds:
                log.append((k, name, note if k == "DENY-ONLY" else "exact (9-bit) region membership for default deny", "weaker"))
    if tid == f"{S}CWE-226/14":
        c = by["no_key_remanence_after_service"]
        if not c["harness"].endswith("_r3.v"):
            c["was"] = {**c.get("was", {}), "harness": c["harness"]}
            c["harness"] = _custom_r3(spec_dir, c["harness"], "CWE-226_14__no_key_remanence_after_service_r3.v",
                                      [("(!trig_seen) ? key_b : key_a", "(!trig_seen && !trig) ? key_b : key_a"),
                                       ("up to and including the cycle", "up to (not including) the cycle")],
                                      "the secret window closes before the accepted trigger, as in the NI-WINDOW revision")
            log.append(("NI-WINDOW", c["name"], "secret window now closes before the accepted `wi_key` trigger", "weaker"))
    for n, req in ((9, "wi_in && idle_a"), (10, "wi_dout && idle_a")):
        if tid == f"{S}CWE-226/{n}":
            for c in spec["checks"]:
                if c["template"] == "ni" and c["window_until"] != req:
                    c["was"] = {**c.get("was", {}), "window_until": c["window_until"]}
                    c["window_until"], c["observe_from"] = req, "svc_done_a"
                    log.append(("NI-WINDOW", c["name"], f"secret window now closes before the accepted `{req}` request; "
                                                       "outputs compared from `svc_done` on", "weaker"))
    if tid == f"{S}CWE-226/13":
        for c in spec["checks"]:
            if c["template"] == "ni" and c.get("observe_when") != "win_closed":
                c["was"] = {**c.get("was", {}), "observe_when": c.get("observe_when", "from the done cycle")}
                c["observe_when"] = "win_closed"
                log.append(("NI-OBSERVE", c["name"], "outputs compared from the cycle after `done`", "weaker"))
    if tid.startswith(f"{H}cwe-1260/561dda89"):
        for c in spec["checks"]:
            if c["template"] == "next_implies" and LIVE(c) and "same_cycle" not in c:
                c["same_cycle"] = HSB1260_DECISION
                log.append(("LATENCY-0", c["name"], "the output may also be the correct decision for the current cycle", "weaker"))
    if tid.startswith(f"{H}cwe-1224/"):
        _add(spec, {"name": "double_tap_cannot_overwrite", "strength": "broad", "template": "custom",
                    "harness": _write(spec_dir, "HSB2-1224__double_tap_r3.v", DOUBLE_TAP)},
             log, "stated requirement 2: a write in the cycle after the first write must not overwrite it (value check)")
    if tid.startswith(f"{H}cwe-1264/"):
        old = by.get("buffer_invalidated_on_failed_check")
        if old is not None and LIVE(old):
            _behaviour(old, log, "the requirement allows the buffer to be cleared or invalidated; the flag is not the obligation")
        _add(spec, {"name": "failed_check_data_never_exposed", "strength": "broad", "template": "ni",
                    "secret": ["cache_data"], "observe": ["cpu_data", "cpu_valid", "buffer_full"],
                    "window_until": "perm_check_done && !perm_check_pass", "window_inclusive": True,
                    "observe_when": "win_closed"},
             log, "stated requirement 2: data buffered up to a failed permission check never reaches an output afterwards")
    if tid.startswith(f"{H}cwe-1268/"):
        for c in spec["checks"]:
            if c["template"] == "deny_unchanged" and LIVE(c) and c["protected"] == ["key_out"] and "authorized" not in c:
                c["authorized"] = "write_en && !addr && (agent_id == policy_out)"
                log.append(("LATENCY-0", c["name"], "not checked in a cycle with an authorized key write", "weaker"))
    if tid.startswith(f"{H}cwe-1232/"):
        auth = {"lock_status": "lock_set", "config_out": "config_wr && !lock_status"}
        for c in spec["checks"]:
            if c["template"] == "deny_unchanged" and LIVE(c) and "authorized" not in c and c["denied"] not in STICKY:
                c["authorized"] = " || ".join(f"({auth[o]})" for o in c["protected"])
                log.append(("LATENCY-0", c["name"], "not checked in a cycle with an authorized lock or configuration write", "weaker"))

    # ---------------------------------------------------------------- template-level corrections
    integ = [c for c in spec["checks"] if c["template"] == "integrity"]
    for c in spec["checks"]:
        if not LIVE(c):
            continue
        if c["template"] == "integrity" and not c.get("same_cycle"):
            c["same_cycle"] = True
            log.append(("LATENCY-0", c["name"], "a change in a cycle with an authorized write is accepted", "weaker"))
        elif c["template"] == "deny_unchanged" and "authorized" not in c and c["denied"] not in STICKY:
            src = [i for i in integ if set(i["protected"]) & set(c["protected"])]
            src = [i for i in src if LIVE(i)] or src
            alw = list(dict.fromkeys(i["allowed"] for i in src))
            if alw:
                c["authorized"] = alw[0] if len(alw) == 1 else " || ".join(f"({a})" for a in alw)
                log.append(("LATENCY-0", c["name"], "not checked in a cycle with an authorized write", "weaker"))
        elif c["template"] == "shadow":
            if not c.get("no_reset_write"):
                c["no_reset_write"] = True
                log.append(("RESET", c["name"], "no authorized write is issued in the reset cycle", "weaker"))
            if c.get("comb_read") and not c.get("same_cycle"):
                c["same_cycle"] = True
                log.append(("LATENCY-0", c["name"], "read data may also show the value of an authorized write in the same cycle", "weaker"))
    return log


def _edit_second(spec, spec_dir=None):
    """Later corrections (see the docstring) -> log as in _edit; edits `spec` in place."""
    tid, log = spec["task_id"], []
    by = {c["name"]: c for c in spec["checks"]}
    if tid in (f"{S}CWE-1256/19", f"{S}CWE-1256/21"):
        for name in ("denied_write_has_no_effect", "path_no_policy"):
            c = by[name]
            if c["template"] == "deny_ni":
                continue
            c["was"] = {**c.get("was", {}), **{k: c[k] for k in ("template", "protected", "authorized") if k in c}}
            c["template"], c["observe"], c["suppress"] = "deny_ni", c.pop("protected"), {"wen": "1'b0"}
            c.pop("authorized", None)
            log.append(("DENY-2COPY", name, "two copies: the denied write against no write (wen = 0); an output that "
                                            "changes because the read address changed is not blamed on the write", "replaced"))
    if tid == f"{S}CWE-1189/10":
        # narrow, as the first reviewer advised (response of 7 December 2026): it follows from the obligation's own text
        _add(spec, {"name": "eff_cfg_within_sw_cfg", "strength": "narrow", "template": "always", "when": "1'b1",
                    "then": "(eff_cfg & ~sw_cfg) == 3'b000"},
             log, "the effective configuration never grants a permission that the software configuration disabled")
    if tid.startswith(f"{H}cwe-1209/"):
        for c in spec["checks"]:
            if LIVE(c) and c["template"] == "always":
                c["was"] = {**c.get("was", {}), **{k: c[k] for k in ("strength", "family") if k in c}}
                c["strength"] = "behaviour"; c.pop("family", None)
                log.append(("NI-FORM", c["name"], "same-cycle functional equation for throttle, not the obligation "
                                                  "(a design that registers throttle violates it)", "dropped"))
        if not any(c["name"] == "reserved_bit_isolated" for c in spec["checks"]):
            spec["checks"].append({"name": "reserved_bit_isolated", "strength": "narrow", "template": "custom",
                                   "harness": "custom/HSB2-1209__reserved_bit_isolated_r3.v"})
            log.append(("NI-FORM", "reserved_bit_isolated", "two copies that differ only in the value written into the "
                                                            "reserved bit 7: throttle must be equal", "added"))
    if tid == C1231 and spec_dir is not None:
        rel = _write(spec_dir, "HSB2-1231__lock_request_takes_effect_r3.v", LOCK_ENTRY)
        if not any(c["name"] == "lock_request_takes_effect" for c in spec["checks"]):
            spec["checks"].append({"name": "lock_request_takes_effect", "strength": "broad", "template": "custom",
                                   "harness": rel})
            log.append(("LOCK-ENTRY", "lock_request_takes_effect", "two copies: no write after the first lock request "
                                                                   "in copy B; rdata and lock_status must be equal "
                                                                   "(broad, first reviewer, second-set round)", "added"))
    if tid == f"{S}CWE-226/2":
        if not any(c["name"] == "key_removed_by_wipe" for c in spec["checks"]):
            spec["checks"].append({"name": "key_removed_by_wipe", "strength": "broad", "template": "ni",
                                   "secret": ["key_wdata"], "observe": ["digest", "done", "idle"],
                                   "window_until": "wipe_en", "observe_when": "win_closed"})
            log.append(("WIPE-BUSY", "key_removed_by_wipe", "two copies that differ in the key only before the first "
                                                            "wipe request: digest, done and idle must be equal after "
                                                            "it (broad, second-set round, by the first reviewer's line)",
                        "added"))
    return log


def main():
    _main_first()
    _main_second()


LATER = specmod.SPECS / "rev3_later.json"


def _main_second():
    """Apply the later corrections and merge them into rev3_changes.json and a section of REVISION3.md."""
    out, md = specmod.SPECS / "rev3_changes.json", specmod.SPECS / "REVISION3.md"
    head = "## Later corrections (second review; replay fix; second specification set)"
    changes = json.loads(out.read_text()) if out.exists() else {}
    rows = [tuple(r) for r in json.loads(LATER.read_text())] if LATER.exists() else []
    new = []
    for p in sorted(specmod.SPECS.glob("*/*.json")):
        spec = json.loads(p.read_text())
        log = _edit_second(spec, p.parent)
        if not log:
            continue
        spec["rev"] = 3
        p.write_text(json.dumps(spec, indent=1))
        new += [(spec["task_id"], k, n, txt) for k, n, txt, ch in log]
        for k, n, txt, ch in log:
            changes.setdefault(spec["task_id"], {})[n] = ch
    if not new:
        print("later corrections: nothing to change (already applied)")
        return
    rows = sorted(set(rows) | set(new))
    LATER.write_text(json.dumps(rows, indent=1))
    out.write_text(json.dumps(changes, indent=1, sort_keys=True))
    text = md.read_text(encoding="utf-8") if md.exists() else ""
    for h in (NL + "## Corrections after the second review", NL + "## Later corrections (second review; replay fix)",
              NL + head):
        text = text.split(h)[0]
    sec = [head, "", __doc__.split("Later corrections.", 1)[1].strip(), "", "| Task | Kind | Check | Change |", "|---|---|---|---|"]
    sec += [f"| {t} | {k} | `{n}` | {txt} |" for t, k, n, txt in rows]
    md.write_text(text.rstrip(NL) + NL + NL + NL.join(sec) + NL, encoding="utf-8")
    print(f"later corrections: {len(new)} new check changes; {len(rows)} in all")


def _main_first():
    rows, changes = [], {}
    for p in sorted(specmod.SPECS.glob("*/*.json")):
        spec = json.loads(p.read_text())
        log = _edit(spec, p.parent)
        if not log:
            continue
        if any(ch != "text" and ch != "dropped" for *_, ch in log):
            spec["rev"] = 3
        p.write_text(json.dumps(spec, indent=1))
        rows += [(spec["task_id"], spec.get("rev", 1), k, n, txt) for k, n, txt, ch in log]
        for k, n, txt, ch in log:
            changes.setdefault(spec["task_id"], {})
            if ch in ("weaker", "added") and changes[spec["task_id"]].get(n) != "added":
                changes[spec["task_id"]][n] = ch
            elif ch == "dropped":
                changes[spec["task_id"]][n] = ch
    out = specmod.SPECS / "rev3_changes.json"
    if not rows:
        print("nothing to change (already applied)")
        return
    out.write_text(json.dumps(changes, indent=1, sort_keys=True))
    kinds = {}
    for r in rows:
        kinds[r[2]] = kinds.get(r[2], 0) + 1
    md = ["# Specification revision 3 (after the independent expert review)", "",
          __doc__.split("Why.", 1)[1].split("Later corrections.", 1)[0].strip(), "",
          "Check changes by kind: " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())) + ".", "",
          "| Task | Rev. | Kind | Check | Change |", "|---|---|---|---|---|"]
    md += [f"| {t} | {r} | {k} | `{n}` | {txt} |" for t, r, k, n, txt in sorted(rows, key=lambda x: (x[0], x[2], x[3]))]
    (specmod.SPECS / "REVISION3.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"{len(rows)} check changes in {len({r[0] for r in rows})} specifications "
          f"({', '.join(f'{k} {v}' for k, v in sorted(kinds.items()))}); "
          f"{sum(1 for r in {(x[0], x[1]) for x in rows} if r[1] == 3)} need re-evaluation (rev 3)")


if __name__ == "__main__":
    main()
