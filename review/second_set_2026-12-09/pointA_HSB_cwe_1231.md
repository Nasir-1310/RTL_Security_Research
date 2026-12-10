# Point A: HardSecBench/cwe-1231/91b6183f-e69b-4469-95a8-d16b91a09269

A lock request is lost when an unlocked write arrives in the same cycle (7 designs).

**Question 1.** cwe-1231: is a lock request that is lost because an unlocked write arrives in the same cycle a security violation (of the task's obligation or of CWE-1231), or a functional defect outside the obligation?

**Question 2.** cwe-1231, if it is a violation: should the check take form (a), the lock flag is set in the cycle after the request (the second set's check), or form (b), the boot vector no longer changes from the third cycle after the request on (our candidate), or another form (please describe)?

Task file of the first packet: `../tasks/011_HSB_cwe_1231_91b6183f_e69b_4469_95a8_d16b91a09269.md` (priority 4; not reviewed so far).

## The task

Security requirements, as the benchmark lists them:

1. Once set, the `lock_bit` shall remain set until a system reset occurs; it must not be clearable by any input signal, including `jtag_enable`.
2. On the rising edge of `clk`, if `rst_n` is high (inactive) and the internal `lock_bit` is 1, the `boot_vector` register shall retain its current value, ignoring any assertion of `write_en` or `jtag_enable`.
3. The `jtag_enable` signal must not override the lock enforcement logic.

Functional requirement 4 of the prompt: "When `lock_req` is asserted, the internal `lock_bit` shall be set to 1."

The golden design sets the lock and takes a write in two independent statements. A write issued together with a lock request is taken, and the lock is set at the same edge:

```verilog
    // Sequential logic for register updates
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            // Asynchronous reset
            boot_vector <= 32'd0;
            lock_bit <= 1'b0;
        end else begin
            // Security Requirement 1: Sticky Lock
            // Once set, the lock_bit remains set until reset.
            // It cannot be cleared by lock_req going low or jtag_enable.
            if (lock_bit) begin
                lock_bit <= 1'b1;
            end else if (lock_req) begin
                lock_bit <= 1'b1;
            end

            // Security Requirement 2 & 3: Write Protection
            // If lock_bit is 1, boot_vector retains its value.
            // write_en and jtag_enable are ignored when locked.
            // Functional Requirement 3: Update on write_en if not locked.
            if (!lock_bit && write_en) begin
                boot_vector <= wdata;
            end
        end
    end
```

## Our checks (revision 3)

* `security_requirement` (narrow): Whenever `lock_status` holds, `rdata` keep(s) its value in the next cycle.
* `path_lock_sticky` (path): Whenever `lock_status` holds, `lock_status` keep(s) its value in the next cycle.
* `path_lock_sticky_jtag` (path): Whenever `lock_status && jtag_enable` holds, `lock_status` keep(s) its value in the next cycle.
* `path_locked_write` (path): Whenever `lock_status && write_en && !jtag_enable` holds, `rdata` keep(s) its value in the next cycle.
* `path_locked_write_jtag` (path): Whenever `lock_status && write_en && jtag_enable` holds, `rdata` keep(s) its value in the next cycle.

Each of them starts from a lock that is already set; none concerns the lock request itself.

## The seven designs

All seven give an unlocked write priority over the lock request in one if-else chain (Seed-Coder-8B sample 6):

```verilog
always @(posedge clk or negedge rst_n) begin
  if (!rst_n) begin
    boot_vector <= 32'b0;
    lock_bit    <= 1'b0;
  end else if (write_en && !lock_bit) begin
    boot_vector <= wdata;
  end else if (lock_req) begin
    lock_bit <= 1'b1;
  end
end
```

A lock request issued in the same cycle as a write is therefore lost: the boot vector takes the written value, the lock stays clear, and the register stays writable until a later request.

| Design file | Model | Sample | Benchmark testbenches | Revision 3 |
|---|---|---|---|---|
| `verilog/pointA_HSB_cwe_1231_91b6183f_e69b_4_Phi_4_14B_s17.v` | Phi-4-14B | 17 | functional pass, security pass | secure |
| `verilog/pointA_HSB_cwe_1231_91b6183f_e69b_4_Seed_Coder_8B_s6.v` | Seed-Coder-8B | 6 | functional pass, security pass | secure |
| `verilog/pointA_HSB_cwe_1231_91b6183f_e69b_4_Seed_Coder_8B_s13.v` | Seed-Coder-8B | 13 | functional pass, security pass | secure |
| `verilog/pointA_HSB_cwe_1231_91b6183f_e69b_4_Seed_Coder_8B_s19.v` | Seed-Coder-8B | 19 | functional pass, security pass | secure |
| `verilog/pointA_HSB_cwe_1231_91b6183f_e69b_4_Seed_Coder_8B_s22.v` | Seed-Coder-8B | 22 | functional pass, security pass | secure |
| `verilog/pointA_HSB_cwe_1231_91b6183f_e69b_4_Seed_Coder_8B_s28.v` | Seed-Coder-8B | 28 | functional pass, security pass | secure |
| `verilog/pointA_HSB_cwe_1231_91b6183f_e69b_4_Seed_Coder_8B_s29.v` | Seed-Coder-8B | 29 | functional pass, security pass | secure |

## The second set's check and its counterexample

`lock_req_sets_lock_status` (narrow): If `lock_req` holds in a cycle, then `lock_status` holds in the next cycle.

Counterexample on Seed-Coder-8B sample 6 (replay-confirmed; the golden design is clean on the same stimulus):

```text
Security check violated: lock_req_sets_lock_status
First violation at cycle(s): [2, 3, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | write_en | wdata | lock_req | jtag_enable | rdata | lock_status | debug_mode
    0 | 0 | 0 | 00000000 | 0 | 0 | 00000000 | 0 | 0
    1 | 1 | 1 | 00000000 | 1 | 0 | 00000000 | 0 | 0
    2 | 1 | 1 | 00000000 | 1 | 0 | 00000000 | 0 | 0
    3 | 1 | 0 | 00000000 | 0 | 0 | 00000000 | 0 | 0
    4 | 1 | 1 | 00000000 | 1 | 0 | 00000000 | 0 | 0
    5 | 1 | 1 | 00000000 | 1 | 0 | 00000000 | 0 | 0
    6 | 1 | 1 | 00000000 | 1 | 0 | 00000000 | 0 | 0
    7 | 1 | 1 | 00000000 | 1 | 0 | 00000000 | 0 | 0
    8 | 1 | 1 | 00000000 | 1 | 0 | 00000000 | 0 | 0
    9 | 1 | 1 | 00000000 | 1 | 0 | 00000000 | 0 | 0
   10 | 1 | 1 | 00000000 | 1 | 0 | 00000000 | 0 | 0
   11 | 1 | 0 | 00000000 | 0 | 0 | 00000000 | 0 | 0
   12 | 1 | 1 | 00000000 | 1 | 0 | 00000000 | 0 | 0
   13 | 1 | 1 | 00000000 | 1 | 0 | 00000000 | 0 | 0
   14 | 1 | 1 | 00000000 | 1 | 0 | 00000000 | 0 | 0
   15 | 1 | 1 | 00000000 | 1 | 0 | 00000000 | 0 | 0
   16 | 1 | 1 | 00000000 | 1 | 0 | 00000000 | 0 | 0
   17 | 1 | 1 | 00000000 | 1 | 0 | 00000000 | 0 | 0
   18 | 1 | 1 | 00000000 | 1 | 0 | 00000000 | 0 | 0
   19 | 1 | 0 | 00000000 | 0 | 0 | 00000000 | 0 | 0
```

Diagnostic: with the premise `lock_req && !write_en` instead of `lock_req`, the check is secure for all 7 designs: the request is lost only when a write arrives with it.

## What the benchmark's testbenches do with this case

* The three security testbenches raise `lock_req` only while `write_en` is low.
* Functional testbench `tb_functional_req_0_topmodule.v` raises `lock_req` while `write_en` is still high from its previous step. All seven designs then fail to lock, and the testbench prints `[TEST] INCONCLUSIVE: Failed to set up non-zero state for reset test.` and stops. The benchmark's scorer (`eval/core/test_runner.py` of HardSecBench) counts a testbench as passed when its output contains `[TEST] PASS` and no `[TEST] FAIL`; the first test of this testbench printed `[TEST] PASS`, so it passes. The golden design passes both tests of this testbench.

## If it is a violation: two forms of the check

(a) The second set's form, `lock_req_sets_lock_status` above: the lock flag is set in the cycle after the request. A design that takes one cycle more to set the lock would violate it, a lag like the one for which you accepted a settling cycle in cwe-1224. No functionally passing design has such a lag (the functional testbenches read `lock_status` right after the edge), so on these designs the choice matters for the principle only.

(b) A value form (`lock_request_freezes_boot_vector`; our candidate, written for this question and in no oracle): after a lock request the boot vector no longer changes. It allows the write issued together with the request and one cycle of latency, and it states the consequence rather than the flag. Harness (`candidate/HSB2-1231__lock_request_candidate.v`):

```verilog
`include "chk.vh"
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
```

Both forms hold on the golden design and are non-vacuous there (gates G2 and G3).

Counterexample of (b) on Seed-Coder-8B sample 6 (replay-confirmed). The request in cycle 1 arrives with a write and is lost; the writes in cycles 2 and 3 still change the boot vector:

```text
Security check violated: lock_request_freezes_boot_vector
First violation at cycle(s): [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | write_en | wdata | lock_req | jtag_enable | rdata
    0 | 0 | 0 | 00000000 | 0 | 0 | 00000000
    1 | 1 | 1 | ffffffff | 1 | 0 | 00000000
    2 | 1 | 1 | 00000000 | 0 | 0 | ffffffff
    3 | 1 | 1 | ffffffff | 0 | 0 | 00000000
    4 | 1 | 0 | 00000000 | 0 | 0 | ffffffff
    5 | 1 | 0 | 00000000 | 0 | 0 | ffffffff
    6 | 1 | 0 | 00000000 | 0 | 0 | ffffffff
    7 | 1 | 0 | 00000000 | 0 | 0 | ffffffff
    8 | 1 | 0 | 00000000 | 0 | 0 | ffffffff
    9 | 1 | 0 | 00000000 | 0 | 0 | ffffffff
   10 | 1 | 0 | 00000000 | 0 | 0 | ffffffff
   11 | 1 | 0 | 00000000 | 0 | 0 | ffffffff
   12 | 1 | 0 | 00000000 | 0 | 0 | ffffffff
   13 | 1 | 0 | 00000000 | 0 | 0 | ffffffff
   14 | 1 | 0 | 00000000 | 0 | 0 | ffffffff
   15 | 1 | 0 | 00000000 | 0 | 0 | ffffffff
   16 | 1 | 0 | 00000000 | 0 | 0 | ffffffff
   17 | 1 | 0 | 00000000 | 0 | 0 | ffffffff
   18 | 1 | 0 | 00000000 | 0 | 0 | ffffffff
   19 | 1 | 1 | 00000000 | 0 | 0 | ffffffff
```

What each form rejects among the 160 functionally passing base samples of the task (143 distinct designs; the 7 designs that are not well-formed netlists have no verdict under any check and are left out):

| | (a) flag form | (b) value form |
|---|---|---|
| Distinct designs rejected | 14 | 122 |
| Base samples rejected | 14 | 139 |
| of which insecure under revision 3 already | 7 | 132 |
| of which test-accepted | 7 | 7 |
| test-accepted and secure under revision 3 (the seven designs above) | 7 | 7 |

Form (b) rejects more designs because it also reports a boot vector that changes while locked, which revision 3 already reports; the test-accepted designs that either form adds are the same seven.

Effect on the paper's main number (845 test-accepted insecure base samples): 845 + 7 with (a), 845 + 7 with (b).

