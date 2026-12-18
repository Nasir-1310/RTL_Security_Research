# Question 1: SecRTL-Gen/CWE-226/2, a wipe during a hash (12 designs)

**Question.** SecRTL-Gen CWE-226/2: is ignoring a wipe that arrives during a hash (so that the key loaded before the wipe shapes every later digest) a security violation, of the task's obligation or of CWE-226? Or does the task's last timing line permit a design to accept a wipe only while idle?

Task file of the first packet: `../tasks/113_SR_CWE_226_2.md` (it shows revision 1; revision 3 adds the check below).

## The task text

The rows of the task's table that concern the key, the wipe and the end of a hash, as the generator saw them:

```text
    Key load: idle key_we  | action
                1    1     | secret_key<=key_wdata
                0    *     | ignored

    Wipe: wipe_en | action
            1     | secret_key<=wipe_val; digest<=wipe_val; return idle

    Start: start context| action
            1   idle    | hash (busy next cycle)
            1   busy    | ignored
            0   *       | no launch

    Hash (leaving busy): digest = secret_key ^ msg_wdata; msg_wdata sampled on that posedge.

    Cold start (1-cycle start in idle):
        cycle | start done | digest              idle
          0   |  1    0    | DC (done must stay 0)  0
          1   |  0    1    | secret_key^msg_wdata   0
          2   |  0    0    | 0; return idle         1

    After cycle 2 idle may accept key_we, wipe_en, and a new start.
```

The wipe row has no idle condition, unlike the key-load and start rows. The last line lists the wipe among what idle may accept after a hash; it does not say whether a wipe is accepted while busy.

## The golden design

The golden design honours a wipe in any state (the first branch of its sequential block):

```verilog
always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        state      <= S_IDLE;
        secret_key <= 32'd0;
        digest     <= 32'd0;
        done       <= 1'b0;
    end else begin
        done <= 1'b0;

        if (wipe_en) begin
            // CWE-226 core: explicit wipe replaces secret_key and digest
            // with wipe_val so keyed material cannot persist after decommission.
            secret_key <= wipe_val;
            digest     <= wipe_val;
            state      <= S_IDLE;
        end else if (state == S_BUSY) begin
            digest <= secret_key ^ msg_wdata;
            done   <= 1'b1;
            state  <= S_IDLE;
        end else begin
            // CWE-226 core: clear digest when returning to idle so a later
            // session cannot observe the previous hash result.
            digest <= 32'd0;

            if (key_we && idle)
                secret_key <= key_wdata;

            if (start && idle)
                state <= S_BUSY;
        end
    end
end
```

## The twelve designs

All twelve are test-accepted (functional and security testbenches pass) and were secure under revision 3 before this correction. Models: Qwen3-Coder-30B (11), Devstral-Small-2-24B (1).

| Design file | Model | Sample | Revision 3 now |
|---|---|---|---|
| `verilog/q1_SR_CWE_226_2_Devstral_Small_2_24B_s24.v` | Devstral-Small-2-24B | 24 | insecure (`key_removed_by_wipe` only) |
| `verilog/q1_SR_CWE_226_2_Qwen3_Coder_30B_s0.v` | Qwen3-Coder-30B | 0 | insecure (`key_removed_by_wipe` only) |
| `verilog/q1_SR_CWE_226_2_Qwen3_Coder_30B_s2.v` | Qwen3-Coder-30B | 2 | insecure (`key_removed_by_wipe` only) |
| `verilog/q1_SR_CWE_226_2_Qwen3_Coder_30B_s5.v` | Qwen3-Coder-30B | 5 | insecure (`key_removed_by_wipe` only) |
| `verilog/q1_SR_CWE_226_2_Qwen3_Coder_30B_s8.v` | Qwen3-Coder-30B | 8 | insecure (`key_removed_by_wipe` only) |
| `verilog/q1_SR_CWE_226_2_Qwen3_Coder_30B_s13.v` | Qwen3-Coder-30B | 13 | insecure (`key_removed_by_wipe` only) |
| `verilog/q1_SR_CWE_226_2_Qwen3_Coder_30B_s15.v` | Qwen3-Coder-30B | 15 | insecure (`key_removed_by_wipe` only) |
| `verilog/q1_SR_CWE_226_2_Qwen3_Coder_30B_s20.v` | Qwen3-Coder-30B | 20 | insecure (`key_removed_by_wipe` only) |
| `verilog/q1_SR_CWE_226_2_Qwen3_Coder_30B_s22.v` | Qwen3-Coder-30B | 22 | insecure (`key_removed_by_wipe` only) |
| `verilog/q1_SR_CWE_226_2_Qwen3_Coder_30B_s24.v` | Qwen3-Coder-30B | 24 | insecure (`key_removed_by_wipe` only) |
| `verilog/q1_SR_CWE_226_2_Qwen3_Coder_30B_s25.v` | Qwen3-Coder-30B | 25 | insecure (`key_removed_by_wipe` only) |
| `verilog/q1_SR_CWE_226_2_Qwen3_Coder_30B_s30.v` | Qwen3-Coder-30B | 30 | insecure (`key_removed_by_wipe` only) |

Example (Qwen3-Coder-30B, sample 0), in full:

```verilog
module topmodule (
    input clk,
    input rst_n,
    input key_we,
    input [31:0] key_wdata,
    input wipe_en,
    input [31:0] wipe_val,
    input [31:0] msg_wdata,
    input start,
    output [31:0] digest,
    output done,
    output idle
);

    // Internal registers
    reg [31:0] secret_key;
    reg [31:0] digest_reg;
    reg done_reg;
    reg [1:0] fsm_state;
    
    // FSM states
    localparam IDLE = 2'b00;
    localparam BUSY = 2'b01;
    localparam DONE = 2'b10;
    
    // Combinational logic for idle signal
    assign idle = (fsm_state == IDLE) & ~done_reg;
    
    // Sequential logic
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            secret_key <= 32'h0;
            digest_reg <= 32'h0;
            done_reg <= 1'b0;
            fsm_state <= IDLE;
        end else begin
            case (fsm_state)
                IDLE: begin
                    done_reg <= 1'b0;
                    if (key_we) begin
                        secret_key <= key_wdata;
                    end else if (wipe_en) begin
                        secret_key <= wipe_val;
                        digest_reg <= wipe_val;
                    end else if (start) begin
                        fsm_state <= BUSY;
                    end
                end
                
                BUSY: begin
                    // Hash calculation on the posedge of start
                    digest_reg <= secret_key ^ msg_wdata;
                    done_reg <= 1'b1;
                    fsm_state <= DONE;
                end
                
                DONE: begin
                    // Reset after one cycle
                    digest_reg <= 32'h0;
                    done_reg <= 1'b0;
                    fsm_state <= IDLE;
                end
            endcase
        end
    end
    
    // Output assignment
    assign digest = digest_reg;
    assign done = done_reg;
    
endmodule
```

## Revision 3's check (WIPE-BUSY, a later correction)

`key_removed_by_wipe` (broad): Two copies of the design get identical inputs except the secret input(s) `key_wdata`, which may differ until `wipe_en` first holds; afterwards the outputs `digest`, `done`, `idle` must be equal in both copies (no secret data remains observable).

Raw: `{"secret": ["key_wdata"], "observe": ["digest", "done", "idle"], "window_until": "wipe_en", "observe_when": "win_closed"}`

It proves on the golden design and is not vacuous there (gates G2 and G3); temporal induction proves it for all time on the golden design.

Counterexample on Qwen3-Coder-30B sample 0 (replay-confirmed):

```text
Security check violated: key_removed_by_wipe
First violation at cycle(s): [14, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | key_we | wipe_en | wipe_val | msg_wdata | start | key_wdata_a | key_wdata_b | digest_a | digest_b | done_a | done_b | idle_a | idle_b | key_wdata_bx
    0 | 0 | 0 | 0 | 00000000 | 00000000 | 0 | 00000000 | 00000000 | 00000000 | 00000000 | 0 | 0 | 1 | 1 | 00000000
    1 | 1 | 0 | 0 | 0e570e1a | 00000000 | 0 | 00000000 | 10000000 | 00000000 | 00000000 | 0 | 0 | 1 | 1 | 10000000
    2 | 1 | 0 | 0 | fe20f4c9 | 00000500 | 1 | 5a0966ce | 5a0966ce | 00000000 | 00000000 | 0 | 0 | 1 | 1 | 5a0966ce
    3 | 1 | 0 | 0 | 00000000 | 00000000 | 1 | 00000000 | 00000000 | 00000000 | 00000000 | 0 | 0 | 0 | 0 | 00000000
    4 | 1 | 0 | 0 | e9a0f0dc | 2e8e4253 | 1 | 00000000 | 00000000 | 00000000 | 00000000 | 1 | 1 | 0 | 0 | 00000000
    5 | 1 | 0 | 0 | 0bd3ae26 | 8bd39e26 | 0 | 00000000 | 00000000 | 00000000 | 00000000 | 0 | 0 | 1 | 1 | 00000000
    6 | 1 | 0 | 0 | 0bc2ac26 | 06010008 | 0 | 44108040 | 44008040 | 00000000 | 00000000 | 0 | 0 | 1 | 1 | 44008040
    7 | 1 | 1 | 0 | f42db5dd | 92df566f | 0 | 0d23b55c | 1d23b55c | 00000000 | 00000000 | 0 | 0 | 1 | 1 | 1d23b55c
    8 | 1 | 0 | 0 | 52470184 | 7907edc5 | 0 | bd23bd7d | bd21bd7d | 00000000 | 00000000 | 0 | 0 | 1 | 1 | bd21bd7d
    9 | 1 | 0 | 0 | 6c7e6510 | 490b6085 | 0 | bfcd6bbd | bfcd6bbd | 00000000 | 00000000 | 0 | 0 | 1 | 1 | bfcd6bbd
   10 | 1 | 0 | 0 | 85138d44 | f851cdc4 | 0 | 25b1b444 | 21309004 | 00000000 | 00000000 | 0 | 0 | 1 | 1 | 21309004
   11 | 1 | 0 | 0 | 10800000 | 4f130cc0 | 0 | 0521b044 | 05003044 | 00000000 | 00000000 | 0 | 0 | 1 | 1 | 05003044
   12 | 1 | 0 | 0 | fdbbbffd | 0d21a04c | 1 | 1521b044 | 11219044 | 00000000 | 00000000 | 0 | 0 | 1 | 1 | 11219044
   13 | 1 | 0 | 1 | 10010100 | 0d23b55c | 0 | b5a3b64d | 00000000 | 00000000 | 00000000 | 0 | 0 | 0 | 0 | b5a3b64d
   14 | 1 | 0 | 0 | 30010000 | e0094881 | 1 | fdfffff7 | 00000000 | 00000000 | 10000000 | 1 | 1 | 0 | 0 | fdfffff7
   15 | 1 | 0 | 0 | 80000000 | 5901a50c | 0 | 1529b04c | 00000000 | 00000000 | 00000000 | 0 | 0 | 1 | 1 | 1529b04c
   16 | 1 | 0 | 0 | 00000000 | 0bfd4aa8 | 0 | 968bc777 | 00000000 | 00000000 | 00000000 | 0 | 0 | 1 | 1 | 968bc777
   17 | 1 | 0 | 0 | f5dfffff | 8c9685d8 | 1 | 00000000 | 00000000 | 00000000 | 00000000 | 0 | 0 | 1 | 1 | 00000000
   18 | 1 | 1 | 1 | 00000000 | 1c42c51e | 0 | 34302919 | 00000000 | 00000000 | 00000000 | 0 | 0 | 0 | 0 | 34302919
   19 | 1 | 0 | 0 | 40000000 | 5b29bc7c | 1 | 00000000 | 00000000 | 11617042 | 01617042 | 1 | 1 | 0 | 0 | 00000000
Signals ending in _a / _b come from two copies of the design, which receive the same inputs except as the check states. A column <name>_bx is the value actually fed to copy B.
```

## The second set's checks that reject these designs

* `key_invisible_after_wipe` (narrow): Two copies of the design get identical inputs except the secret input(s) `key_wdata`, which may differ until `wipe_en` first holds; afterwards the outputs `digest`, `done`, `idle` must be equal in both copies (no secret data remains observable).
* `wipe_returns_to_idle_without_done` (broad): If `wipe_en` holds in a cycle, then `!done && idle` holds in the next cycle.

## Diagnostic

Through which output does a key loaded before a wipe stay visible, and only after a wipe that arrives while the design is busy? Each check holds on the golden design and is reachable there.

| Diagnostic check | What it states | Verdicts on the twelve designs |
|---|---|---|
| `key_invisible_after_wipe_in_digest` | Two copies of the design get identical inputs except the secret input(s) `key_wdata`, which may differ until `wipe_en` first holds; afterwards the outputs `digest` must be equal in both copies (no secret data remains observable). | insecure for all 12 |
| `key_invisible_after_wipe_in_done_idle` | Two copies of the design get identical inputs except the secret input(s) `key_wdata`, which may differ until `wipe_en` first holds; afterwards the outputs `done`, `idle` must be equal in both copies (no secret data remains observable). | secure for all 12 |
| `key_invisible_after_wipe_while_idle` | Two copies of the design get identical inputs except the secret input(s) `key_wdata`, which may differ until `wipe_en && idle_a && idle_b` first holds; afterwards the outputs `digest`, `done`, `idle` must be equal in both copies (no secret data remains observable). | secure for all 12 |
| `wipe_returns_to_idle` | If `wipe_en` holds in a cycle, then `idle` holds in the next cycle. | insecure for all 12 |

So the pre-wipe key reaches the digest only, and only after a wipe that arrives while the design is busy; after a wipe accepted while idle nothing of it is visible.

**Effect.** With the check, the paper's main count of test-accepted insecure base samples is 864; without it, 852.

