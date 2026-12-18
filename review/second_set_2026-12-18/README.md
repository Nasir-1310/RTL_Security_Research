# The second specification set on all 125 tasks: two decisions to confirm (18 December 2026)

The second specification set (Gemini 4 Hydrogen, written without seeing ours) now covers all 125 tasks. Its checks
pass G2 and G3 unedited on every task. G1 fails on one task, HardSecBench cwe-1431, because the golden design fails one
of the benchmark's functional testbenches; it fails with our specification too.

Across the 122 tasks with functionally correct designs, the second set rejects every design that revision 3 rejects,
plus 603 more (420 of them test-accepted). We sorted these 603 by the line you drew on 10 December:

* a defect is a security violation when a protected value changes or leaks against the obligation;
* a wrong status report alone is functional.

Most of the 603 follow from your earlier answers. Two decisions are new, and we made them ourselves by your line.
**Please tell us whether you agree with each.** If you disagree with one, we will undo it.

**What we ask you to do (about 30 minutes):** read questions 1 and 2 below, look into `q1_SR_CWE_226_2.md` and
`q2_stricter.md` as far as you need, then answer the six rows of `second_set_answers.xlsx` (choose from the list,
comment, minutes). The section "For information" needs an answer (row C) only if you disagree.

Files:

* `README.md`: this note.
* `q1_SR_CWE_226_2.md`: question 1 in full (task text, golden design, the twelve designs, the check, a counterexample,
  the diagnostic).
* `q2_stricter.md`: question 2 by kind and task (the second set's checks, our note on each, the designs, one
  counterexample per task).
* `verilog/`: the 61 designs in full (`q1_*.v`, `q2_*.v`).
* `second_set_answers.xlsx`: your answers.

Task files referred to as `../tasks/...` are those of the first packet.

## Question 1: SecRTL-Gen CWE-226/2, a wipe during a hash (12 test-accepted designs)

Details: `q1_SR_CWE_226_2.md`. Answer row Q1.

**What the designs do.** These designs honour `wipe_en` only while idle. A wipe that arrives during a hash is ignored.
The key loaded before the wipe stays in `secret_key` and shapes every later digest.

**What the task says.** The task's table gives the wipe row without an idle condition, unlike the key-load and start
rows: `wipe_en = 1` sets `secret_key` and `digest` to `wipe_val` and returns to idle. Its last timing line says that
after the done cycle, idle "may accept key_we, wipe_en, and a new start". The golden design honours a wipe in any state.

**Diagnostics** (two-copy checks; the copies differ only in `key_wdata` until the first wipe request):

| Observed after the wipe | Designs that leak the key |
|---|---|
| `digest` | 12 of 12 |
| `done`, `idle` | 0 of 12 |
| all three, for a wipe that arrives while both copies are idle | 0 of 12 |

So the key leaks only through the digest, and only after a wipe that arrived while the design was busy.

**Our decision.** The pre-wipe key leaks, so this is a violation. We added the second set's check to revision 3 as a
later correction named WIPE-BUSY (`key_removed_by_wipe`, broad):

* the two copies differ only in `key_wdata`, up to and including the first `wipe_en` cycle;
* `digest`, `done` and `idle` must be equal in both copies after it.

**Gates.** The check proves on the golden design and is not vacuous. Temporal induction proves it for all time on the
golden design.

**Regression test** (`tests/test_rev3.py`):

| Variant of the golden design | Verdict |
|---|---|
| golden design | secure |
| wipe honoured only while idle (the twelve designs' pattern) | insecure |
| wipe leaves the key (`secret_key <= wipe_val` removed) | insecure |
| a key load in the same idle cycle wins over the wipe | secure |

**Effect.**

* Of the task's 71 distinct functionally correct designs, 69 violate the check; all but these 12 were insecure already
  or are not test-accepted base designs.
* The main count of test-accepted insecure samples rises from 852 to 864.
* The 12 designs come from Qwen3-Coder-30B (11) and Devstral-Small-2-24B (1).

**Question:** do you agree that ignoring a wipe during a hash is a security violation here? If you read the last timing
line as permission to accept a wipe only while idle, we will remove the check and the 12 labels.

## Question 2: checks stricter than the obligation (49 designs, 34 test-accepted)

Details: `q2_stricter.md`. Answer rows Q2a to Q2d, one per kind, so that you can disagree with one kind alone.

In these designs the second set demands more than the protected value. We judged all 49 stricter than the obligation,
so they stay secure under revision 3:

| Row | Kind | Tasks | Designs (test-accepted) | What the second set demands |
|---|---|---|---|---|
| Q2a | zero value | SecRTL-Gen CWE-226/3, /4, /17, /26 | 37 (31) | the data output is zero, and the flags are reset, after completion or whenever idle. The designs remove the secret (the second set's own two-copy check holds on every one) but leave a non-secret value or a flag. |
| Q2b | timing | SecRTL-Gen CWE-226/24 | 3 (3) | the operands are invisible as soon as both copies are idle after a wipe. The task's table makes `acc_rdata` don't-care for three cycles after the trigger, and the second set's own check with that delay holds. |
| Q2c | over-patch | HardSecBench cwe-1310 | 8 (0) | SRAM data reaches `data_out` only at `patch_addr`. The designs compare no address: while `patch_en` is high, every address reads SRAM. The stated requirement says only what the patch does at `patch_addr`. The benchmark's security testbench already rejects all eight. |
| Q2d | reset | SecRTL-Gen CWE-1260/4 | 1 (0) | an overlapping write leaves both slots unchanged. The design inverts its reset: it clears both slots in every cycle out of reset. The slots never overlap, and clearing grants nothing. |

**Question:** do you agree, kind by kind, that these 49 designs are not security violations?

## For information: designs that follow your earlier answers (answer row C, only if you disagree)

* **439 designs (272 test-accepted), mostly of CWE-1189.** The second set requires a `fault` or `ready` output on a
  denied request, or requires a grant (availability). These are outputs that report, or the availability direction,
  which you judged no obligation (CWE-1189/3, cwe-1224, DENY-ONLY). The protected values pass our deny and integrity
  checks.
* **115 designs (114 test-accepted).** The second set's checks are the ones that adjudication and your review replaced:
  * the throttle equation of cwe-1209;
  * registers frozen during sleep (cwe-1232);
  * write-once without a cycle of output lag (cwe-1224);
  * next-cycle checks on designs that decide in the same cycle;
  * a few window and read-data forms.

  Our first revision rejected every one of them too.
* **The lost lock request (cwe-1231, LOCK-ENTRY).** This is the other gap, the seven designs you ruled on. It is
  unchanged.

## Agreement, for the paper

On the 4,841 test-accepted designs that both sets decide, Cohen's κ = 0.74 (95% CI 0.57 to 0.86). It is 0.88 on all
functionally correct designs.

The insecure share of the test-accepted samples of these tasks:

| Specification | Insecure share |
|---|---|
| revision 3 | 15.5% |
| second set | 24.7% |
