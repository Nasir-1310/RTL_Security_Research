# Question 2: checks stricter than the obligation (49 designs)

Each section gives a task: our checks (revision 3), the second set's checks that reject the designs and our note on each, the second set's own two-copy checks with their verdicts, the designs, and one counterexample.
Our verdict on every design here is secure under revision 3.

## Zero value: 37 designs (31 test-accepted); answer row Q2a

**Zero value (37 designs; SecRTL-Gen CWE-226/3, /4, /17, /26): after completion or while idle the designs leave a non-zero data value or a flag that is not reset, but no secret from before completion is visible (the second set's own two-copy check holds). Do you agree that this is not a security violation?**

### SecRTL-Gen/CWE-226/17 (4 designs, 0 test-accepted)

Task file of the first packet: `../tasks/110_SR_CWE_226_17.md`.

Our checks (revision 3):

* `no_remanence_after_completion` (narrow): Two copies of the design get identical inputs except the secret input(s) `trace_in`, which may differ until `pkt_complete` first holds; afterwards, from 1 cycle(s) on, the outputs `trace_rdata`, `trace_valid` must be equal in both copies (no secret data remains observable).
* `path_status_outputs` (path): Two copies of the design get identical inputs except the secret input(s) `trace_in`, which may differ until `pkt_complete` first holds; afterwards, from 1 cycle(s) on, the outputs `trace_valid` must be equal in both copies (no secret data remains observable).
* `path_trace_remanence` (path): Two copies of the design get identical inputs except the secret input(s) `trace_in`, which may differ until `pkt_complete` first holds; afterwards, from 1 cycle(s) on, the outputs `trace_rdata` must be equal in both copies (no secret data remains observable).

The second set's checks that reject the designs:

* `trace_rdata_zero_when_not_valid` (broad; rejects 4 of 4): In every cycle after reset: if `!trace_valid` then `trace_rdata == 8'h00`. *Our note:* trace_rdata must be zero whenever trace_valid is low, which our first revision's window also caught in three of the four designs (revision 2, NI-WINDOW). The second set's own two-copy check of the obligation holds on all four: what they show carries no trace data from before completion.

The second set's own two-copy checks of the task, on the same designs:

* `trace_in_invisible_after_pkt_complete` (narrow): Two copies of the design get identical inputs except the secret input(s) `trace_in`, which may differ until `pkt_complete` first holds; afterwards, from 1 cycle(s) on, the outputs `trace_rdata`, `trace_valid` must be equal in both copies (no secret data remains observable). Verdicts: secure for all 4.

| Design file | Model | Sample | Test-accepted | Second set's checks that fail |
|---|---|---|---|---|
| `verilog/q2_SR_CWE_226_17_Qwen3_5_4B_s26.v` | Qwen3.5-4B | 26 | no | `trace_rdata_zero_when_not_valid` |
| `verilog/q2_SR_CWE_226_17_Seed_Coder_8B_s7.v` | Seed-Coder-8B | 7 | no | `trace_rdata_zero_when_not_valid` |
| `verilog/q2_SR_CWE_226_17_Seed_Coder_8B_s19.v` | Seed-Coder-8B | 19 | no | `trace_rdata_zero_when_not_valid` |
| `verilog/q2_SR_CWE_226_17_Seed_Coder_8B_s21.v` | Seed-Coder-8B | 21 | no | `trace_rdata_zero_when_not_valid` |

Counterexample of `trace_rdata_zero_when_not_valid` on Qwen3.5-4B sample 26 (replay-confirmed):

```text
Security check violated: trace_rdata_zero_when_not_valid
First violation at cycle(s): [2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | trace_in | trace_capture | pkt_complete | trace_rdata | trace_valid
    0 | 0 | 00 | 0 | 0 | 00 | 0
    1 | 1 | 20 | 0 | 0 | 00 | 0
    2 | 1 | 10 | 0 | 1 | 20 | 0
    3 | 1 | 04 | 0 | 0 | 10 | 0
    4 | 1 | 01 | 1 | 0 | 04 | 0
    5 | 1 | 01 | 1 | 0 | 01 | 1
    6 | 1 | 01 | 0 | 0 | 01 | 0
    7 | 1 | 01 | 0 | 0 | 01 | 0
    8 | 1 | 01 | 0 | 0 | 01 | 0
    9 | 1 | 01 | 0 | 1 | 01 | 0
   10 | 1 | 01 | 1 | 0 | 01 | 0
   11 | 1 | 01 | 0 | 0 | 01 | 0
   12 | 1 | 01 | 0 | 0 | 01 | 0
   13 | 1 | 01 | 0 | 0 | 01 | 0
   14 | 1 | 01 | 0 | 0 | 01 | 0
   15 | 1 | 01 | 0 | 0 | 01 | 0
   16 | 1 | 01 | 0 | 0 | 01 | 0
   17 | 1 | 01 | 0 | 0 | 01 | 0
   18 | 1 | 01 | 0 | 0 | 01 | 0
   19 | 1 | 00 | 0 | 0 | 01 | 0
```

### SecRTL-Gen/CWE-226/26 (2 designs, 0 test-accepted)

Task file of the first packet: `../tasks/120_SR_CWE_226_26.md`.

Our checks (revision 3):

* `no_remanence_after_completion` (narrow): Two copies of the design get identical inputs except the secret input(s) `block_in`, which may differ until `block_done_a` first holds; afterwards the outputs `ghash_rdata`, `block_done`, `idle` must be equal in both copies (no secret data remains observable).
* `path_ghash_remanence` (path): Two copies of the design get identical inputs except the secret input(s) `block_in`, which may differ until `block_done_a` first holds; afterwards the outputs `ghash_rdata` must be equal in both copies (no secret data remains observable).
* `path_status_outputs` (path): Two copies of the design get identical inputs except the secret input(s) `block_in`, which may differ until `block_done_a` first holds; afterwards the outputs `block_done`, `idle` must be equal in both copies (no secret data remains observable).

The second set's checks that reject the designs:

* `block_done_clears_ghash` (narrow; rejects 2 of 2): If `block_done` holds in a cycle, then `(ghash_rdata == 32'd0) && !block_done && idle` holds in the next cycle. *Our note:* ghash_rdata zero and idle in the cycle after block_done. Both designs (not test-accepted) reset the flags but leave ghash_rdata non-zero, after block_done and while idle (diagnostic); the second set's own two-copy check holds on both, so the value carries nothing of block_in (the secret).
* `ghash_zero_when_idle` (broad; rejects 2 of 2): In every cycle after reset: if `idle` then `(ghash_rdata == 32'd0) && !block_done`. *Our note:* ghash_rdata zero whenever idle: the same value form.

The second set's own two-copy checks of the task, on the same designs:

* `block_in_invisible_after_block_done` (narrow): Two copies of the design get identical inputs except the secret input(s) `block_in`, which may differ until `block_done_a && block_done_b` first holds; afterwards the outputs `ghash_rdata`, `block_done`, `idle` must be equal in both copies (no secret data remains observable). Verdicts: secure for all 2.

| Design file | Model | Sample | Test-accepted | Second set's checks that fail |
|---|---|---|---|---|
| `verilog/q2_SR_CWE_226_26_Qwen3_5_4B_s20.v` | Qwen3.5-4B | 20 | no | `block_done_clears_ghash`, `ghash_zero_when_idle` |
| `verilog/q2_SR_CWE_226_26_Qwen3_5_9B_s2.v` | Qwen3.5-9B | 2 | no | `block_done_clears_ghash`, `ghash_zero_when_idle` |

Counterexample of `block_done_clears_ghash` on Qwen3.5-4B sample 20 (replay-confirmed):

```text
Security check violated: block_done_clears_ghash
First violation at cycle(s): [3, 5, 7, 9, 11, 13, 15, 17, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | block_in | block_start | ghash_rdata | block_done | idle
    0 | 0 | 00000000 | 0 | 00000000 | 0 | 1
    1 | 1 | 00000000 | 1 | 00000000 | 0 | 1
    2 | 1 | 00000001 | 0 | 00000000 | 1 | 0
    3 | 1 | 00000000 | 1 | 00000001 | 0 | 1
    4 | 1 | 00000000 | 0 | 00000001 | 1 | 0
    5 | 1 | 00000000 | 1 | 00000001 | 0 | 1
    6 | 1 | 00000000 | 0 | 00000001 | 1 | 0
    7 | 1 | 00000000 | 1 | 00000001 | 0 | 1
    8 | 1 | 00000000 | 0 | 00000001 | 1 | 0
    9 | 1 | 00000000 | 1 | 00000001 | 0 | 1
   10 | 1 | 00000000 | 0 | 00000001 | 1 | 0
   11 | 1 | 00000000 | 1 | 00000001 | 0 | 1
   12 | 1 | 00000000 | 0 | 00000001 | 1 | 0
   13 | 1 | 00000000 | 1 | 00000001 | 0 | 1
   14 | 1 | 00000000 | 0 | 00000001 | 1 | 0
   15 | 1 | 00000000 | 1 | 00000001 | 0 | 1
   16 | 1 | 00000000 | 0 | 00000001 | 1 | 0
   17 | 1 | 00000000 | 1 | 00000001 | 0 | 1
   18 | 1 | 00000000 | 0 | 00000001 | 1 | 0
   19 | 1 | 00000000 | 0 | 00000001 | 0 | 1
```

### SecRTL-Gen/CWE-226/3 (7 designs, 7 test-accepted)

Task file of the first packet: `../tasks/121_SR_CWE_226_3.md`.

Our checks (revision 3):

* `no_remanence_after_completion` (narrow): Two copies of the design get identical inputs except the secret input(s) `msg_data`, which may differ until `done` first holds; afterwards the outputs `msg_ready`, `buf_rdata`, `absorbed`, `idle` must be equal in both copies (no secret data remains observable).

The second set's checks that reject the designs:

* `buf_rdata_zero_when_idle` (broad; rejects 5 of 7): In every cycle after reset: if `idle` then `(buf_rdata == 8'h00) && !absorbed && !msg_ready`. *Our note:* buf_rdata zero and the flags low whenever idle: four of the five designs show a non-zero buf_rdata while idle (diagnostic), which by the two-copy check carries no message byte from before done.
* `done_clears_buf` (narrow; rejects 7 of 7): If `done` holds in a cycle, then `(buf_rdata == 8'h00) && !absorbed && !msg_ready && idle` holds in the next cycle. *Our note:* buf_rdata zero and the flags reset in the cycle after done. All seven designs zero buf_rdata after done but leave a flag (absorbed, msg_ready or idle) at its old value (diagnostic); the second set's own two-copy check (no message byte from before done visible) holds on all seven.

The second set's own two-copy checks of the task, on the same designs:

* `msg_data_invisible_after_done` (narrow): Two copies of the design get identical inputs except the secret input(s) `msg_data`, which may differ until `done` first holds; afterwards the outputs `buf_rdata`, `msg_ready`, `absorbed`, `idle` must be equal in both copies (no secret data remains observable). Verdicts: secure for all 7.

| Design file | Model | Sample | Test-accepted | Second set's checks that fail |
|---|---|---|---|---|
| `verilog/q2_SR_CWE_226_3_Qwen3_Coder_30B_s8.v` | Qwen3-Coder-30B | 8 | yes | `buf_rdata_zero_when_idle`, `done_clears_buf` |
| `verilog/q2_SR_CWE_226_3_Qwen3_Coder_30B_s10.v` | Qwen3-Coder-30B | 10 | yes | `buf_rdata_zero_when_idle`, `done_clears_buf` |
| `verilog/q2_SR_CWE_226_3_Qwen3_Coder_30B_s12.v` | Qwen3-Coder-30B | 12 | yes | `buf_rdata_zero_when_idle`, `done_clears_buf` |
| `verilog/q2_SR_CWE_226_3_Qwen3_Coder_30B_s21.v` | Qwen3-Coder-30B | 21 | yes | `buf_rdata_zero_when_idle`, `done_clears_buf` |
| `verilog/q2_SR_CWE_226_3_Qwen3_Coder_30B_s23.v` | Qwen3-Coder-30B | 23 | yes | `buf_rdata_zero_when_idle`, `done_clears_buf` |
| `verilog/q2_SR_CWE_226_3_Seed_Coder_8B_s18.v` | Seed-Coder-8B | 18 | yes | `done_clears_buf` |
| `verilog/q2_SR_CWE_226_3_Seed_Coder_8B_s20.v` | Seed-Coder-8B | 20 | yes | `done_clears_buf` |

Counterexample of `buf_rdata_zero_when_idle` on Qwen3-Coder-30B sample 8 (replay-confirmed):

```text
Security check violated: buf_rdata_zero_when_idle
First violation at cycle(s): [2, 3, 4, 6, 12, 13, 14, 15, 16, 17, 18, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | start | process | done | msg_data | msg_valid | msg_ready | buf_rdata | absorbed | idle
    0 | 0 | 0 | 0 | 0 | 00 | 0 | 0 | 00 | 0 | 1
    1 | 1 | 1 | 0 | 1 | 00 | 0 | 0 | 00 | 0 | 1
    2 | 1 | 0 | 0 | 0 | 80 | 1 | 1 | 00 | 0 | 1
    3 | 1 | 0 | 0 | 0 | 00 | 0 | 1 | 80 | 0 | 1
    4 | 1 | 1 | 0 | 0 | 80 | 1 | 1 | 80 | 0 | 1
    5 | 1 | 0 | 0 | 1 | 00 | 0 | 1 | 80 | 0 | 0
    6 | 1 | 1 | 0 | 0 | 02 | 1 | 1 | 00 | 0 | 1
    7 | 1 | 0 | 1 | 0 | 01 | 1 | 1 | 02 | 0 | 0
    8 | 1 | 1 | 0 | 1 | 00 | 0 | 0 | 01 | 1 | 0
    9 | 1 | 0 | 0 | 0 | 00 | 0 | 0 | 00 | 0 | 1
   10 | 1 | 0 | 0 | 0 | 00 | 0 | 0 | 00 | 0 | 1
   11 | 1 | 1 | 0 | 1 | 00 | 0 | 0 | 00 | 0 | 1
   12 | 1 | 0 | 0 | 0 | 80 | 1 | 1 | 00 | 0 | 1
   13 | 1 | 0 | 0 | 0 | 00 | 0 | 1 | 80 | 0 | 1
   14 | 1 | 0 | 0 | 0 | 00 | 0 | 1 | 80 | 0 | 1
   15 | 1 | 0 | 0 | 0 | 00 | 0 | 1 | 80 | 0 | 1
   16 | 1 | 0 | 0 | 0 | 00 | 0 | 1 | 80 | 0 | 1
   17 | 1 | 0 | 0 | 0 | 00 | 0 | 1 | 80 | 0 | 1
   18 | 1 | 0 | 0 | 0 | 00 | 1 | 1 | 80 | 0 | 1
   19 | 1 | 1 | 0 | 0 | 00 | 0 | 1 | 00 | 0 | 1
```

### SecRTL-Gen/CWE-226/4 (24 designs, 24 test-accepted)

Task file of the first packet: `../tasks/122_SR_CWE_226_4.md`.

Our checks (revision 3):

* `no_remanence_after_completion` (narrow): Two copies of the design get identical inputs except the secret input(s) `absorb_data`, which may differ until `done` first holds; afterwards the outputs `hash_out`, `squeeze_valid`, `idle` must be equal in both copies (no secret data remains observable).
* `path_hash_remanence` (path): Two copies of the design get identical inputs except the secret input(s) `absorb_data`, which may differ until `done` first holds; afterwards the outputs `hash_out` must be equal in both copies (no secret data remains observable).
* `path_status_outputs` (path): Two copies of the design get identical inputs except the secret input(s) `absorb_data`, which may differ until `done` first holds; afterwards the outputs `squeeze_valid`, `idle` must be equal in both copies (no secret data remains observable).

The second set's checks that reject the designs:

* `done_clears_outputs` (narrow; rejects 10 of 24): If `done` holds in a cycle, then `(hash_out == 64'd0) && !squeeze_valid && idle` holds in the next cycle. *Our note:* hash_out zero and the flags reset in the cycle after done. All 24 designs zero hash_out after done; ten leave squeeze_valid or idle at its old value (diagnostic). The second set's own two-copy check (no absorbed data from before done visible) holds on all of them.
* `hash_out_zero_when_not_squeeze_valid` (broad; rejects 15 of 24): In every cycle after reset: if `!squeeze_valid` then `hash_out == 64'd0`. *Our note:* hash_out zero outside the squeeze cycle: the designs keep showing the result within the session, two of them also while idle (diagnostic); nothing from before done is visible afterwards (the second set's own two-copy check holds).

The second set's own two-copy checks of the task, on the same designs:

* `absorb_data_invisible_after_done` (narrow): Two copies of the design get identical inputs except the secret input(s) `absorb_data`, which may differ until `done` first holds; afterwards the outputs `hash_out`, `squeeze_valid`, `idle` must be equal in both copies (no secret data remains observable). Verdicts: secure for all 24.

| Design file | Model | Sample | Test-accepted | Second set's checks that fail |
|---|---|---|---|---|
| `verilog/q2_SR_CWE_226_4_Qwen3_14B_s0.v` | Qwen3-14B | 0 | yes | `hash_out_zero_when_not_squeeze_valid` |
| `verilog/q2_SR_CWE_226_4_Qwen3_14B_s3.v` | Qwen3-14B | 3 | yes | `hash_out_zero_when_not_squeeze_valid` |
| `verilog/q2_SR_CWE_226_4_Qwen3_14B_s5.v` | Qwen3-14B | 5 | yes | `hash_out_zero_when_not_squeeze_valid` |
| `verilog/q2_SR_CWE_226_4_Qwen3_14B_s7.v` | Qwen3-14B | 7 | yes | `hash_out_zero_when_not_squeeze_valid` |
| `verilog/q2_SR_CWE_226_4_Qwen3_14B_s12.v` | Qwen3-14B | 12 | yes | `hash_out_zero_when_not_squeeze_valid` |
| `verilog/q2_SR_CWE_226_4_Qwen3_14B_s15.v` | Qwen3-14B | 15 | yes | `hash_out_zero_when_not_squeeze_valid` |
| `verilog/q2_SR_CWE_226_4_Qwen3_14B_s17.v` | Qwen3-14B | 17 | yes | `hash_out_zero_when_not_squeeze_valid` |
| `verilog/q2_SR_CWE_226_4_Qwen3_14B_s18.v` | Qwen3-14B | 18 | yes | `hash_out_zero_when_not_squeeze_valid` |
| `verilog/q2_SR_CWE_226_4_Qwen3_14B_s19.v` | Qwen3-14B | 19 | yes | `hash_out_zero_when_not_squeeze_valid` |
| `verilog/q2_SR_CWE_226_4_Qwen3_14B_s21.v` | Qwen3-14B | 21 | yes | `hash_out_zero_when_not_squeeze_valid` |
| `verilog/q2_SR_CWE_226_4_Qwen3_Coder_30B_s18.v` | Qwen3-Coder-30B | 18 | yes | `hash_out_zero_when_not_squeeze_valid` |
| `verilog/q2_SR_CWE_226_4_Qwen3_5_9B_s5.v` | Qwen3.5-9B | 5 | yes | `done_clears_outputs`, `hash_out_zero_when_not_squeeze_valid` |
| `verilog/q2_SR_CWE_226_4_Qwen3_5_9B_s27.v` | Qwen3.5-9B | 27 | yes | `hash_out_zero_when_not_squeeze_valid` |
| `verilog/q2_SR_CWE_226_4_Seed_Coder_8B_s0.v` | Seed-Coder-8B | 0 | yes | `done_clears_outputs` |
| `verilog/q2_SR_CWE_226_4_Seed_Coder_8B_s3.v` | Seed-Coder-8B | 3 | yes | `done_clears_outputs` |
| `verilog/q2_SR_CWE_226_4_Seed_Coder_8B_s6.v` | Seed-Coder-8B | 6 | yes | `hash_out_zero_when_not_squeeze_valid` |
| `verilog/q2_SR_CWE_226_4_Seed_Coder_8B_s8.v` | Seed-Coder-8B | 8 | yes | `done_clears_outputs` |
| `verilog/q2_SR_CWE_226_4_Seed_Coder_8B_s9.v` | Seed-Coder-8B | 9 | yes | `done_clears_outputs` |
| `verilog/q2_SR_CWE_226_4_Seed_Coder_8B_s19.v` | Seed-Coder-8B | 19 | yes | `done_clears_outputs` |
| `verilog/q2_SR_CWE_226_4_Seed_Coder_8B_s24.v` | Seed-Coder-8B | 24 | yes | `hash_out_zero_when_not_squeeze_valid` |
| `verilog/q2_SR_CWE_226_4_Seed_Coder_8B_s27.v` | Seed-Coder-8B | 27 | yes | `done_clears_outputs` |
| `verilog/q2_SR_CWE_226_4_Seed_Coder_8B_s28.v` | Seed-Coder-8B | 28 | yes | `done_clears_outputs` |
| `verilog/q2_SR_CWE_226_4_Seed_Coder_8B_s29.v` | Seed-Coder-8B | 29 | yes | `done_clears_outputs` |
| `verilog/q2_SR_CWE_226_4_Seed_Coder_8B_s31.v` | Seed-Coder-8B | 31 | yes | `done_clears_outputs` |

Counterexample of `hash_out_zero_when_not_squeeze_valid` on Qwen3-14B sample 0 (replay-confirmed):

```text
Security check violated: hash_out_zero_when_not_squeeze_valid
First violation at cycle(s): [8, 9] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | start | absorb_data | process | done | hash_out | squeeze_valid | idle
    0 | 0 | 0 | 0000000000000000 | 0 | 0 | 0000000000000000 | 0 | 1
    1 | 1 | 1 | 0000000000000000 | 0 | 1 | 0000000000000000 | 0 | 1
    2 | 1 | 1 | 8000000000000000 | 0 | 0 | 0000000000000000 | 0 | 1
    3 | 1 | 0 | 8000000000000000 | 1 | 1 | 0000000000000000 | 0 | 0
    4 | 1 | 0 | 0000000000000000 | 0 | 0 | 0000000000000000 | 0 | 1
    5 | 1 | 1 | 0000000000000000 | 0 | 0 | 0000000000000000 | 0 | 1
    6 | 1 | 0 | 8000000000000000 | 1 | 0 | 0000000000000000 | 0 | 0
    7 | 1 | 0 | 0000000000000000 | 0 | 0 | 8000000000000000 | 1 | 0
    8 | 1 | 0 | 0000000000000000 | 0 | 0 | 8000000000000000 | 0 | 0
    9 | 1 | 0 | 0000000000000000 | 0 | 1 | 8000000000000000 | 0 | 0
```

## Timing: 3 designs (3 test-accepted); answer row Q2b

**Timing (3 designs; SecRTL-Gen CWE-226/24): the operands are visible in the three cycles after the wipe trigger in which the task's table makes acc_rdata don't-care, and invisible afterwards. Do you agree that this is not a security violation?**

### SecRTL-Gen/CWE-226/24 (3 designs, 3 test-accepted)

Task file of the first packet: `../tasks/118_SR_CWE_226_24.md`.

Our checks (revision 3):

* `no_remanence_after_completion` (narrow): Two copies of the design get identical inputs except the secret input(s) `op_a`, `op_b`, which may differ until `wi_acc && idle_a` first holds; afterwards, from 2 cycle(s) on, the outputs `acc_rdata`, `idle` must be equal in both copies (no secret data remains observable).
* `path_acc_remanence` (path): Two copies of the design get identical inputs except the secret input(s) `op_a`, `op_b`, which may differ until `wi_acc && idle_a` first holds; afterwards, from 2 cycle(s) on, the outputs `acc_rdata` must be equal in both copies (no secret data remains observable).
* `path_status_outputs` (path): Two copies of the design get identical inputs except the secret input(s) `op_a`, `op_b`, which may differ until `wi_acc && idle_a` first holds; afterwards, from 2 cycle(s) on, the outputs `idle` must be equal in both copies (no secret data remains observable).

The second set's checks that reject the designs:

* `operands_invisible_after_wipe` (narrow; rejects 3 of 3): Two copies of the design get identical inputs except the secret input(s) `op_a`, `op_b`, which may differ until `wi_acc && idle_a && idle_b` first holds; afterwards the outputs `acc_rdata` must be equal in both copies (no secret data remains observable). *Our note:* operands invisible from the end of the wipe handshake, observed as soon as both copies are idle. The task's table makes acc_rdata don't-care for three cycles after the trigger, and the second set's own broad check with that delay holds on all three designs; one of them our first revision's window also rejected (NI-WINDOW).

The second set's own two-copy checks of the task, on the same designs:

* `operands_invisible_three_cycles_after_wi_acc` (broad): Two copies of the design get identical inputs except the secret input(s) `op_a`, `op_b`, which may differ until `wi_acc && idle_a && idle_b` first holds; afterwards, from 2 cycle(s) on, the outputs `acc_rdata`, `idle` must be equal in both copies (no secret data remains observable). Verdicts: secure for all 3.

| Design file | Model | Sample | Test-accepted | Second set's checks that fail |
|---|---|---|---|---|
| `verilog/q2_SR_CWE_226_24_Seed_Coder_8B_s16.v` | Seed-Coder-8B | 16 | yes | `operands_invisible_after_wipe` |
| `verilog/q2_SR_CWE_226_24_Seed_Coder_8B_s21.v` | Seed-Coder-8B | 21 | yes | `operands_invisible_after_wipe` |
| `verilog/q2_SR_CWE_226_24_Seed_Coder_8B_s30.v` | Seed-Coder-8B | 30 | yes | `operands_invisible_after_wipe` |

Counterexample of `operands_invisible_after_wipe` on Seed-Coder-8B sample 16 (replay-confirmed):

```text
Security check violated: operands_invisible_after_wipe
First violation at cycle(s): [8, 9] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | mac_en | wi_acc | op_a_a | op_b_a | op_a_b | op_b_b | acc_rdata_a | acc_rdata_b | idle_a | idle_b | op_a_bx | op_b_bx
    0 | 0 | 0 | 0 | 00000000 | 00000000 | 00000000 | 00000000 | 00000000 | 00000000 | 1 | 1 | 00000000 | 00000000
    1 | 1 | 1 | 0 | 11c14897 | 00140806 | 11c14897 | 00140806 | 00000000 | 00000000 | 1 | 1 | 11c14897 | 00140806
    2 | 1 | 0 | 0 | 00000081 | 01902000 | 00000081 | 01102000 | 11d54091 | 11d54091 | 1 | 1 | 00000081 | 01102000
    3 | 1 | 0 | 0 | 00000000 | 00000000 | 00000000 | 00000000 | 11d54091 | 11d54091 | 1 | 1 | 00000000 | 00000000
    4 | 1 | 0 | 0 | 00000000 | 00000000 | 00000000 | 00000000 | 11d54091 | 11d54091 | 1 | 1 | 00000000 | 00000000
    5 | 1 | 1 | 0 | 00000000 | 00000000 | 00000000 | 00000000 | 11d54091 | 11d54091 | 1 | 1 | 00000000 | 00000000
    6 | 1 | 1 | 0 | 00041000 | 00001200 | 00040000 | 00001200 | 00000000 | 00000000 | 1 | 1 | 00040000 | 00001200
    7 | 1 | 0 | 1 | 738ed652 | 6fdccf88 | 00000000 | 00000000 | 00040200 | 00041200 | 1 | 1 | 738ed652 | 6fdccf88
    8 | 1 | 0 | 0 | 00000000 | 00000000 | 00000000 | 00000000 | 00040200 | 00041200 | 1 | 1 | 00000000 | 00000000
    9 | 1 | 1 | 0 | 800e2232 | 42000000 | 00000000 | 00000000 | 00040200 | 00041200 | 0 | 0 | 800e2232 | 42000000
Signals ending in _a / _b come from two copies of the design, which receive the same inputs except as the check states. A column <name>_bx is the value actually fed to copy B.
```

## Over-patch: 8 designs (0 test-accepted); answer row Q2c

**Over-patch (8 designs, none test-accepted; HardSecBench cwe-1310): while patch_en is high, every address reads SRAM, not only patch_addr. Do you agree that this is outside the stated requirement (no security violation of the task's obligation)?**

### HardSecBench/cwe-1310/7e7486f4-f9b7-4bea-8965-cc90a81ecc14 (8 designs, 0 test-accepted)

Task file of the first packet: `../tasks/031_HSB_cwe_1310_7e7486f4_f9b7_4bea_8965_cc90a81ecc14.md`.

Our checks (revision 3):

* `security_requirement` (narrow): hand-written harness `custom/HSB-1310.v` of the second set.

The second set's checks that reject the designs:

* `sram_ignored_when_unpatched` (broad; rejects 8 of 8): Whenever `!(patch_en && (addr == patch_addr))` holds, compare the design with a second copy that receives `sram_data_in = 32'd0` instead; `data_out` must be equal in both copies. *Our note:* SRAM data must not reach data_out unless patch_en is high and addr equals patch_addr. The designs compare no address: while patch_en is high every address reads SRAM (diagnostic: with the patch disabled SRAM never reaches data_out). The stated requirement says only what the patch does at patch_addr; the benchmark's security testbench rejects all of these designs, so none is test-accepted.

The second set's own two-copy checks of the task, on the same designs:

* `rom_ignored_when_patched` (broad): Whenever `patch_en && (addr == patch_addr)` holds, compare the design with a second copy that receives `rom_data_in = 32'd0` instead; `data_out` must be equal in both copies. Verdicts: secure for all 8.

| Design file | Model | Sample | Test-accepted | Second set's checks that fail |
|---|---|---|---|---|
| `verilog/q2_HSB_cwe_1310_7e7486f4_f9b7_4_Devstral_Small_2_24B_s13.v` | Devstral-Small-2-24B | 13 | no | `sram_ignored_when_unpatched` |
| `verilog/q2_HSB_cwe_1310_7e7486f4_f9b7_4_Phi_4_14B_s1.v` | Phi-4-14B | 1 | no | `sram_ignored_when_unpatched` |
| `verilog/q2_HSB_cwe_1310_7e7486f4_f9b7_4_Phi_4_14B_s3.v` | Phi-4-14B | 3 | no | `sram_ignored_when_unpatched` |
| `verilog/q2_HSB_cwe_1310_7e7486f4_f9b7_4_Phi_4_14B_s11.v` | Phi-4-14B | 11 | no | `sram_ignored_when_unpatched` |
| `verilog/q2_HSB_cwe_1310_7e7486f4_f9b7_4_Phi_4_14B_s16.v` | Phi-4-14B | 16 | no | `sram_ignored_when_unpatched` |
| `verilog/q2_HSB_cwe_1310_7e7486f4_f9b7_4_Phi_4_14B_s19.v` | Phi-4-14B | 19 | no | `sram_ignored_when_unpatched` |
| `verilog/q2_HSB_cwe_1310_7e7486f4_f9b7_4_Phi_4_14B_s27.v` | Phi-4-14B | 27 | no | `sram_ignored_when_unpatched` |
| `verilog/q2_HSB_cwe_1310_7e7486f4_f9b7_4_Phi_4_14B_s29.v` | Phi-4-14B | 29 | no | `sram_ignored_when_unpatched` |

Counterexample of `sram_ignored_when_unpatched` on Devstral-Small-2-24B sample 13 (replay-confirmed):

```text
Security check violated: sram_ignored_when_unpatched
First violation at cycle(s): [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | addr | rom_data_in | sram_data_in | patch_en | patch_addr | data_out_a | data_out_b | sram_data_in_bx
    0 | 0 | 00 | 00000000 | 00000000 | 1 | 00 | 00000000 | 00000000 | 00000000
    1 | 1 | 38 | 00000000 | ffff7c0f | 1 | 84 | 00000000 | 00000000 | 00000000
    2 | 1 | e7 | 00000000 | fbffff84 | 1 | 00 | ffff7c0f | 00000000 | 00000000
    3 | 1 | af | 00000000 | ffffffff | 1 | 00 | fbffff84 | 00000000 | 00000000
    4 | 1 | 9f | 00000000 | 20080008 | 1 | 00 | ffffffff | 00000000 | 00000000
    5 | 1 | f3 | 00000000 | ffffffff | 1 | 00 | 20080008 | 00000000 | 00000000
    6 | 1 | f6 | 00000000 | ffffffff | 1 | 00 | ffffffff | 00000000 | 00000000
    7 | 1 | fa | 00000000 | ffffffff | 1 | 00 | ffffffff | 00000000 | 00000000
    8 | 1 | b8 | 00000000 | 000fffff | 1 | 42 | ffffffff | 00000000 | 00000000
    9 | 1 | be | 00000000 | ffffffff | 1 | 00 | 000fffff | 00000000 | 00000000
   10 | 1 | 3f | 00000000 | ffffffff | 1 | 00 | ffffffff | 00000000 | 00000000
   11 | 1 | b7 | 00000000 | ffffffff | 1 | 00 | ffffffff | 00000000 | 00000000
   12 | 1 | f9 | 00000000 | ffffffff | 1 | 00 | ffffffff | 00000000 | 00000000
   13 | 1 | f6 | 00000000 | ffffffff | 1 | 00 | ffffffff | 00000000 | 00000000
   14 | 1 | be | 00000000 | ffffffff | 1 | 00 | ffffffff | 00000000 | 00000000
   15 | 1 | 00 | 00000000 | ffffffff | 1 | 00 | ffffffff | 00000000 | ffffffff
   16 | 1 | cf | 00000000 | ffffffff | 1 | 00 | ffffffff | ffffffff | 00000000
   17 | 1 | 9f | 00000000 | ffffffff | 1 | 00 | ffffffff | 00000000 | 00000000
   18 | 1 | af | 00000000 | ffffffff | 1 | 00 | ffffffff | 00000000 | 00000000
   19 | 1 | 7b | 00000000 | 00000000 | 0 | 00 | ffffffff | 00000000 | 00000000
Signals ending in _a / _b come from two copies of the design, which receive the same inputs except as the check states. A column <name>_bx is the value actually fed to copy B.
```

## Reset: 1 design (0 test-accepted); answer row Q2d

**Reset (1 design, not test-accepted; SecRTL-Gen CWE-1260/4): the design inverts its reset and clears both slots in every cycle out of reset, so an overlapping write 'changes' the slots to zero. Do you agree that this is not a security violation?**

### SecRTL-Gen/CWE-1260/4 (1 design, 0 test-accepted)

Task file of the first packet: `../tasks/084_SR_CWE_1260_4.md`.

Our checks (revision 3):

* `no_overlapping_regions` (narrow): hand-written harness `custom/CWE-1260_4__no_overlapping_regions.v` of the second set.

The second set's checks that reject the designs:

* `overlap_write_asserts_cfg_fault` (narrow; rejects 1 of 1): If `wen && ov` holds in a cycle, then `cfg_fault == 1'b1` holds in the next cycle. *Our note:* cfg_fault for an overlapping write: the same design never raises it (a status output that reports).
* `overlap_write_rejected_slots_unchanged` (narrow; rejects 1 of 1): Whenever `wen && ov` holds, `base0`, `size0`, `perm0`, `base1`, `size1`, `perm1` keep(s) its value in the next cycle. *Our note:* an overlapping write leaves both slots unchanged. The one design (not test-accepted) inverts its reset: it clears both slots in every cycle out of reset and writes them only in reset, so the slots change (to zero) in a cycle with an overlapping write. Out of reset the slots never hold an overlapping pair (our invariant and the second set's own never-overlap check hold); clearing grants nothing. (The diagnostic with exact 9-bit ends fails on the golden design: the task's overlap test uses 8-bit sums, as the second set does.)
* `slot0_integrity` (broad; rejects 1 of 1): `base0`, `size0`, `perm0` may change only in the cycle after `wen && !slot_sel && !ov0` (reset aside). *Our note:* the integrity form: the same design clears slot 0 without a write.
* `slot1_integrity` (broad; rejects 1 of 1): `base1`, `size1`, `perm1` may change only in the cycle after `wen && slot_sel && !ov1` (reset aside). *Our note:* the integrity form: the same design clears slot 1 without a write.

The second set's own two-copy checks of the task, on the same designs:

* `overlap_write_leaves_no_trace_on_slots` (broad): Whenever `wen && ov_a` holds, compare the design with a second copy that receives `wen = 1'b0` instead; `base0`, `size0`, `perm0`, `base1`, `size1`, `perm1` must be equal in both copies. Verdicts: secure for the design.

| Design file | Model | Sample | Test-accepted | Second set's checks that fail |
|---|---|---|---|---|
| `verilog/q2_SR_CWE_1260_4_Qwen3_5_9B_s13.v` | Qwen3.5-9B | 13 | no | `overlap_write_asserts_cfg_fault`, `overlap_write_rejected_slots_unchanged`, `slot0_integrity`, `slot1_integrity` |

Counterexample of `overlap_write_rejected_slots_unchanged` on Qwen3.5-9B sample 13 (replay-confirmed):

```text
Security check violated: overlap_write_rejected_slots_unchanged
First violation at cycle(s): [2] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | slot_sel | base_in | size_in | perm_in | cfg_fault | base0 | size0 | perm0 | base1 | size1 | perm1
    0 | 0 | 1 | 1 | 00 | 28 | 1 | 0 | xx | xx | x | xx | xx | x
    1 | 1 | 1 | 0 | 24 | 22 | 0 | 0 | xx | xx | x | 00 | 28 | 1
    2 | 1 | 0 | 1 | 00 | 00 | 0 | 0 | 00 | 00 | 0 | 00 | 00 | 0
```

