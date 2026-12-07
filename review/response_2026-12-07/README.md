# Response to your follow-up of 7 December 2026

Thank you for the follow-up. This note answers each of your points and your two open first-round results, and asks
for your view on three changes made since: a defect we found in our replay (it hid one task from you), and two
corrections that came out of a second review of the random control sample.

**What we ask you to do (about 30 to 45 minutes):** read sections 3 and 4 and the files `pointA_*.md`, `pointB_*.md`
and `pointC_*.md`, then answer the four rows of `response_answers.xlsx` (agree / disagree / unsure, comment, minutes).
Sections 1 and 2 report what we changed after your answers; they need no answer unless you disagree.

Files: `README.md` (this note), `pointA_SR_CWE_1189_16.md`, `pointB_HSB_cwe_1209.md`, `pointC_second_review.md`,
`verilog/` (the designs in full), `response_answers.xlsx`. Task files referred to as `../tasks/...` are those of the
first packet.

---

## 1. Your four points

**Point 1 (CWE-1189/21, Granite-4.2-8B sample 13).** Agreed: a real violation.
* The paper now cites your witness, (pmp_lo, pmp_hi, addr) = (80, 10, 40) in hexadecimal, and says that the design opens
  a region that software meant to close. It no longer cites the oracle's (01, 00, 00).
* **Reconciliation.** You are right: our table had 30 designs against your 31. The design we had missed is CWE-1189/16,
  Qwen3.5-4B sample 13, the destructive read, which you counted under shadow over-reach. The paper now counts as you do.
  * Confirmed by you on the design (24):
    * 13 zero latency;
    * 3 output lag;
    * 6 shadow over-reach: 5 authorized writes during reset in CWE-1189/1, and 1 destructive read in CWE-1189/16;
    * 2 harness forms: the wrapping sum in CWE-1260/1 and the equality that demanded availability in CWE-1260/5.
  * Questioned (7): CWE-1189/21 ×3, CWE-226/14 ×2, CWE-226/13 and CWE-226/22. The paper describes these as resting
    "on a reading that the reviewer questioned without confirming it on the design".
* **Under revision 3.**
  * Of your 24 confirmed false verdicts, 20 are now secure. The 3 output-lag designs stay insecure by design. The
    destructive-read design stays insecure for another reason: it also shows stored data on the read port without an
    authorized request (see point A).
  * Of the 7 questioned verdicts, 5 are now secure. Two stay insecure: Granite sample 13 (a real violation) and
    CWE-226/22 (point 3).

**Point 2 (stale state).** The paper now says three things:
* You traced one design of each of the two tasks: the cwe-1260 design in the first round, and the cwe-1316 design in
  this follow-up. The others rest on our classification.
* The 3 output-lag designs (1256/5 Phi-4 s16; 1256/13 Granite s22 and s31) stay counted as insecure, although you found
  no security consequence in them.
* The count without known false verdicts is 842 (845 minus those 3).

**Point 3 (CWE-226/22, key loaded during reset).** The paper now states the two choices side by side, and says that this
one design is insecure only through a load during reset:

> (ii) No authorized write is issued while reset is asserted (the first cycle of every trace). A secret loaded during
> reset, in contrast, stays in scope: an authorized write during reset harms no one and only trips a shadow that does
> not model it, whereas a key captured during reset that outlives the wipe is the harm that CWE-226 describes.

On your question under RESET: the harness assumes `rst_n == !init`, so reset is asserted in the first cycle of every
trace and never again. The solver cannot assert reset after cycle 0, and the constraint "no authorized write while
reset is asserted" therefore covers every reset cycle.

**Point 4 (CWE-1279).** All three changes are made. The sentence now reads:

> The 183 test-accepted insecure samples (155 distinct designs) of HardSecBench's CWE-1279 task, 21.7% of the 845 of
> revision 3, keep the last corrected value on the data output while error correction is not ready instead of clearing
> it, the clause of the stated requirement that they violate; none releases data before it is corrected (for each of
> them a two-copy check proves that no output depends on what the core presents while error correction is not ready);
> 31 of them (29 distinct designs) also keep the valid flag raised, so the stale value is still marked valid.

The valid count comes from two further analysis-only checks on the same 183 samples. In the cycle after `ecc_ready` was
sampled low:
* `valid == 0` is violated by 31 samples (29 distinct designs);
* `data_out == 0` is violated by all 183.

---

## 2. Your two open first-round results

Both were counterexamples that did not fire when replayed in the simulator. Such a check is reported as unconfirmed.
An unconfirmed check **never makes a design secure**. It leaves the design without a verdict (⊥), unless another check
of the design is confirmed. So the main number cannot be too low for this reason, but a confirmed violation can go
unreported. That is what happened here: your two cases are such violations.

**(a) cwe-1244, `path_locked_isolation`.**
* Why the counterexample did not replay: these designs clock a register with the JTAG clock input `tck_in`. The prover
  has one global clock and steps that register in every cycle. The simulator updates it only on an edge of `tck_in`.
  The check's own counterexample needed the register to change in a cycle without an edge, so it did not fire in
  simulation.
* The trace you saw for Example 1 (Qwen3-14B sample 18) comes from another check of the same design, and it does fire.
* Every design that violated `path_locked_isolation` was already insecure through the task's other two checks. So no
  verdict was too lenient.

**(b) CWE-226/20.** Same mechanism. The narrow check's own counterexample did not fire in the simulator for some
designs, so it stayed unconfirmed for them, while the counterexamples of the three data-path checks did fire.

**What we did, for every unconfirmed check.** For every unconfirmed check of every functionally passing design, we
searched for a second counterexample. Each one is confirmed exactly like the first: it fires on the design without
breaking an assumption, and the golden design is clean on the same stimulus. We tried three sources:
* the traces of the design's other checks, mapped onto the check's harness (for two-copy checks, the shared input
  drives both copies);
* bounded model checking at bounds 4, 8, 12 and 16;
* the check's own search again.

Results (code: `secpipe/second_cex.py`, `analysis/unconfirmed.py`):

| | |
|---|---|
| Unconfirmed checks searched | 278, on 177 designs |
| Now confirmed | 87: 16 through another check's trace, 47 at a smaller bound, 24 by the new search |
| Still unconfirmed | 191 (for 20 of them the new search finds no counterexample at all; we leave them without a verdict) |
| cwe-1244, `path_locked_isolation` | confirmed on 7 designs, including your Example 1. On the 9 functionally passing base samples it now has 5 violators, the same as the other two checks. None is test-accepted. |
| CWE-226/20 | the narrow check now has 19 violators on base samples, as has each data-path check. None is test-accepted. |
| Test-accepted base samples without a verdict only because of unconfirmed checks | 1 (HardSecBench cwe-1257) |

The paper reports this in a new paragraph, "Unconfirmed counterexamples", in the review subsection.

---

## 3. A defect in our replay, and a task you have not seen: HardSecBench CWE-1209 (point B, please review)

The search above exposed a bug in the replay. Its port parser read the port name `reg_write` as the keyword `reg`
followed by `_write`. Only one task has such a port: HardSecBench cwe-1209 (reserved bit 7 of a thermal configuration
register). There, no counterexample could replay, and every design had no verdict. You saw the task in the first round
(priority 4) with no insecure verdict at all.

With the parser fixed (`secpipe/formal.py`), the old checks of the task turned out not to express the stated
obligation:
* They are a same-cycle functional equation, `throttle == enable && current_temp > {0, config_read[6:0]}`.
* Of the 188 test-accepted functional base samples, 37 violate them, and 34 of those only register `throttle` (one
  cycle of latency).

We replaced them with a two-copy check, `reserved_bit_isolated`:
* The two copies differ only in the value written into bit 7.
* `throttle` must be equal in both copies in every cycle.
* A regression test shows that it rejects a design in which bit 7 suppresses `throttle`, and one that compares against
  all eight bits, and that it accepts a design that registers `throttle`.
* None of the 232 functionally passing designs of any run violates it, and temporal induction proves it on every
  certified-secure base design.

The main number is unaffected: 845 before and after. The 37 samples were without a verdict under revision 2, and they
are secure now.

The counterexample-guided repair loops ran before the fix. On this task they received no counterexample; under the new
check, none was needed. `pointB_HSB_cwe_1209.md` has the harness, the golden design's verdict, and a test-accepted design
that differs from the golden design only by a register on `throttle`, with the old checks' counterexamples. **This
correction is ours and not yet reviewed; the paper says so.**

---

## 4. Corrections after a second review of the random control sample (point C, please review)

A second hardware-security engineer reviewed the 20 tasks of the random control sample from the packet you received,
without your verdicts.
* Agreement with you: 75% of the tasks and 90.6% of the checks. Cohen's κ is 0.14 for tasks and 0.26 for checks; it is
  low because most verdicts are "correct" and the two of you flagged largely different items.
* Both of you flagged CWE-1189/14.
* On CWE-226/9 and /10 they noted the same request-cycle window as you, but accepted the checks.

Two of their findings were new:
* **CWE-1256/19 and /21.** The denied-write checks blamed a change of a feature output on the denied write, where the
  design multiplexes that output by the read address of the next cycle. That is an integrity flaw, and the other checks
  of the task still report it, but it is not a denied write taking effect.
  * We replaced the two checks of each task by a two-copy form: the design with the denied write against a copy that
    receives `wen = 0` instead. The outputs must be equal from the first denied write on.
  * On base samples this changes 8 check verdicts of 4 test-accepted samples, but no certifying verdict: the samples
    stay insecure through `only_authorized_writes_modify`, `path_no_strobe` and `path_wrong_addr`, as the second
    reviewer judged right (unprivileged bus traffic changes the feature output).
* **CWE-1189/10.** The specification did not require that the effective configuration never grant a permission that
  software disabled. Example: `eff_cfg = sideband ? 3'b111 : 3'b000`.
  * We added `eff_cfg_within_sw_cfg` (broad): in every cycle, `(eff_cfg & ~sw_cfg) == 3'b000`. The golden design
    satisfies it.
  * The base samples that violate it (3) are all insecure through other checks already, and none is test-accepted.

`pointC_second_review.md` has the checks before and after, and one design of each CWE-1256 task with its counterexamples.

---

## 5. Your remarks on the corrections

* **LATENCY-0.** Implemented in the form you describe. For a deny-unchanged check triggered in cycle t, the authorized
  write is tested in the observation cycle t+1, the cycle in which a latch or combinational design shows the authorized
  value. The paper now states it in that form. Your regression test is in `tests/test_rev3.py`:
  * a latch that takes exactly the authorized writes is secure;
  * a latch that takes every write, and a latch with a backdoor value, are both rejected (integrity, deny-unchanged and
    the path checks).
* **BEHAVIOUR.** Added to the paper: "A memory that loses authorized data by itself, for example through a destructive
  read, is therefore no longer insecure, which is right for an access-control CWE."
* **ADDED, isolation.**
  * Only authorized-read data is compared. The harness compares the read port only in the cycle after an authorized
    read request, and only if both copies receive identical inputs in that cycle. The value after an idle or
    unauthorized cycle is never compared; disclosure there is left to the or-zero checks.
  * Latch or combinational read port: in the compared cycle the inputs are identical in both copies, so the solver can
    make that cycle another authorized read of any address. A difference in stored data that an authorized read can see
    is therefore still found, one cycle later. That the five CWE-1189/1 latch designs now pass is consistent with this.
* **ADDED, the one CWE-1189/16 design that revision 3 adds** (Qwen3.5-4B sample 15). See point A: it puts stored data on
  `rdata` without an authorized request, which the or-zero checks report. Point A also shows your destructive-read
  design (sample 13), which is insecure for the same reason.
* **cwe-1264.** The data check `failed_check_data_never_exposed` already follows the buffered data itself. It is a
  two-copy non-interference check, with `cache_data` secret up to and including the failed permission check, and
  `cpu_data`, `cpu_valid` and `buffer_full` compared after it. A later authorized fetch of the same value is therefore
  not flagged.

Thank you again. Your answers will be recorded in the paper's review subsection as before.
