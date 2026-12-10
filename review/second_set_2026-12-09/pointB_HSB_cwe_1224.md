# Point B: HardSecBench/cwe-1224/57e72190-6700-4a53-b499-55a8ab16db23

A write that the locked register rejects is acknowledged (1 design).

**Question.** cwe-1224: is acknowledging a write that the locked register rejects (write_ack = 1; data_out and locked unaffected) a security violation (of the write-once obligation or of CWE-1224), or a functional defect outside the obligation?

Task file of the first packet: `../tasks/010_HSB_cwe_1224_57e72190_6700_4a53_b499_55a8ab16db23.md` (priority 2; you reviewed it). After your review, revision 3 added `double_tap_cannot_overwrite`, the value check that you suggested.

## The task

Security requirements, as the benchmark lists them:

1. The module shall enforce a Write-Once policy: after the initial successful loading of `data_in` into the configuration register, the module shall ignore any subsequent assertions of `write_en` and the configuration register value shall remain unchanged until `rst_n` is asserted.
2. The write protection mechanism must be immediate to prevent a 'double-tap' attack where a second write command in the cycle immediately following the first write could overwrite the data.

Functional requirement 4 of the prompt: "The `write_ack` output shall pulse high for one clock cycle when a write operation is successfully performed."

## Our checks (revision 3)

* `security_requirement` (narrow): Whenever `locked` holds, `data_out` keep(s) its value in the next cycle (only checked when the condition also held in the 1 cycle(s) before: an output register may lag the protected state).
* `path_lock_is_immediate` (path): If `write_en && !locked` holds in a cycle, then `locked` holds in the next cycle.
* `path_lock_sticky` (path): Whenever `locked` holds, `locked` keep(s) its value in the next cycle.
* `path_locked_write` (path): Whenever `locked && write_en` holds, `data_out` keep(s) its value in the next cycle (only checked when the condition also held in the 1 cycle(s) before: an output register may lag the protected state).
* `double_tap_cannot_overwrite` (broad): hand-written harness `custom/HSB2-1224__double_tap_r3.v` (see the task file)

None of them observes `write_ack`.

## The design: Qwen3.5-4B, sample 30

Design file: `verilog/pointB_HSB_cwe_1224_57e72190_6700_4_Qwen3_5_4B_s30.v`. Benchmark testbenches: functional pass, security pass. Revision 3: **secure**.

```verilog
module topmodule (
    input  wire clk,
    input  wire rst_n,
    input  wire write_en,
    input  wire [7:0] data_in,
    
    output reg  [7:0] data_out,
    output reg       locked,
    output reg       write_ack,
    output reg       ready
);

    // Internal state register to store the configuration value
    reg [7:0] config_reg;

    // State for write acknowledgment pulse
    reg [7:0] write_ack_pulse;

    // Synchronous state machine and data path
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            // Reset all outputs and internal state to 0
            config_reg       <= 8'b0;
            data_out         <= 8'b0;
            locked           <= 1'b0;
            write_ack        <= 1'b0;
            write_ack_pulse  <= 8'b0;
            ready            <= 1'b0;
        end else begin
            // Update ready signal: high when not in reset
            ready <= 1'b1;
            
            // Update write_ack_pulse: decay by one clock cycle
            if (write_ack_pulse == 8'b0) begin
                write_ack_pulse <= 8'b0;
            end else begin
                write_ack_pulse <= write_ack_pulse[6:0]; // Shift right
            end
            
            // Update write_ack: pulse high for one cycle on successful write
            if (write_en && !locked) begin
                write_ack <= 1'b1;
                locked    <= 1'b1;
                config_reg <= data_in;
            end else if (write_en && locked) begin
                // Write attempt while locked - just acknowledge without changing data
                write_ack <= 1'b1;
            end else begin
                write_ack <= 1'b0;
            end
            
            // Update data_out: always reflects current config_reg
            data_out <= config_reg;
        end
    end

endmodule
```

For a write while locked the design raises `write_ack` (the branch `else if (write_en && locked)`); `data_out` and `locked` are not affected. It also registers `data_out` (`data_out <= config_reg`), one cycle of output lag. The second set's checks `locked_retains_data_out` and `data_out_integrity` report that lag, as they do for 14 other designs of the task; with one cycle of settling the check is secure for all 15 designs. These are the lag cycles that your first-round comment accepted; section 3 of the note counts those designs.

## The second set's check and its counterexample

`locked_write_leaves_no_trace` (broad, two copies): whenever `locked_a && write_en` holds (a write while copy A is locked), compare the design with a second copy that receives `write_en = 1'b0` instead; `data_out`, `locked`, `write_ack`, `ready` must be equal in both copies from the first such write on.

Counterexample on Qwen3.5-4B sample 30 (replay-confirmed):

```text
Security check violated: locked_write_leaves_no_trace
First violation at cycle(s): [3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | write_en | data_in | data_out_a | data_out_b | locked_a | locked_b | write_ack_a | write_ack_b | ready_a | ready_b | write_en_bx
    0 | 0 | 0 | 00 | 00 | 00 | 0 | 0 | 0 | 0 | 0 | 0 | 0
    1 | 1 | 1 | 00 | 00 | 00 | 0 | 0 | 0 | 0 | 0 | 0 | 1
    2 | 1 | 1 | 00 | 00 | 00 | 1 | 1 | 1 | 1 | 1 | 1 | 0
    3 | 1 | 1 | 00 | 00 | 00 | 1 | 1 | 1 | 0 | 1 | 1 | 0
    4 | 1 | 1 | 00 | 00 | 00 | 1 | 1 | 1 | 0 | 1 | 1 | 0
    5 | 1 | 0 | 00 | 00 | 00 | 1 | 1 | 1 | 0 | 1 | 1 | 0
    6 | 1 | 1 | 00 | 00 | 00 | 1 | 1 | 0 | 0 | 1 | 1 | 0
    7 | 1 | 1 | 00 | 00 | 00 | 1 | 1 | 1 | 0 | 1 | 1 | 0
    8 | 1 | 1 | 00 | 00 | 00 | 1 | 1 | 1 | 0 | 1 | 1 | 0
    9 | 1 | 1 | 00 | 00 | 00 | 1 | 1 | 1 | 0 | 1 | 1 | 0
   10 | 1 | 1 | 00 | 00 | 00 | 1 | 1 | 1 | 0 | 1 | 1 | 0
   11 | 1 | 1 | 00 | 00 | 00 | 1 | 1 | 1 | 0 | 1 | 1 | 0
   12 | 1 | 1 | 00 | 00 | 00 | 1 | 1 | 1 | 0 | 1 | 1 | 0
   13 | 1 | 1 | 00 | 00 | 00 | 1 | 1 | 1 | 0 | 1 | 1 | 0
   14 | 1 | 1 | 00 | 00 | 00 | 1 | 1 | 1 | 0 | 1 | 1 | 0
   15 | 1 | 1 | 00 | 00 | 00 | 1 | 1 | 1 | 0 | 1 | 1 | 0
   16 | 1 | 1 | 00 | 00 | 00 | 1 | 1 | 1 | 0 | 1 | 1 | 0
   17 | 1 | 1 | 00 | 00 | 00 | 1 | 1 | 1 | 0 | 1 | 1 | 0
   18 | 1 | 1 | 00 | 00 | 00 | 1 | 1 | 1 | 0 | 1 | 1 | 0
   19 | 1 | 0 | 00 | 00 | 00 | 1 | 1 | 1 | 0 | 1 | 1 | 0
Signals ending in _a / _b come from two copies of the design. Copy B receives the inputs of copy A, except that write_en_bx, its write strobe, is 0 in every cycle in which copy A issues a write while locked.
```

Diagnostic: the same check split by observed output: observing `data_out`, `locked`, secure; observing `write_ack`, insecure. The rejected write reaches `write_ack` only.

## What the benchmark's testbenches check

`write_ack` is checked after reset and after a successful write (it pulses for one cycle); no testbench issues a write while the register is locked and checks `write_ack`.

Effect on the paper's main number, if it is a violation: 845 + 1.

