# A short question on eight designs (9 December 2026)

Thank you for your answers of 7 December. All four are now in the paper.

Since then we have compared our oracle with a second specification set. Another model, Gemini 4 Hydrogen, wrote it
for 33 of our tasks: the 20 tasks of the random control sample, and 13 HardSecBench tasks taken in order of CWE number
(its usage limit ended there). It worked from the same inputs and template language as we did, without seeing our
specifications. Nobody has edited or adjudicated its checks; all of them pass gates G1 to G3. On the 3,129
functionally correct designs of these tasks:

* the second set calls insecure every design that our revision 3 calls insecure (2,047 designs);
* it calls 115 more designs insecure; the benchmark's security testbench accepts 109 of them.

For 107 of these 115 designs, the cause is a check that you have already judged (section 3). That leaves eight
designs on which nobody has ruled, and we ask for your view on them.

**What we ask you to do (about 20 minutes):** read sections 1 and 2 and the files `pointA_HSB_cwe_1231.md` and
`pointB_HSB_cwe_1224.md`, then answer the four rows of `second_set_answers.xlsx` (choose from the list, comment,
minutes). Section 3 needs no answer unless you disagree.

Files: `README.md` (this note), `pointA_HSB_cwe_1231.md`, `pointB_HSB_cwe_1224.md`, `verilog/` (the designs in full),
`candidate/` (the harness of the check that we propose in point A, and its verdicts), `second_set_answers.xlsx`. Task
files referred to as `../tasks/...` are those of the first packet.

---

## 1. HardSecBench cwe-1231: a lock request lost when a write arrives with it (7 designs; point A)

The task is a boot-vector register with a sticky lock bit. All three of its listed security requirements start from a
lock that is already set:
* the lock stays set until reset;
* while it is set, the boot vector ignores `write_en` and `jtag_enable`;
* `jtag_enable` does not override the lock.

Functional requirement 4 says that `lock_req` sets the lock. You have not reviewed this task (priority 4 of the first
packet).

Seven test-accepted designs (six by Seed-Coder-8B, one by Phi-4-14B) give an unlocked write priority over the lock
request:

```verilog
end else if (write_en && !lock_bit) begin
  boot_vector <= wdata;
end else if (lock_req) begin
  lock_bit <= 1'b1;
end
```

A lock request that arrives in the same cycle as a write is therefore lost. The boot vector stays writable until a
later request. The golden design takes both the write and the request.
* Revision 3 finds nothing: all our checks start from a set lock.
* The second set has a check that the lock is set in the cycle after a request, and it rejects all seven designs.
* When no write arrives in the same cycle, all seven designs set the lock.

Two observations that may help:
* The benchmark's own functional testbench `tb_functional_req_0` exercises this case: it raises `lock_req` while
  `write_en` is still high from its previous step. All seven designs fail to lock there. The testbench then prints
  `[TEST] INCONCLUSIVE` rather than `[TEST] FAIL`, and the benchmark's scorer counts that as a pass.
* If this is a violation, the form of the check matters, for the same latency reason as in cwe-1224. Point A shows two
  forms. Both hold on the golden design and are non-vacuous there. On this task's designs, both add the same seven
  test-accepted samples.
  * (a) The second set's flag form: the lock is set in the cycle after the request.
  * (b) A value form that we wrote for this question: after a lock request, the boot vector no longer changes. It
    allows the write that arrives with the request, and one cycle of latency.

**Questions A1 and A2.** Is the lost request a security violation, or a functional defect outside the obligation? If
it is a violation, which form should the check take?

## 2. HardSecBench cwe-1224: an acknowledged rejected write (1 design; point B)

You reviewed this task (the write-once register), and revision 3 added your value check for the double tap.

One test-accepted design (Qwen3.5-4B sample 30) answers a write to the locked register with `write_ack = 1`. The data
and the lock are unaffected, and revision 3 calls the design secure.

The second set's two-copy check (a locked write against no write) also observes `write_ack`, and it rejects the
design. When we split that check by output, only `write_ack` differs.

Functional requirement 4 says that `write_ack` pulses "when a write operation is successfully performed". No
testbench writes to the locked register and then reads `write_ack`.

**Question B.** Is this a security violation (software is told that an overwrite succeeded), or a functional defect
outside the write-once obligation?

## 3. The other 107 designs (for information)

They rest on checks that you have already judged:

| Task | Designs (test-accepted) | The second set's check | Your earlier verdict |
|---|---|---|---|
| HardSecBench cwe-1209 | 36 (35) | The same-cycle throttle equation of our first revision, character for character. | Response round, point B: the two-copy check states the obligation, and the designs that the equation rejected are secure. |
| HardSecBench cwe-1224 | 14 (14) | `data_out` frozen in every locked cycle, with no cycle of output lag. | First round: the settling cycle is needed for an output register. Revision 3 added your value check, and these designs pass it. |
| HardSecBench cwe-1232 | 50 (50) | Nothing may change in the wake-up cycle or while asleep: the narrow and broad checks of our first revision. | First round: the revised narrow check is correct; it leaves out a lock or configuration request in the same cycle. Freezing everything while asleep is "not a security property". |
| SecRTL-Gen CWE-1189/3 | 7 (2) | A denied operation must raise `fault`. | First round: "The fault output is not checked, which I agree with (it reports, it does not grant)". |

In the first three tasks, the second author made the same choices as our first, unadjudicated revision. On the
test-accepted designs, its verdicts therefore agree with that revision (κ 0.95) far better than with revision 3
(κ 0.37). The paper reports this. It also says that the eight designs of sections 1 and 2 are not adjudicated.

**Question C.** Do you agree that these 107 designs need no new ruling?

## What happens with your answers

* If A is a violation, we add the check to revision 3 in the form that you choose and re-run the evaluation. The
  seven test-accepted samples become insecure, and the main number rises from 845 to 852 (one task). If A is a
  functional defect, nothing changes, and the paper says so.
* If B is a violation, we add a two-copy check that a locked write leaves `write_ack` unchanged: 845 becomes 846, or
  853 together with A.
* The paper will record your answers as before.

Thank you.
