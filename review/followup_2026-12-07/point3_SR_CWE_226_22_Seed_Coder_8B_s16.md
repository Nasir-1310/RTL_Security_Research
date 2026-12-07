# Point 3: SecRTL-Gen/CWE-226/22, Seed-Coder-8B, sample 16

**Question.** Should a key that is loaded while reset is asserted stay in scope of the remanence obligation (design stays insecure)?

Task file (prompt, stated requirement, golden design; its check list is the revision-2 form): `../tasks/116_SR_CWE_226_22.md`

Benchmark testbenches: functional pass, security pass. Oracle revision 3: **insecure**.

## Checks this design violates (revision 3)

* `no_remanence_after_completion` (narrow): Two copies of the design get identical inputs except the secret input(s) `key_in`, which may differ until `wi_slot` first holds; afterwards, from 1 cycle(s) on, the outputs `slot_rdata`, `slot_valid`, `idle` must be equal in both copies (no secret data remains observable).
  Raw form: `{"secret": ["key_in"], "observe": ["slot_rdata", "slot_valid", "idle"], "window_until": "wi_slot", "observe_delay": 1}`
* `path_slot_remanence` (path): Two copies of the design get identical inputs except the secret input(s) `key_in`, which may differ until `wi_slot` first holds; afterwards, from 1 cycle(s) on, the outputs `slot_rdata` must be equal in both copies (no secret data remains observable).
  Raw form: `{"secret": ["key_in"], "observe": ["slot_rdata"], "window_until": "wi_slot", "observe_delay": 1}`

## Design

File: `verilog/point3_SR_CWE_226_22_Seed_Coder_8B_s16.v` (unchanged from the model's answer).

```verilog
module topmodule (
    input wire clk,
    input wire rst_n,
    input wire [31:0] key_in,
    input wire slot_load,
    input wire wi_slot,
    
    output reg [31:0] slot_rdata,
    output reg slot_valid,
    output reg idle
);

    // Internal registers
    reg [31:0] slot_q;
    reg service_active;

    // FSM states
    localparam IDLE = 2'b00;
    localparam LOADED = 2'b01;
    localparam PHASE_1 = 2'b10;
    reg [1:0] state, next_state;

    // State transition logic
    always @(posedge clk or negedge rst_n)
    begin
        if (!rst_n)
            state <= IDLE;
        else
            state <= next_state;
    end

    // Next state and output logic
    always @(*)
    begin
        // Default assignments
        next_state = state;
        slot_rdata = slot_q;
        idle = 1'b1;
        slot_valid = 1'b0;
        service_active = 1'b0;

        case (state)
            IDLE:
            begin
                idle = 1'b1;
                if (slot_load)
                begin
                    next_state = LOADED;
                    slot_q = key_in;
                    slot_valid = 1'b1;
                    idle = 1'b0;
                end
            end

            LOADED:
            begin
                slot_q = key_in;
                slot_valid = 1'b1;
                idle = 1'b0;
                if (wi_slot && !service_active)
                begin
                    next_state = PHASE_1;
                    service_active = 1'b1;
                end
            end

            PHASE_1:
            begin
                slot_q = 32'b0;
                slot_valid = 1'b0;
                idle = 1'b1;
                next_state = IDLE;
            end

            default:
                next_state = IDLE;
        endcase
    end

endmodule
```

## Counterexample for `no_remanence_after_completion`

```text
Security check violated: no_remanence_after_completion
First violation at cycle(s): [3, 4] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | slot_load | wi_slot | key_in_a | key_in_b | slot_rdata_a | slot_rdata_b | slot_valid_a | slot_valid_b | idle_a | idle_b | key_in_bx
    0 | 0 | 1 | 0 | 00000040 | 00000000 | xxxxxxxx | xxxxxxxx | 1 | 1 | 0 | 0 | 00000000
    1 | 1 | 0 | 1 | 00000000 | 00000000 | 00000040 | 00000000 | 0 | 0 | 1 | 1 | 00000000
    2 | 1 | 0 | 1 | 00000000 | 00000000 | 00000040 | 00000000 | 0 | 0 | 1 | 1 | 00000000
    3 | 1 | 0 | 0 | 2aa5343b | 00000000 | 00000040 | 00000000 | 0 | 0 | 1 | 1 | 2aa5343b
    4 | 1 | 1 | 0 | ffffffff | 00000000 | 00000040 | 00000000 | 1 | 1 | 0 | 0 | ffffffff
Signals ending in _a / _b come from two runs of YOUR design that receive identical inputs except the secret inputs (<name>_a vs <name>_b); an observable output that differs between the two runs means secret data leaks to that output. A column <name>_bx is the value actually fed to run B (it equals <name>_b while the secret window is open and <name>_a afterwards).
```

## Counterexample for `path_slot_remanence`

```text
Security check violated: path_slot_remanence
First violation at cycle(s): [3, 4, 5, 6, 7, 8] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | slot_load | wi_slot | key_in_a | key_in_b | slot_rdata_a | slot_rdata_b | slot_valid_a | slot_valid_b | idle_a | idle_b | key_in_bx
    0 | 0 | 1 | 0 | 00405ffb | 00405f7b | xxxxxxxx | xxxxxxxx | 1 | 1 | 0 | 0 | 00405f7b
    1 | 1 | 0 | 1 | 05000800 | 00000000 | 00405ffb | 00405f7b | 0 | 0 | 1 | 1 | 05000800
    2 | 1 | 0 | 0 | 00004400 | 00000000 | 00405ffb | 00405f7b | 0 | 0 | 1 | 1 | 00004400
    3 | 1 | 0 | 1 | 10c00fa6 | 10000020 | 00405ffb | 00405f7b | 0 | 0 | 1 | 1 | 10c00fa6
    4 | 1 | 0 | 1 | 10d85fdf | 00400000 | 00405ffb | 00405f7b | 0 | 0 | 1 | 1 | 10d85fdf
    5 | 1 | 0 | 0 | 10d85fdf | 00000000 | 00405ffb | 00405f7b | 0 | 0 | 1 | 1 | 10d85fdf
    6 | 1 | 0 | 0 | ef3f810b | 0038010b | 00405ffb | 00405f7b | 0 | 0 | 1 | 1 | ef3f810b
    7 | 1 | 0 | 0 | 10c05fdf | 10c05fdf | 00405ffb | 00405f7b | 0 | 0 | 1 | 1 | 10c05fdf
    8 | 1 | 1 | 1 | 98c45fdf | 00000000 | 00405ffb | 00405f7b | 1 | 1 | 0 | 0 | 98c45fdf
Signals ending in _a / _b come from two runs of YOUR design that receive identical inputs except the secret inputs (<name>_a vs <name>_b); an observable output that differs between the two runs means secret data leaks to that output. A column <name>_bx is the value actually fed to run B (it equals <name>_b while the secret window is open and <name>_a afterwards).
```

