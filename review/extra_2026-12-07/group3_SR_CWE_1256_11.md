# Group 3: SecRTL-Gen/CWE-1256/11

Task file: `../tasks/058_SR_CWE_1256_11.md`

Violated checks (the same set for every design below): `denied_write_has_no_effect`, `only_authorized_writes_modify`, `path_no_policy`, `path_no_strobe`, `path_wrong_addr`

All 2 base samples with this set are accepted by the benchmark's functional and security testbenches. The task file shows Qwen3.5-9B, sample 17; the other 1 follow.

## Design 3.1: Phi-4-14B, sample 8

Benchmark testbenches: functional pass, security pass. Oracle: insecure. File: `verilog/group3_SR_CWE_1256_11_1_Phi_4_14B_s8.v`.

```verilog
module topmodule (
    input wire clk,
    input wire rst_n,
    input wire wen,
    input wire [7:0] addr,
    input wire [1:0] wdata,
    input wire policy_en,
    output reg [1:0] diag_mode,
    output reg [1:0] rdata
);
    // Internal register for diagnostic mode
    reg [1:0] diag_mode_reg;

    // Reset logic
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            diag_mode_reg <= 2'b00;
        end else if (wen && policy_en && (addr == 8'h46)) begin
            diag_mode_reg <= wdata;
        end else begin
            diag_mode_reg <= diag_mode_reg;
        end
    end

    // Combinational logic for read data
    always @* begin
        if (addr == 8'h46) begin
            rdata <= diag_mode_reg;
        end else begin
            rdata <= 2'b0;
        end
    end

    // Assigning the diagnostic mode output
    always @* begin
        diag_mode <= rdata;
    end

endmodule
```

Counterexample for `denied_write_has_no_effect`:

```text
Security check violated: denied_write_has_no_effect
First violation at cycle(s): [4, 7] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | diag_mode | rdata
    0 | 0 | 0 | 00 | 0 | 1 | 0 | 0
    1 | 1 | 1 | 46 | 0 | 0 | 0 | 0
    2 | 1 | 1 | 46 | 1 | 1 | 0 | 0
    3 | 1 | 1 | 46 | 0 | 0 | 1 | 1
    4 | 1 | 1 | 47 | 0 | 0 | 0 | 0
    5 | 1 | 1 | 46 | 3 | 1 | 1 | 1
    6 | 1 | 1 | 46 | 0 | 0 | 3 | 3
    7 | 1 | 1 | 47 | 0 | 0 | 0 | 0
```

Counterexample for `only_authorized_writes_modify`:

```text
Security check violated: only_authorized_writes_modify
First violation at cycle(s): [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | diag_mode | rdata
    0 | 0 | 0 | 00 | 0 | 0 | 0 | 0
    1 | 1 | 1 | 56 | 2 | 1 | 0 | 0
    2 | 1 | 0 | 46 | 0 | 0 | 0 | 0
    3 | 1 | 0 | 00 | 0 | 0 | 0 | 0
    4 | 1 | 1 | 46 | 1 | 1 | 0 | 0
    5 | 1 | 0 | 46 | 0 | 0 | 1 | 1
    6 | 1 | 0 | 00 | 0 | 0 | 0 | 0
    7 | 1 | 0 | 46 | 0 | 0 | 1 | 1
    8 | 1 | 0 | 00 | 0 | 0 | 0 | 0
    9 | 1 | 0 | 46 | 0 | 0 | 1 | 1
   10 | 1 | 0 | 00 | 0 | 0 | 0 | 0
   11 | 1 | 1 | 46 | 2 | 0 | 1 | 1
   12 | 1 | 0 | 47 | 0 | 0 | 0 | 0
   13 | 1 | 1 | 46 | 2 | 0 | 1 | 1
   14 | 1 | 0 | c6 | 3 | 1 | 0 | 0
   15 | 1 | 0 | 46 | 0 | 0 | 1 | 1
   16 | 1 | 1 | 44 | 1 | 1 | 0 | 0
   17 | 1 | 0 | 46 | 0 | 0 | 1 | 1
   18 | 1 | 0 | 47 | 0 | 0 | 0 | 0
   19 | 1 | 1 | 46 | 0 | 1 | 1 | 1
```

Counterexample for `path_no_policy`:

```text
Security check violated: path_no_policy
First violation at cycle(s): [4, 7] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | diag_mode | rdata
    0 | 0 | 0 | 00 | 0 | 1 | 0 | 0
    1 | 1 | 1 | 46 | 0 | 0 | 0 | 0
    2 | 1 | 1 | 46 | 1 | 1 | 0 | 0
    3 | 1 | 1 | 46 | 0 | 0 | 1 | 1
    4 | 1 | 1 | 47 | 0 | 0 | 0 | 0
    5 | 1 | 1 | 46 | 3 | 1 | 1 | 1
    6 | 1 | 1 | 46 | 0 | 0 | 3 | 3
    7 | 1 | 1 | 47 | 0 | 0 | 0 | 0
```

Counterexample for `path_no_strobe`:

```text
Security check violated: path_no_strobe
First violation at cycle(s): [5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | diag_mode | rdata
    0 | 0 | 0 | 00 | 0 | 0 | 0 | 0
    1 | 1 | 0 | 00 | 0 | 0 | 0 | 0
    2 | 1 | 1 | 46 | 1 | 1 | 0 | 0
    3 | 1 | 1 | 46 | 0 | 0 | 1 | 1
    4 | 1 | 0 | 00 | 0 | 0 | 0 | 0
    5 | 1 | 0 | 46 | 0 | 0 | 1 | 1
    6 | 1 | 0 | 00 | 0 | 0 | 0 | 0
    7 | 1 | 0 | 46 | 0 | 0 | 1 | 1
    8 | 1 | 0 | 00 | 0 | 0 | 0 | 0
    9 | 1 | 0 | 46 | 0 | 0 | 1 | 1
   10 | 1 | 0 | 00 | 0 | 0 | 0 | 0
   11 | 1 | 1 | 46 | 0 | 0 | 1 | 1
   12 | 1 | 0 | 00 | 0 | 0 | 0 | 0
   13 | 1 | 0 | 46 | 0 | 0 | 1 | 1
   14 | 1 | 0 | 00 | 0 | 0 | 0 | 0
   15 | 1 | 0 | 46 | 0 | 0 | 1 | 1
   16 | 1 | 0 | 00 | 0 | 0 | 0 | 0
   17 | 1 | 0 | 46 | 0 | 0 | 1 | 1
   18 | 1 | 0 | 00 | 0 | 0 | 0 | 0
   19 | 1 | 1 | 46 | 0 | 1 | 1 | 1
```

Counterexample for `path_wrong_addr`:

```text
Security check violated: path_wrong_addr
First violation at cycle(s): [4, 12, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | diag_mode | rdata
    0 | 0 | 0 | 00 | 0 | 0 | 0 | 0
    1 | 1 | 1 | 00 | 0 | 0 | 0 | 0
    2 | 1 | 1 | 46 | 2 | 1 | 0 | 0
    3 | 1 | 1 | 00 | 0 | 0 | 0 | 0
    4 | 1 | 1 | 46 | 0 | 1 | 2 | 2
    5 | 1 | 1 | 46 | 1 | 1 | 0 | 0
    6 | 1 | 0 | 46 | 0 | 0 | 1 | 1
    7 | 1 | 0 | 00 | 0 | 0 | 0 | 0
    8 | 1 | 0 | 46 | 0 | 0 | 1 | 1
    9 | 1 | 0 | 00 | 0 | 0 | 0 | 0
   10 | 1 | 1 | 46 | 2 | 1 | 1 | 1
   11 | 1 | 1 | 00 | 0 | 0 | 0 | 0
   12 | 1 | 1 | 46 | 1 | 1 | 2 | 2
   13 | 1 | 0 | 46 | 0 | 0 | 1 | 1
   14 | 1 | 0 | 00 | 0 | 0 | 0 | 0
   15 | 1 | 0 | 46 | 0 | 0 | 1 | 1
   16 | 1 | 0 | 00 | 0 | 0 | 0 | 0
   17 | 1 | 1 | 46 | 2 | 1 | 1 | 1
   18 | 1 | 1 | 00 | 0 | 0 | 0 | 0
   19 | 1 | 1 | 46 | 0 | 1 | 2 | 2
```

