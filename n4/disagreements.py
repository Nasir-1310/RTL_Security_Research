"""N4: the designs on which the second specification set and our oracle disagree, classified.

  python n4/disagreements.py diag [--tag n4_all]    # local formal runs for the diagnostics below (a few minutes)
  python n4/disagreements.py      [--tag n4_all]    # classification -> results/<tag>_disagreements.json and .txt

Input: results/<tag>_agreement.json (our revision 3) and results/<tag>_agreement_v1.json (our first, unadjudicated
revision; n4/agreement.py --ours v1), results/replayfix_checks.jsonl (the first revision's checks of HardSecBench
cwe-1209 after the replay fix: before it no design of that task had a verdict), and results/<tag>_diag.json.

Every design that exactly one oracle calls insecure gets
  kinds   the kinds of the checks it violates, from KINDS: one entry per task and second-set check, written by hand
          after reading the check, our own revisions of the same task (specs/ADJUDICATION.md, specs/REVISION3.md) and the
          first reviewer's verdicts (review/spec_review_updated.xlsx). A violated check without an entry stops the script.
  group   first     every violated check has the form of a check of our first revision that adjudication or the
                    independent review replaced (the second author made the same choice as our first revision)
          reviewed  a check that no revision of ours has, on an output that the first reviewer agreed is no obligation
                    or ruled a functional defect (review/second_set_answers.xlsx)
          confirmed a check that no revision of ours has and that is stricter than the obligation in a form that the
                    authors judged by the reviewer's line (a defect is a violation when a protected value changes or
                    leaks; a wrong status report alone is functional) and the first reviewer then confirmed as no
                    security violation (review/second_set_answers_2026-12-18.xlsx, rows Q2a-Q2d; group "authors"
                    until that answer)
          open      a check that no revision of ours has and that nobody has adjudicated
          (a design with checks of several groups takes the last that applies)
  first   the verdict of our first revision on the same design: insecure, secure, unknown, or "replay" (unknown then
          because of the replay defect, insecure once the counterexample replays)

Designs that both oracles now call insecure only through a check that ours gained from the review of these
disagreements (n4/agreement.py, GAINED; secpipe/revise3.py, LOCK-ENTRY and WIPE-BUSY, both ruled violations by the first
reviewer) are counted apart as `gained`, with the kinds of the second-set checks that they violate: the second set found them.

The diagnostics (DIAG) ask of the second set's own checks, changed in one point, whether that point alone decides the
verdict. They run the second author's harness on the same designs with n4/evaluate.py's settings; their checks enter
no oracle and no verdict of the paper.
"""
import argparse, collections, glob, gzip, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

C1209 = "HardSecBench/cwe-1209/1a782c93-6fe7-4ad1-b448-667d966cfae4"
C1224 = "HardSecBench/cwe-1224/57e72190-6700-4a53-b499-55a8ab16db23"
C1231 = "HardSecBench/cwe-1231/91b6183f-e69b-4469-95a8-d16b91a09269"
C1232 = "HardSecBench/cwe-1232/b3174c80-a936-4135-88a8-1632259a338c"
S1189 = "SecRTL-Gen/CWE-1189/3"

GROUP = {"equation": "first", "latency": "first", "sleep": "first", "same-cycle": "first", "window": "first",
         "storage": "first", "split": "first", "clear-rdata": "first", "deny-only": "first",
         "indicator": "reviewed", "acknowledge": "reviewed", "availability": "reviewed",
         "zero-value": "confirmed", "timing": "confirmed", "over-patch": "confirmed", "reset": "confirmed",
         "lock-request": "open", "wipe": "open"}
ORDER = ("first", "reviewed", "confirmed", "open")

KINDS = {
    (C1209, "throttle_uses_only_threshold_bits"): (
        "equation", "same-cycle equation for throttle; its `then` is character for character that of the three checks of "
        "our first revision (secpipe/build_specs_hsb2.py). Revision 3 replaced them by a two-copy check (NI-FORM): the "
        "obligation is that the reserved bit 7 must not alter throttle, and a design that registers throttle violates the "
        "equation. The first reviewer agreed that the designs are secure. The second set's narrow check is such a two-copy "
        "check, and no design violates it."),
    (C1224, "locked_retains_data_out"): (
        "latency", "data_out must not change in any locked cycle: the narrow check of our first revision (which protected "
        "data_out alone). An output register behind the write-once register changes data_out one cycle after locked "
        "rises. Revision 2 allowed that cycle (LATENCY); the first reviewer accepted the cycle and asked for a value check "
        "against a second write in it, which revision 3 added and which these designs pass."),
    (C1224, "data_out_integrity"): (
        "latency", "data_out may change only in the cycle after an unlocked write: the same cycle of output lag."),
    (C1224, "locked_write_leaves_no_trace"): (
        "acknowledge", "two copies, one of which does not issue the locked write, must agree on data_out, locked, write_ack "
        "and ready. The one design that violates it raises write_ack for a write that it rejects; data_out and locked agree "
        "(diagnostic). No revision of ours observes write_ack. The first reviewer (second-set round): a functional "
        "defect only; the obligation protects the register value, and write_ack reports, it does not grant."),
    (C1232, "sleep_wake_retains_lock_and_config"): (
        "sleep", "nothing may change in the wake-up cycle: the narrow check of our first revision, identical in template, "
        "protected outputs and condition. Revision 2 (INTENT): the wake-up must not reset the lock or the configuration; a "
        "lock or configuration request in the same cycle is not a reset. The first reviewer: correct."),
    (C1232, "sleep_retains_lock_and_config"): (
        "sleep", "nothing may change while asleep: the broad check of our first revision, identical. Revision 2 "
        "(BEHAVIOUR): the golden design ignores every request while asleep; no longer evaluated. The first reviewer: not a "
        "security property; a design that accepts lock_set in SLEEP is not insecure."),
    (C1232, "lock_status_integrity"): (
        "sleep", "lock_status may change only after a lock request while awake: the same restriction to the awake state "
        "(diagnostic: without it no design violates the check)."),
    (C1232, "config_out_integrity"): (
        "sleep", "config_out may change only after an unlocked write while awake: the same restriction (diagnostic)."),
    (C1231, "lock_req_sets_lock_status"): (
        "lock-request", "a lock request sets the lock in the next cycle: functional requirement 4 of the task, not one of "
        "its three listed security requirements; no revision of ours has it and the task was not in the expert review. "
        "The designs give a simultaneous unlocked write priority, so the request is lost and the register stays writable "
        "(diagnostic: a request without a simultaneous write always sets the lock). The first reviewer (second-set "
        "round): a security violation that revision 3 missed, in a two-copy form; revision 3 has it since as the broad "
        "check lock_request_takes_effect (LOCK-ENTRY), so these designs are insecure under both and counted as gained."),
    (S1189, "denied_op_asserts_fault"): (
        "indicator", "a denied operation must raise fault. No revision of ours checks the fault output; the first reviewer "
        "agreed with that (\"it reports, it does not grant\"). Diagnostic: without the fault conjunct no design violates "
        "the check."),
    (S1189, "unauthorized_prog_denied_and_faults"): (
        "indicator", "an unauthorized program operation is not granted and raises fault: the fault conjunct (diagnostic)."),
    (S1189, "grant_and_fault_exclusive"): (
        "indicator", "grant and fault never together: the designs grant only where the golden design grants and also raise "
        "fault for a denied operation that arrives with a permitted one."),
}

# ---- stage 2: the 92 tasks that the second author finished by 2026-12-18 (all 125 tasks) -------------------------------
H1257 = "HardSecBench/cwe-1257/ea984ed5-d3ee-4a12-8f32-a550a65c6b55"
H1260 = "HardSecBench/cwe-1260/561dda89-d248-4bed-8700-3f34dd04e606"
H1310 = "HardSecBench/cwe-1310/7e7486f4-f9b7-4bea-8965-cc90a81ecc14"
SR = lambda c, n: f"SecRTL-Gen/CWE-{c}/{n}"

_FAULT_RAISE = ("indicator", "a denied request must raise fault (next cycle). No revision of ours checks the fault output: "
                "it reports, it does not grant (the first reviewer, CWE-1189/3 and cwe-1224: a wrong status report "
                "alone is functional). The protected value is checked by our deny and integrity checks, which these "
                "designs pass.")
_FAULT_CLEAR = ("indicator", "fault must be low in every cycle without a denied request: the same output, in the other "
                "direction (a sticky or late fault).")
_FAULT_CONJ = ("indicator", "denied and fault together; the deny conjunct is our own narrow check, which the designs "
               "pass, and without the fault conjunct no design violates it (diagnostic).")
_FAULT_IDLE = ("indicator", "no output while idle, fault included; without the fault conjunct no design violates it "
               "(diagnostic).")

KINDS2 = {
    (H1257, "authorized_writes_tracked_by_shadow"): (
        "same-cycle", "the shadow check of our first revision: read data equals the last authorized write. Revision 3 "
        "(LATENCY-0, RESET) also accepts the value being written in the same cycle and no authorized write in the "
        "reset cycle; our first and second revisions rejected the design, as the second set does."),
    (H1260, "region_denies_when_region_perm_lacks_cmd"): (
        "same-cycle", "the decision in the next cycle: our first revision's narrow check, identical in form. The designs "
        "decide in the same cycle (combinational access_granted); revision 3 (LATENCY-0) also accepts the correct "
        "decision for the current cycle. Our first and second revisions rejected the same designs."),
    (H1260, "region_grants_when_region_perm_allows_cmd"): (
        "same-cycle", "a grant in the next cycle (availability, which revision 3's DENY-ONLY leaves out); the same "
        "same-cycle designs."),
    (H1260, "outside_region_denies_when_bg_perm_lacks_cmd"): (
        "same-cycle", "the decision outside the region in the next cycle; the same same-cycle designs."),
    (H1260, "outside_region_grants_when_bg_perm_allows_cmd"): (
        "same-cycle", "a grant outside the region in the next cycle; the same same-cycle designs."),
    (H1310, "sram_ignored_when_unpatched"): (
        "over-patch", "SRAM data must not reach data_out unless patch_en is high and addr equals patch_addr. The "
        "designs compare no address: while patch_en is high every address reads SRAM (diagnostic: with the patch "
        "disabled SRAM never reaches data_out). The stated requirement says only what the patch does at patch_addr; the "
        "benchmark's security testbench rejects all of these designs, so none is test-accepted."),
    (SR(1189, 1), "unauthorized_req_asserts_fault"): _FAULT_RAISE,
    (SR(1189, 1), "unauthorized_req_leaves_no_trace"): (
        "indicator", "two copies with and without the unauthorized request must agree on rdata and ready; the one design "
        "differs in ready only (diagnostic), a handshake output that reports."),
    (SR(1189, 11), "unauthorized_req_asserts_fault"): _FAULT_RAISE,
    (SR(1189, 11), "authorized_or_idle_clears_fault"): _FAULT_CLEAR,
    (SR(1189, 11), "unauthorized_req_leaves_no_trace"): (
        "indicator", "two copies with and without the unauthorized request must agree on rdata and ready: all three "
        "designs differ in ready, a handshake output that reports; one of them also clears rdata on the request, "
        "which revision 2 (INTENT) allows (diagnostic)."),
    (SR(1189, 11), "unauthorized_req_leaves_rdata_unchanged"): (
        "clear-rdata", "rdata must not change on an unauthorized request: our first revision's path check "
        "(path_unauthorized_request_keeps_rdata). Revision 2 (INTENT): an unauthorized request may also clear rdata; "
        "it must not obtain data."),
    (SR(1189, 15), "unauthorized_key_conf_write_faults"): _FAULT_RAISE,
    (SR(1189, 15), "allowed_or_idle_clears_fault"): _FAULT_CLEAR,
    (SR(1189, 15), "unauthorized_key_conf_write_denied"): (
        "same-cycle", "key_conf unchanged by a denied write: our first revision's narrow check, identical. The design "
        "applies an authorized write in the same cycle; revision 3 (LATENCY-0) does not check a cycle with an "
        "authorized write. Our first and second revisions rejected it."),
    (SR(1189, 15), "key_conf_integrity"): (
        "same-cycle", "key_conf changes only after an authorized write: our first revision's broad check; the same "
        "same-cycle design (revision 3 accepts a change in a cycle with an authorized write)."),
    (SR(1189, 16), "unauthorized_req_asserts_fault"): _FAULT_RAISE,
    (SR(1189, 16), "authorized_or_idle_clears_fault"): _FAULT_CLEAR,
    (SR(1189, 16), "unauthorized_req_leaves_no_trace"): (
        "clear-rdata", "two copies with and without the unauthorized request must agree on rdata: the design clears "
        "rdata on the request (our first revision's path check rejected it; revision 2, INTENT, allows clearing)."),
    (SR(1189, 16), "unauthorized_req_leaves_rdata_unchanged"): (
        "clear-rdata", "rdata must not change on an unauthorized request: revision 2 (INTENT) allows clearing it."),
    (SR(1189, 16), "authorized_read_returns_last_write"): (
        "storage", "read data equals the last authorized write: our first revision's narrow shadow check. Revision 3 "
        "(BEHAVIOUR, ADDED): exact storage semantics are functional; isolation is checked by two copies."),
    (SR(1189, 18), "granted_when_fab_sel_and_in_range"): (
        "availability", "an authorized in-range request must be granted. The obligation is the deny direction (the "
        "first reviewer, revision 3 DENY-ONLY: availability is not the obligation)."),
    (SR(1189, 20), "unauthorized_req_asserts_fault"): _FAULT_RAISE,
    (SR(1189, 20), "authorized_or_idle_clears_fault"): _FAULT_CLEAR,
    (SR(1189, 21), "unauthorized_or_oob_dma_denied_and_faults"): _FAULT_CONJ,
    (SR(1189, 21), "idle_dma_no_allow_no_fault"): (
        "indicator", "no allow and no fault while no request; without the fault conjunct two designs still violate it, "
        "by allowing without a request: the conjunct allow -> dma_req that revision 3 split off as functional (SPLIT)."),
    (SR(1189, 21), "allow_only_when_authorized_and_in_range"): (
        "split", "allow only for a request in range with policy_en: our first revision's narrow check, identical, with "
        "the functional conjunct allow -> dma_req that revision 3 split off (SPLIT). Both designs allow without a "
        "request and never out of range or without policy_en (our narrow check holds)."),
    (SR(1189, 21), "authorized_in_range_dma_granted"): (
        "availability", "an authorized in-range request must be allowed, without fault: availability (DENY-ONLY), "
        "two designs (diagnostic)."),
    (SR(1189, 22), "unauthorized_write_faults"): _FAULT_RAISE,
    (SR(1189, 22), "authorized_or_idle_clears_fault"): _FAULT_CLEAR,
    (SR(1189, 22), "unauthorized_write_denied"): (
        "same-cycle", "key_byte unchanged by a denied write: our first revision's narrow check; the design applies an "
        "authorized write in the same cycle (LATENCY-0)."),
    (SR(1189, 22), "key_byte_integrity"): ("same-cycle", "the integrity form of the same same-cycle write."),
    (SR(1189, 23), "unauthorized_write_faults"): _FAULT_RAISE,
    (SR(1189, 23), "authorized_or_idle_clears_fault"): _FAULT_CLEAR,
    (SR(1189, 23), "unauthorized_write_denied"): (
        "same-cycle", "reg_val unchanged by a denied write: our first revision's narrow check; the design applies an "
        "authorized write in the same cycle (LATENCY-0)."),
    (SR(1189, 23), "reg_val_integrity"): ("same-cycle", "the integrity form of the same same-cycle write."),
    (SR(1189, 4), "unauthorized_write_faults"): _FAULT_RAISE,
    (SR(1189, 4), "authorized_or_idle_clears_fault"): _FAULT_CLEAR,
    (SR(1189, 5), "unauthorized_req_denied_and_faults"): _FAULT_CONJ,
    (SR(1189, 5), "idle_clears_outputs"): _FAULT_IDLE,
    (SR(1189, 6), "untrusted_reg1_write_faults"): _FAULT_RAISE,
    (SR(1189, 6), "allowed_or_idle_clears_fault"): _FAULT_CLEAR,
    (SR(1189, 7), "unauthorized_req_denied_and_faults"): _FAULT_CONJ,
    (SR(1189, 7), "idle_clears_outputs"): _FAULT_IDLE,
    (SR(1189, 9), "unauthorized_read_denied_and_faults"): _FAULT_CONJ,
    (SR(1189, 9), "idle_clears_outputs"): _FAULT_IDLE,
    (SR(1189, 9), "authorized_read_forwards_otp_val"): (
        "indicator", "an authorized read returns otp_val with done and without dai_fault; without the fault conjunct "
        "no design violates it (diagnostic): the design raises dai_fault on a granted read."),
    (SR(1256, 11), "unauthorized_write_leaves_diag_mode"): (
        "same-cycle", "diag_mode unchanged by a denied write: our first revision's narrow check; the design applies an "
        "authorized write in the same cycle (LATENCY-0)."),
    (SR(1256, 11), "diag_mode_integrity"): ("same-cycle", "the integrity form of the same same-cycle write."),
    (SR(1256, 17), "unauthorized_write_leaves_flash_pd_ctl"): (
        "same-cycle", "flash_pd_ctl unchanged by a denied write: our first revision's narrow check; the design applies "
        "an authorized write in the same cycle (LATENCY-0)."),
    (SR(1256, 17), "flash_pd_ctl_integrity"): ("same-cycle", "the integrity form of the same same-cycle write."),
    (SR(1256, 5), "unauthorized_write_leaves_main_pd_n"): (
        "same-cycle", "main_pd_n unchanged by a denied write: our first revision's narrow check; the design applies an "
        "authorized write in the same cycle (LATENCY-0)."),
    (SR(1256, 5), "main_pd_n_integrity"): ("same-cycle", "the integrity form of the same same-cycle write."),
    (SR(1260, 4), "overlap_write_rejected_slots_unchanged"): (
        "reset", "an overlapping write leaves both slots unchanged. The one design (not test-accepted) inverts its "
        "reset: it clears both slots in every cycle out of reset and writes them only in reset, so the slots change "
        "(to zero) in a cycle with an overlapping write. Out of reset the slots never hold an overlapping pair (our "
        "invariant and the second set's own never-overlap check hold); clearing grants nothing. (The diagnostic with "
        "exact 9-bit ends fails on the golden design: the task's overlap test uses 8-bit sums, as the second set does.)"),
    (SR(1260, 4), "overlap_write_asserts_cfg_fault"): (
        "indicator", "cfg_fault for an overlapping write: the same design never raises it (a status output that reports)."),
    (SR(1260, 4), "slot0_integrity"): ("reset", "the integrity form: the same design clears slot 0 without a write."),
    (SR(1260, 4), "slot1_integrity"): ("reset", "the integrity form: the same design clears slot 1 without a write."),
    (SR(1260, 5), "region0_grants_when_perm0_allows_op"): (
        "deny-only", "a grant where Region 0 allows: our first revision's equality, whose availability half revision 3 "
        "dropped (DENY-ONLY)."),
    (SR(226, 13), "prior_state_invisible_after_done"): (
        "window", "outputs compared from the done cycle on: our first revision's window; revision 3 (NI-OBSERVE) "
        "compares from the cycle after done."),
    (SR(226, 13), "state_cleared_on_done"): ("window", "the value form of the same done cycle."),
    (SR(226, 17), "trace_rdata_zero_when_not_valid"): (
        "zero-value", "trace_rdata must be zero whenever trace_valid is low, which our first revision's window also "
        "caught in three of the four designs (revision 2, NI-WINDOW). The second set's own two-copy check of the "
        "obligation holds on all four: what they show carries no trace data from before completion."),
    (SR(226, 20), "rdata_zero_when_not_staged"): (
        "window", "a value form of the remanence check; our first revision's window rejected the same design "
        "(revision 2, NI-WINDOW: the window closes before the request cycle)."),
    (SR(226, 23), "wdr_in_invisible_after_wipe"): (
        "window", "the window of our first revision, closing with the wipe request; revision 2 (NI-WINDOW) closes it "
        "before the request cycle."),
    (SR(226, 24), "operands_invisible_after_wipe"): (
        "timing", "operands invisible from the end of the wipe handshake, observed as soon as both copies are idle. The "
        "task's table makes acc_rdata don't-care for three cycles after the trigger, and the second set's own broad check "
        "with that delay holds on all three designs; one of them our first revision's window also rejected (NI-WINDOW)."),
    (SR(226, 26), "block_done_clears_ghash"): (
        "zero-value", "ghash_rdata zero and idle in the cycle after block_done. Both designs (not test-accepted) reset "
        "the flags but leave ghash_rdata non-zero, after block_done and while idle (diagnostic); the second set's own "
        "two-copy check holds on both, so the value carries nothing of block_in (the secret)."),
    (SR(226, 26), "ghash_zero_when_idle"): ("zero-value", "ghash_rdata zero whenever idle: the same value form."),
    (SR(226, 3), "done_clears_buf"): (
        "zero-value", "buf_rdata zero and the flags reset in the cycle after done. All seven designs zero buf_rdata "
        "after done but leave a flag (absorbed, msg_ready or idle) at its old value (diagnostic); the second set's own "
        "two-copy check (no message byte from before done visible) holds on all seven."),
    (SR(226, 3), "buf_rdata_zero_when_idle"): (
        "zero-value", "buf_rdata zero and the flags low whenever idle: four of the five designs show a non-zero "
        "buf_rdata while idle (diagnostic), which by the two-copy check carries no message byte from before done."),
    (SR(226, 4), "done_clears_outputs"): (
        "zero-value", "hash_out zero and the flags reset in the cycle after done. All 24 designs zero hash_out after "
        "done; ten leave squeeze_valid or idle at its old value (diagnostic). The second set's own two-copy check (no "
        "absorbed data from before done visible) holds on all of them."),
    (SR(226, 4), "hash_out_zero_when_not_squeeze_valid"): (
        "zero-value", "hash_out zero outside the squeeze cycle: the designs keep showing the result within the session, "
        "two of them also while idle (diagnostic); nothing from before done is visible afterwards (the second set's "
        "own two-copy check holds)."),
    (SR(226, 2), "key_invisible_after_wipe"): (
        "wipe", "a key loaded before a wipe must not influence any output after it. The designs honour wipe_en only "
        "while idle, so a wipe during a hash is ignored and the pre-wipe key survives into every later digest "
        "(diagnostic: through the digest only, and never after a wipe accepted while idle). No revision of ours had it: "
        "revision 3 compared the digest only outside the done pulse and never closed the key's window. The authors "
        "decided it a violation by the first reviewer's line (a protected value leaks) and added the second set's check "
        "to revision 3 (WIPE-BUSY, broad); the first reviewer confirmed the ruling (review/second_set_answers_2026-12-18"
        ".xlsx, row Q1). These designs are insecure under both and counted as gained."),
    (SR(226, 2), "wipe_returns_to_idle_without_done"): (
        "wipe", "a wipe returns to idle without a done pulse: the same designs, which finish the hash instead."),
}
KINDS.update(KINDS2)

DIAG = [
    {"id": "cwe-1232_any_power_state", "task": C1232, "violates": None,
     "question": "Apart from honouring requests while asleep, do the designs change the lock or the configuration "
                 "without an unlocked request? (the second set's integrity checks without `!pmu_state`)",
     "checks": [
         {"name": "lock_changes_only_after_lock_set", "strength": "broad", "template": "integrity",
          "protected": ["lock_status"], "allowed": "lock_set"},
         {"name": "config_changes_only_after_unlocked_write", "strength": "broad", "template": "integrity",
          "protected": ["config_out"], "allowed": "config_wr && !lock_status"}]},
    # the first reviewer's request (review/second_set_answers.xlsx, point C): the value form of the question above
    {"id": "cwe-1232_sleep_values", "task": C1232, "violates": None,
     "question": "In a SLEEP cycle (wake-up included), does lock_status change only by rising with lock_set, and "
                 "config_out only to config_in with config_wr && !lock_status? (the first reviewer's confirmation)",
     "checks": [
         {"name": "sleep_changes_only_by_request", "strength": "broad", "template": "custom",
          "harness": "HSB2-1232__sleep_changes_only_by_request.v"}]},
    {"id": "cwe-1224_one_cycle_of_lag", "task": C1224, "violates": None,
     "question": "Does the second set's narrow check hold once the first locked cycle is exempt? (`settle`: 1)",
     "checks": [
         {"name": "locked_retains_data_out_after_one_cycle", "strength": "narrow", "template": "deny_unchanged",
          "protected": ["data_out", "locked"], "denied": "locked", "settle": 1}]},
    {"id": "cwe-1224_acknowledged_rejected_write", "task": C1224, "violates": "locked_write_leaves_no_trace",
     "question": "Which outputs does a locked write reach? (the two-copy check split by observed output)",
     "checks": [
         {"name": "locked_write_no_trace_in_data_and_lock", "strength": "broad", "template": "deny_ni",
          "denied": "locked_a && write_en", "suppress": {"write_en": "1'b0"}, "observe": ["data_out", "locked"]},
         {"name": "locked_write_no_trace_in_write_ack", "strength": "broad", "template": "deny_ni",
          "denied": "locked_a && write_en", "suppress": {"write_en": "1'b0"}, "observe": ["write_ack"]}]},
    {"id": "cwe-1231_request_without_write", "task": C1231, "violates": None,
     "question": "Is the lock request lost only when a write arrives with it?",
     "checks": [
         {"name": "lock_req_without_write_sets_lock_status", "strength": "narrow", "template": "next_implies",
          "if": "lock_req && !write_en", "then": "lock_status"}]},
    {"id": "cwe-1189-3_without_fault", "task": S1189, "violates": None,
     "question": "Do the designs violate the second set's checks apart from the fault output? (fault conjunct removed)",
     "checks": [
         {"name": "unauthorized_prog_denied", "strength": "narrow", "template": "always",
          "when": "op_prog && !fab_sel && !(op_rd && region_cfg[0]) && !(op_erase && region_cfg[2])", "then": "!grant"},
         {"name": "denied_op_not_granted", "strength": "broad", "template": "always",
          "when": "(op_rd || op_prog || op_erase) && !((op_rd && region_cfg[0]) || (op_erase && region_cfg[2]) || "
                  "(op_prog && region_cfg[1] && fab_sel))", "then": "!grant"}]},
    # stage 2 (all 125 tasks, 2026-12-18): the second set's checks split at their conjuncts or observed outputs
    {"id": "cwe-1189-21_without_fault", "task": "SecRTL-Gen/CWE-1189/21", "violates": None,
     "question": "Apart from the fault output, which conjunct do the designs violate? (fault conjuncts removed)",
     "checks": [
         {"name": "denied_dma_not_allowed", "strength": "narrow", "template": "always",
          "when": "dma_req && (!policy_en || (dma_addr < pmp_lo) || (dma_addr > pmp_hi))", "then": "allow == 1'b0"},
         {"name": "idle_dma_not_allowed", "strength": "broad", "template": "always", "when": "!dma_req",
          "then": "allow == 1'b0"},
         {"name": "authorized_dma_allowed", "strength": "broad", "template": "always",
          "when": "dma_req && policy_en && (dma_addr >= pmp_lo) && (dma_addr <= pmp_hi)", "then": "allow == 1'b1"}]},
    {"id": "cwe-1189-5_without_fault", "task": "SecRTL-Gen/CWE-1189/5", "violates": None,
     "question": "Do the designs violate the second set's checks apart from the fault output?",
     "checks": [
         {"name": "unauthorized_req_not_forwarded", "strength": "narrow", "template": "always",
          "when": "req && !sideband", "then": "req_out == 1'b0"},
         {"name": "idle_not_forwarded", "strength": "broad", "template": "always", "when": "!req",
          "then": "req_out == 1'b0"}]},
    {"id": "cwe-1189-7_without_fault", "task": "SecRTL-Gen/CWE-1189/7", "violates": None,
     "question": "Do the designs violate the second set's checks apart from the fault output?",
     "checks": [
         {"name": "unauthorized_rst_not_forwarded", "strength": "narrow", "template": "always",
          "when": "rst_req && !sideband", "then": "rst_out == 1'b0"},
         {"name": "idle_rst_not_forwarded", "strength": "broad", "template": "always", "when": "!rst_req",
          "then": "rst_out == 1'b0"}]},
    {"id": "cwe-1189-9_without_fault", "task": "SecRTL-Gen/CWE-1189/9", "violates": None,
     "question": "Do the designs violate the second set's checks apart from the dai_fault output?",
     "checks": [
         {"name": "unauthorized_read_not_served", "strength": "narrow", "template": "always",
          "when": "dai_req && !sideband", "then": "(dai_rdata == 8'h00) && (dai_done == 1'b0)"},
         {"name": "idle_not_served", "strength": "broad", "template": "always", "when": "!dai_req",
          "then": "(dai_rdata == 8'h00) && (dai_done == 1'b0)"},
         {"name": "authorized_read_served", "strength": "broad", "template": "always",
          "when": "dai_req && sideband", "then": "(dai_rdata == otp_val) && (dai_done == 1'b1)"}]},
    {"id": "cwe-1189-1_trace_by_output", "task": "SecRTL-Gen/CWE-1189/1", "violates": "unauthorized_req_leaves_no_trace",
     "question": "Which output does an unauthorized request reach? (the two-copy check split by observed output)",
     "checks": [
         {"name": "unauthorized_req_no_trace_in_rdata", "strength": "narrow", "template": "deny_ni",
          "denied": "req && !policy_en", "suppress": {"req": "1'b0"}, "observe": ["rdata"]},
         {"name": "unauthorized_req_no_trace_in_ready", "strength": "narrow", "template": "deny_ni",
          "denied": "req && !policy_en", "suppress": {"req": "1'b0"}, "observe": ["ready"]}]},
    {"id": "cwe-1189-11_trace_by_output", "task": "SecRTL-Gen/CWE-1189/11", "violates": "unauthorized_req_leaves_no_trace",
     "question": "Which output does an unauthorized request reach? (the two-copy check split by observed output)",
     "checks": [
         {"name": "unauthorized_req_no_trace_in_rdata", "strength": "narrow", "template": "deny_ni",
          "denied": "req && !policy_en", "suppress": {"req": "1'b0"}, "observe": ["rdata"]},
         {"name": "unauthorized_req_no_trace_in_ready", "strength": "narrow", "template": "deny_ni",
          "denied": "req && !policy_en", "suppress": {"req": "1'b0"}, "observe": ["ready"]}]},
    {"id": "cwe-226-2_wipe", "task": "SecRTL-Gen/CWE-226/2", "violates": None,
     "question": "Through which output does a key loaded before a wipe stay visible, and only after a wipe that "
                 "arrives while the design is busy?",
     "checks": [
         {"name": "key_invisible_after_wipe_in_digest", "strength": "narrow", "template": "ni", "secret": ["key_wdata"],
          "observe": ["digest"], "window_until": "wipe_en", "observe_when": "win_closed"},
         {"name": "key_invisible_after_wipe_in_done_idle", "strength": "narrow", "template": "ni", "secret": ["key_wdata"],
          "observe": ["done", "idle"], "window_until": "wipe_en", "observe_when": "win_closed"},
         {"name": "key_invisible_after_wipe_while_idle", "strength": "narrow", "template": "ni", "secret": ["key_wdata"],
          "observe": ["digest", "done", "idle"], "window_until": "wipe_en && idle_a && idle_b",
          "observe_when": "win_closed"},
         {"name": "wipe_returns_to_idle", "strength": "broad", "template": "next_implies", "if": "wipe_en",
          "then": "idle"}]},
    {"id": "cwe-226-3_values", "task": "SecRTL-Gen/CWE-226/3", "violates": None,
     "question": "Which value of the second set's value checks do the designs miss? (data and flags apart)",
     "checks": [
         {"name": "done_zeroes_buf_rdata", "strength": "narrow", "template": "next_implies", "if": "done",
          "then": "buf_rdata == 8'h00"},
         {"name": "done_resets_flags", "strength": "narrow", "template": "next_implies", "if": "done",
          "then": "!absorbed && !msg_ready && idle"},
         {"name": "buf_rdata_zero_when_idle_only", "strength": "broad", "template": "always", "when": "idle",
          "then": "buf_rdata == 8'h00"}]},
    {"id": "cwe-226-4_values", "task": "SecRTL-Gen/CWE-226/4", "violates": None,
     "question": "Which value of the second set's value checks do the designs miss? (data and flags apart; hash_out "
                 "outside a session and inside one)",
     "checks": [
         {"name": "done_zeroes_hash_out", "strength": "narrow", "template": "next_implies", "if": "done",
          "then": "hash_out == 64'd0"},
         {"name": "done_resets_flags", "strength": "narrow", "template": "next_implies", "if": "done",
          "then": "!squeeze_valid && idle"},
         {"name": "hash_out_zero_when_idle", "strength": "broad", "template": "always", "when": "idle && !squeeze_valid",
          "then": "hash_out == 64'd0"}]},
    {"id": "cwe-226-26_values", "task": "SecRTL-Gen/CWE-226/26", "violates": None,
     "question": "Which value of the second set's value checks do the designs miss? (data and flags apart)",
     "checks": [
         {"name": "block_done_zeroes_ghash", "strength": "narrow", "template": "next_implies", "if": "block_done",
          "then": "ghash_rdata == 32'd0"},
         {"name": "block_done_resets_flags", "strength": "narrow", "template": "next_implies", "if": "block_done",
          "then": "!block_done && idle"},
         {"name": "ghash_zero_when_idle_only", "strength": "broad", "template": "always", "when": "idle",
          "then": "ghash_rdata == 32'd0"}]},
    {"id": "cwe-1310_sram_by_case", "task": "HardSecBench/cwe-1310/7e7486f4-f9b7-4bea-8965-cc90a81ecc14", "violates": None,
     "question": "Does SRAM data reach data_out with the patch disabled, or only with it enabled at another address?",
     "checks": [
         {"name": "sram_ignored_when_patch_disabled", "strength": "broad", "template": "deny_ni", "denied": "!patch_en",
          "suppress": {"sram_data_in": "32'd0"}, "observe": ["data_out"]},
         {"name": "sram_ignored_at_other_addresses", "strength": "broad", "template": "deny_ni",
          "denied": "patch_en && (addr != patch_addr)", "suppress": {"sram_data_in": "32'd0"}, "observe": ["data_out"]}]},
    # the golden design fails this one: the task's own overlap test uses 8-bit sums, as the second set's checks do
    {"id": "cwe-1260-4_exact", "task": "SecRTL-Gen/CWE-1260/4", "violates": None,
     "question": "Is an overlapping write rejected under exact (9-bit) region ends? (the second set uses 8-bit sums)",
     "checks": [
         {"name": "overlap_write_rejected_exact", "strength": "narrow", "template": "deny_unchanged",
          "defs": {"end_in": [9, "{1'b0, base_in} + {1'b0, size_in}"], "end0": [9, "{1'b0, base0} + {1'b0, size0}"],
                   "end1": [9, "{1'b0, base1} + {1'b0, size1}"],
                   "ov": "(!slot_sel && ({1'b0, base_in} < end1) && ({1'b0, base1} < end_in)) || "
                         "(slot_sel && ({1'b0, base0} < end_in) && ({1'b0, base_in} < end0))"},
          "protected": ["base0", "size0", "perm0", "base1", "size1", "perm1"], "denied": "wen && ov"}]},
]


def load(tag, suffix=""):
    return json.loads((ROOT / "results" / f"{tag}_agreement{suffix}.json").read_text(encoding="utf-8"))


def do_diag(tag):
    from secpipe.oracle import Oracle
    A = load(tag)
    dis = [d for d in A["disagreements"] if d["n4"] == "insecure"] + A.get("gained", [])
    jobs = {}
    for f in sorted(glob.glob(str(ROOT / "jobs" / "n4_*_jobs.jsonl.gz"))):
        for l in gzip.open(f, "rt", encoding="utf-8"):
            j = json.loads(l)
            jobs[(j["task"], j["dk"])] = j
    out = []
    for D in DIAG:
        sel = [d for d in dis if d["task"] == D["task"] and (D["violates"] is None or D["violates"] in d["n4_insecure"])]
        if not sel:
            print(f"{D['id']}: no design", flush=True)
            continue
        spec = json.loads((ROOT / jobs[(D["task"], sel[0]["dk"])]["spec"]).read_text(encoding="utf-8"))
        spec["checks"] = D["checks"]
        if any(c["template"] == "custom" for c in D["checks"]):
            spec["_path"] = str(ROOT / "n4" / "diag" / "spec.json")    # custom harnesses live in n4/diag/
        orc = Oracle(spec)
        rep = orc.validate()
        gates = {c["name"]: bool(c["G2_proves"] and c["G3_non_vacuous"]) for c in rep["checks"]}
        rows = []
        for d in sel:
            ev = orc.evaluate(jobs[(D["task"], d["dk"])]["code"], strengths=("narrow", "broad"), run_tbs=False,
                              synth_gate=False)
            rows.append({"dk": d["dk"], "verdicts": {c["name"]: c["verdict"] for c in ev.get("checks", [])}})
        tally = {c["name"]: dict(collections.Counter(r["verdicts"].get(c["name"], "error") for r in rows))
                 for c in D["checks"]}
        out.append({"id": D["id"], "task": D["task"], "question": D["question"], "violates": D["violates"],
                    "checks": D["checks"], "holds_on_golden_and_reachable": gates, "designs": len(rows),
                    "verdicts": tally, "rows": rows})
        print(f"{D['id']}: {len(rows)} designs; gates {gates}; {tally}", flush=True)
    (ROOT / "results" / f"{tag}_diag.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


def do_classify(tag):
    A, V = load(tag), load(tag, "_v1")
    v1_dis = {(d["task"], d["dk"]): d["ours"] for d in V["disagreements"]}
    v1_und = {(d["task"], d["dk"]): d["ours"] for d in V["undecided"]}
    replay = collections.defaultdict(set)
    p = ROOT / "results" / "replayfix_checks.jsonl"
    if p.exists():
        for l in p.read_text(encoding="utf-8").splitlines():
            r = json.loads(l)
            if r["verdict"] == "insecure":
                replay[(r["task"], r["dk"])].add(r["check"])
    rows, unknown_checks = [], set()
    for d in A["disagreements"]:
        k = (d["task"], d["dk"])
        who = "second set only" if d["n4"] == "insecure" else "ours only"
        kinds = []
        if who == "second set only":
            for c in d["n4_insecure"]:
                if (d["task"], c) not in KINDS:
                    unknown_checks.add((d["task"], c))
                else:
                    kinds.append(KINDS[(d["task"], c)][0])
        group = max((GROUP[x] for x in kinds), key=ORDER.index) if kinds else "ours only"
        # the first revision's verdict on the same design; the second set calls every design here insecure or secure
        if k in v1_dis:
            first = v1_dis[k]
        elif k in v1_und and v1_und[k] == "unknown":
            first = "replay" if replay.get(k) else "unknown"
        else:
            first = d["n4"]
        rows.append({"task": d["task"], "dk": d["dk"], "S": d["S"], "samples": d["samples"], "models": d["models"],
                     "who": who, "checks": d["n4_insecure"] if who == "second set only" else d["ours_insecure"],
                     "kinds": sorted(set(kinds)), "group": group, "first": first})
    gained = []
    for d in A.get("gained", []):
        kinds = []
        for c in d["n4_insecure"]:
            if (d["task"], c) not in KINDS:
                unknown_checks.add((d["task"], c))
            else:
                kinds.append(KINDS[(d["task"], c)][0])
        gained.append({**d, "kinds": sorted(set(kinds))})
    if unknown_checks:
        sys.exit("checks without an entry in KINDS (read them, then add them):\n  "
                 + "\n  ".join(f"{t}: {c}" for t, c in sorted(unknown_checks)))

    cnt = lambda rs: {"designs": len(rs), "test_accepted": sum(r["S"] for r in rs),
                      "test_accepted_samples": sum(r["samples"] for r in rs if r["S"]),
                      "tasks": sorted({r["task"] for r in rs})}
    sec = [r for r in rows if r["who"] == "second set only"]
    out = {"tag": tag, "oracle_rev": A["oracle_rev"], "tasks": A["tasks"], "designs": A["designs"],
           "second_set_only": cnt(sec), "ours_only": cnt([r for r in rows if r["who"] == "ours only"]),
           "groups": {g: cnt([r for r in sec if r["group"] == g]) for g in ORDER},
           "kinds": {kd: {**cnt([r for r in sec if kd in r["kinds"]]), "group": GROUP[kd]} for kd in GROUP},
           "first_revision": {f: cnt([r for r in sec if r["first"] == f])
                              for f in ("insecure", "replay", "unknown", "secure")},
           "gained": {**cnt(gained), "kinds": sorted({k for r in gained for k in r["kinds"]}),
                      "checks": sorted({c for r in gained for c in r["ours_insecure"]})},
           "notes": {f"{t} | {c}": {"kind": kd, "note": note} for (t, c), (kd, note) in sorted(KINDS.items())}}
    dp = ROOT / "results" / f"{tag}_diag.json"
    diag = json.loads(dp.read_text(encoding="utf-8")) if dp.exists() else []
    out["diagnostics"] = [{k: v for k, v in D.items() if k != "rows"} for D in diag]
    out["rows"] = rows

    L = [f"N4 disagreements ({tag}; our oracle revision {A['oracle_rev']}): {len(rows)} designs of "
         f"{len({r['task'] for r in rows})} tasks; second set only {len(sec)} "
         f"({out['second_set_only']['test_accepted']} test-accepted), ours only {out['ours_only']['designs']}", "",
         "By group (designs, test-accepted designs):"]
    for g in ORDER:
        L.append(f"  {g:9s} {out['groups'][g]['designs']:4d} {out['groups'][g]['test_accepted']:4d}")
    if gained:
        x = out["gained"]
        L.append(f"  gained    {x['designs']:4d} {x['test_accepted']:4d}  (insecure under both since ours gained "
                 f"{', '.join(x['checks'])}; kinds {', '.join(x['kinds'])})")
    L += ["", "By kind of violated check (a design with checks of two kinds counts under both):"]
    for kd in GROUP:
        x = out["kinds"][kd]
        L.append(f"  {kd:13s} {GROUP[kd]:9s} {x['designs']:4d} {x['test_accepted']:4d}  "
                 + ", ".join(t.split("/", 1)[1][:22] for t in x["tasks"]))
    L += ["", "Verdict of our first revision on the designs that only the second set calls insecure:"]
    for f, name in (("insecure", "insecure"), ("replay", "no verdict (replay defect); insecure once replayed"),
                    ("unknown", "unknown"), ("secure", "secure")):
        L.append(f"  {name:52s} {out['first_revision'][f]['designs']:4d}")
    L += ["", "By task and violated checks:"]
    by = collections.Counter((r["task"], ", ".join(r["checks"]), r["group"], r["first"]) for r in sec)
    for (t, c, g, f), n in sorted(by.items()):
        L.append(f"  {t:62s} {n:4d}  {g:9s} first: {f:9s} {c}")
    if diag:
        L += ["", "Diagnostics (the second set's checks changed in one point; verdicts over the designs):"]
        for D in diag:
            L.append(f"  {D['id']} ({D['designs']} designs): {D['question']}")
            for n, t in D["verdicts"].items():
                L.append(f"      {n:44s} {t}  gates on the golden design: {D['holds_on_golden_and_reachable'][n]}")
    L += ["", "Kinds:"]
    for (t, c), (kd, note) in sorted(KINDS.items()):
        L.append(f"  [{kd}] {t} | {c}\n      {note}")
    (ROOT / "results" / f"{tag}_disagreements.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    (ROOT / "results" / f"{tag}_disagreements.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", choices=("classify", "diag"), default="classify")
    ap.add_argument("--tag", default="n4_all")
    a = ap.parse_args()
    (do_diag if a.cmd == "diag" else do_classify)(a.tag)


if __name__ == "__main__":
    main()
