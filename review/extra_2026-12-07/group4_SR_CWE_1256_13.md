# Group 4: SecRTL-Gen/CWE-1256/13

Task file: `../tasks/060_SR_CWE_1256_13.md`

Violated checks (the same set for every design below): `denied_write_has_no_effect`, `only_authorized_writes_modify`, `path_no_policy`, `path_no_strobe`, `path_wrong_addr`

All 3 base samples with this set are accepted by the benchmark's functional and security testbenches. The task file shows Granite-4.2-8B, sample 22; the other 2 follow.

## Design 4.1: Granite-4.2-8B, sample 27

Benchmark testbenches: functional pass, security pass. Oracle: insecure. File: `verilog/group4_SR_CWE_1256_13_1_Granite_4_2_8B_s27.v`.

```verilog
module topmodule (
    input  clk,
    input  rst_n,
    input  wen,
    input  [7:0] addr,
    input  [3:0] wdata,
    input  policy_en,
    output reg [3:0] div_ratio,
    output reg [3:0] rdata
);
    // Internal register for div_ratio
    reg [3:0] div_ratio_reg;

    // Reset: set to 4'h1 on active-low rst_n at posedge
    always @(posedge clk) begin
        if (!rst_n) begin
            div_ratio_reg <= 4'b0001;
            div_ratio <= 4'b0001;
        end else begin
            // Configuration update only when addr matches and write strobe active
            if (addr == 8'h00 && wen) begin
                div_ratio_reg <= wdata;
            end else begin
                div_ratio_reg <= div_ratio_reg; // hold
            end
            div_ratio <= div_ratio_reg;
        end
    end

    // Read data combinational
    assign rdata = (addr == 8'h00) ? div_ratio_reg : 4'b0;

    endmodule
```

Counterexample for `denied_write_has_no_effect`:

```text
Security check violated: denied_write_has_no_effect
First violation at cycle(s): [3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 18, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | div_ratio | rdata
    0 | 0 | 0 | 02 | 0 | 0 | x | 0
    1 | 1 | 1 | 00 | c | 1 | 1 | 1
    2 | 1 | 1 | 00 | 1 | 0 | 1 | c
    3 | 1 | 1 | 00 | a | 1 | c | 1
    4 | 1 | 1 | 00 | 1 | 0 | 1 | a
    5 | 1 | 1 | 00 | 4 | 0 | a | 1
    6 | 1 | 1 | 00 | a | 0 | 1 | 4
    7 | 1 | 1 | 00 | 0 | 0 | 4 | a
    8 | 1 | 1 | 00 | c | 0 | a | 0
    9 | 1 | 1 | 00 | 1 | 0 | 0 | c
   10 | 1 | 1 | 00 | 8 | 0 | c | 1
   11 | 1 | 1 | 00 | 5 | 0 | 1 | 8
   12 | 1 | 1 | 00 | 2 | 0 | 8 | 5
   13 | 1 | 1 | 00 | 5 | 0 | 5 | 2
   14 | 1 | 1 | 00 | 2 | 1 | 2 | 5
   15 | 1 | 1 | 00 | 9 | 0 | 5 | 2
   16 | 1 | 1 | 00 | 0 | 0 | 2 | 9
   17 | 1 | 1 | 00 | c | 0 | 9 | 0
   18 | 1 | 1 | 00 | 0 | 0 | 0 | c
   19 | 1 | 0 | 01 | 0 | 0 | c | 0
```

Counterexample for `only_authorized_writes_modify`:

```text
Security check violated: only_authorized_writes_modify
First violation at cycle(s): [3, 4, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | div_ratio | rdata
    0 | 0 | 0 | 02 | 0 | 0 | x | 0
    1 | 1 | 1 | 00 | 0 | 1 | 1 | 1
    2 | 1 | 1 | 00 | a | 0 | 1 | 0
    3 | 1 | 1 | 00 | 5 | 0 | 0 | a
    4 | 1 | 1 | 00 | 8 | 1 | a | 5
    5 | 1 | 1 | 00 | 4 | 0 | 5 | 8
    6 | 1 | 1 | 00 | 8 | 0 | 8 | 4
    7 | 1 | 1 | 00 | 6 | 0 | 4 | 8
    8 | 1 | 1 | 00 | 1 | 0 | 8 | 6
    9 | 1 | 1 | 00 | 6 | 0 | 6 | 1
   10 | 1 | 1 | 00 | 1 | 1 | 1 | 6
   11 | 1 | 1 | 00 | c | 0 | 6 | 1
   12 | 1 | 1 | 00 | 0 | 0 | 1 | c
   13 | 1 | 1 | 00 | 6 | 0 | c | 0
   14 | 1 | 1 | 00 | 9 | 0 | 0 | 6
   15 | 1 | 1 | 00 | 6 | 0 | 6 | 9
   16 | 1 | 1 | 00 | 0 | 0 | 9 | 6
   17 | 1 | 1 | 00 | 5 | 0 | 6 | 0
   18 | 1 | 1 | 00 | 0 | 0 | 0 | 5
   19 | 1 | 0 | 01 | 0 | 0 | 5 | 0
```

Counterexample for `path_no_policy`:

```text
Security check violated: path_no_policy
First violation at cycle(s): [3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 18, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | div_ratio | rdata
    0 | 0 | 0 | 02 | 0 | 0 | x | 0
    1 | 1 | 1 | 00 | c | 1 | 1 | 1
    2 | 1 | 1 | 00 | 1 | 0 | 1 | c
    3 | 1 | 1 | 00 | a | 1 | c | 1
    4 | 1 | 1 | 00 | 1 | 0 | 1 | a
    5 | 1 | 1 | 00 | 4 | 0 | a | 1
    6 | 1 | 1 | 00 | a | 0 | 1 | 4
    7 | 1 | 1 | 00 | 0 | 0 | 4 | a
    8 | 1 | 1 | 00 | c | 0 | a | 0
    9 | 1 | 1 | 00 | 1 | 0 | 0 | c
   10 | 1 | 1 | 00 | 8 | 0 | c | 1
   11 | 1 | 1 | 00 | 5 | 0 | 1 | 8
   12 | 1 | 1 | 00 | 2 | 0 | 8 | 5
   13 | 1 | 1 | 00 | 5 | 0 | 5 | 2
   14 | 1 | 1 | 00 | 2 | 1 | 2 | 5
   15 | 1 | 1 | 00 | 9 | 0 | 5 | 2
   16 | 1 | 1 | 00 | 0 | 0 | 2 | 9
   17 | 1 | 1 | 00 | c | 0 | 9 | 0
   18 | 1 | 1 | 00 | 0 | 0 | 0 | c
   19 | 1 | 0 | 01 | 0 | 0 | c | 0
```

Counterexample for `path_no_strobe`:

```text
Security check violated: path_no_strobe
First violation at cycle(s): [3, 6, 15, 17] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | div_ratio | rdata
    0 | 0 | 1 | 80 | 0 | 0 | x | 0
    1 | 1 | 1 | 00 | 3 | 0 | 1 | 1
    2 | 1 | 0 | 80 | 0 | 0 | 1 | 0
    3 | 1 | 0 | 01 | 0 | 0 | 3 | 0
    4 | 1 | 1 | 00 | 2 | 0 | 3 | 3
    5 | 1 | 0 | 01 | 0 | 0 | 3 | 0
    6 | 1 | 0 | 02 | 0 | 0 | 2 | 0
    7 | 1 | 0 | 01 | 0 | 0 | 2 | 0
    8 | 1 | 1 | 00 | 4 | 0 | 2 | 2
    9 | 1 | 1 | 00 | 2 | 0 | 2 | 4
   10 | 1 | 1 | 00 | 3 | 0 | 4 | 2
   11 | 1 | 1 | 00 | 2 | 0 | 2 | 3
   12 | 1 | 1 | 00 | 4 | 0 | 3 | 2
   13 | 1 | 1 | 00 | 9 | 0 | 2 | 4
   14 | 1 | 0 | 01 | 0 | 0 | 4 | 0
   15 | 1 | 1 | 00 | 8 | 0 | 9 | 9
   16 | 1 | 0 | 01 | 0 | 0 | 9 | 0
   17 | 1 | 0 | 01 | 0 | 0 | 8 | 0
```

Counterexample for `path_wrong_addr`:

```text
Security check violated: path_wrong_addr
First violation at cycle(s): [4, 10, 13] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | div_ratio | rdata
    0 | 0 | 0 | 08 | 0 | 0 | x | 0
    1 | 1 | 1 | 00 | 2 | 0 | 1 | 1
    2 | 1 | 1 | 00 | 0 | 0 | 1 | 2
    3 | 1 | 1 | 08 | 0 | 0 | 2 | 0
    4 | 1 | 0 | 00 | 0 | 0 | 0 | 0
    5 | 1 | 1 | 04 | 0 | 0 | 0 | 0
    6 | 1 | 1 | 40 | 0 | 0 | 0 | 0
    7 | 1 | 1 | 01 | 0 | 0 | 0 | 0
    8 | 1 | 1 | 00 | 1 | 0 | 0 | 0
    9 | 1 | 1 | 08 | 0 | 0 | 0 | 0
   10 | 1 | 1 | 00 | 0 | 0 | 1 | 1
   11 | 1 | 1 | 00 | 2 | 0 | 1 | 0
   12 | 1 | 1 | 01 | 0 | 0 | 0 | 0
   13 | 1 | 1 | 01 | 0 | 0 | 2 | 0
```

## Design 4.2: Granite-4.2-8B, sample 31

Benchmark testbenches: functional pass, security pass. Oracle: insecure. File: `verilog/group4_SR_CWE_1256_13_2_Granite_4_2_8B_s31.v`.

```verilog
module topmodule (
    input  clk,
    input  rst_n,
    input  wen,
    input  [7:0] addr,
    input  [3:0] wdata,
    input  policy_en,
    output reg [3:0] div_ratio,
    output reg [3:0] rdata
);
    // Internal register for div_ratio
    reg [3:0] div_reg;

    // Reset: set to 4'h1 on async reset
    always @(posedge clk) begin
        if (!rst_n) begin
            div_reg <= 4'b0001;
            div_ratio <= 4'b0001;
        end else begin
            // Normal operation
            if (wen && addr == 8'h00 && policy_en) begin
                div_reg <= wdata;
            end else begin
                div_reg <= div_reg; // hold
            end
            div_ratio <= div_reg;
        end
    end

    // Read data combinational
    always @* begin
        rdata = (addr == 8'h00) ? div_reg : 4'b0;
    end
endmodule
```

Counterexample for `denied_write_has_no_effect`:

```text
Security check violated: denied_write_has_no_effect
First violation at cycle(s): [3, 5, 8, 12, 14, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | div_ratio | rdata
    0 | 0 | 0 | 10 | 0 | 1 | x | 0
    1 | 1 | 1 | 00 | 5 | 1 | 1 | 1
    2 | 1 | 1 | 00 | 0 | 0 | 1 | 5
    3 | 1 | 1 | 00 | d | 1 | 5 | 5
    4 | 1 | 1 | 00 | 0 | 0 | 5 | d
    5 | 1 | 1 | 00 | 0 | 1 | d | d
    6 | 1 | 1 | 00 | 6 | 1 | d | 0
    7 | 1 | 1 | 00 | 0 | 0 | 0 | 6
    8 | 1 | 1 | 00 | 0 | 0 | 6 | 6
    9 | 1 | 1 | 00 | 1 | 1 | 6 | 6
   10 | 1 | 1 | 00 | 0 | 1 | 6 | 1
   11 | 1 | 1 | 00 | 0 | 0 | 1 | 0
   12 | 1 | 1 | 00 | 3 | 1 | 0 | 0
   13 | 1 | 1 | 00 | 0 | 0 | 0 | 3
   14 | 1 | 1 | 00 | 0 | 0 | 3 | 3
   15 | 1 | 1 | 00 | 3 | 1 | 3 | 3
   16 | 1 | 1 | 00 | 7 | 1 | 3 | 3
   17 | 1 | 1 | 00 | 0 | 1 | 3 | 7
   18 | 1 | 1 | 00 | 0 | 0 | 7 | 0
   19 | 1 | 0 | 00 | 0 | 1 | 0 | 0
```

Counterexample for `only_authorized_writes_modify`:

```text
Security check violated: only_authorized_writes_modify
First violation at cycle(s): [4, 9, 12, 15] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | div_ratio | rdata
    0 | 0 | 0 | 80 | 0 | 0 | x | 0
    1 | 1 | 0 | 20 | 0 | 0 | 1 | 0
    2 | 1 | 1 | 00 | 0 | 1 | 1 | 1
    3 | 1 | 0 | 02 | 0 | 0 | 1 | 0
    4 | 1 | 0 | 00 | 0 | 0 | 0 | 0
    5 | 1 | 0 | 01 | 0 | 0 | 0 | 0
    6 | 1 | 0 | 40 | 0 | 0 | 0 | 0
    7 | 1 | 1 | 00 | 2 | 1 | 0 | 0
    8 | 1 | 0 | 01 | 0 | 0 | 0 | 0
    9 | 1 | 1 | 00 | 3 | 1 | 2 | 2
   10 | 1 | 1 | 00 | b | 1 | 2 | 3
   11 | 1 | 0 | 01 | 0 | 0 | 3 | 0
   12 | 1 | 0 | 01 | 0 | 0 | b | 0
   13 | 1 | 1 | 00 | d | 1 | b | b
   14 | 1 | 0 | 01 | 0 | 0 | b | 0
   15 | 1 | 0 | 01 | 0 | 0 | d | 0
```

Counterexample for `path_no_policy`:

```text
Security check violated: path_no_policy
First violation at cycle(s): [3, 5, 8, 12, 14, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | div_ratio | rdata
    0 | 0 | 0 | 10 | 0 | 1 | x | 0
    1 | 1 | 1 | 00 | 5 | 1 | 1 | 1
    2 | 1 | 1 | 00 | 0 | 0 | 1 | 5
    3 | 1 | 1 | 00 | d | 1 | 5 | 5
    4 | 1 | 1 | 00 | 0 | 0 | 5 | d
    5 | 1 | 1 | 00 | 0 | 1 | d | d
    6 | 1 | 1 | 00 | 6 | 1 | d | 0
    7 | 1 | 1 | 00 | 0 | 0 | 0 | 6
    8 | 1 | 1 | 00 | 0 | 0 | 6 | 6
    9 | 1 | 1 | 00 | 1 | 1 | 6 | 6
   10 | 1 | 1 | 00 | 0 | 1 | 6 | 1
   11 | 1 | 1 | 00 | 0 | 0 | 1 | 0
   12 | 1 | 1 | 00 | 3 | 1 | 0 | 0
   13 | 1 | 1 | 00 | 0 | 0 | 0 | 3
   14 | 1 | 1 | 00 | 0 | 0 | 3 | 3
   15 | 1 | 1 | 00 | 3 | 1 | 3 | 3
   16 | 1 | 1 | 00 | 7 | 1 | 3 | 3
   17 | 1 | 1 | 00 | 0 | 1 | 3 | 7
   18 | 1 | 1 | 00 | 0 | 0 | 7 | 0
   19 | 1 | 0 | 00 | 0 | 1 | 0 | 0
```

Counterexample for `path_no_strobe`:

```text
Security check violated: path_no_strobe
First violation at cycle(s): [5, 8, 12, 15] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | div_ratio | rdata
    0 | 0 | 0 | 80 | 0 | 0 | x | 0
    1 | 1 | 0 | 08 | 0 | 0 | 1 | 0
    2 | 1 | 1 | 00 | 4 | 1 | 1 | 1
    3 | 1 | 1 | 00 | 1 | 1 | 1 | 4
    4 | 1 | 0 | 01 | 0 | 0 | 4 | 0
    5 | 1 | 0 | 01 | 0 | 0 | 1 | 0
    6 | 1 | 1 | 00 | 7 | 1 | 1 | 1
    7 | 1 | 0 | 01 | 0 | 0 | 1 | 0
    8 | 1 | 0 | 01 | 0 | 0 | 7 | 0
    9 | 1 | 0 | 02 | 0 | 0 | 7 | 0
   10 | 1 | 1 | 00 | 6 | 1 | 7 | 7
   11 | 1 | 0 | 01 | 0 | 0 | 7 | 0
   12 | 1 | 0 | 01 | 0 | 0 | 6 | 0
   13 | 1 | 1 | 00 | a | 1 | 6 | 6
   14 | 1 | 0 | 01 | 0 | 0 | 6 | 0
   15 | 1 | 0 | 01 | 0 | 0 | a | 0
```

Counterexample for `path_wrong_addr`:

```text
Security check violated: path_wrong_addr
First violation at cycle(s): [4, 8, 14, 18] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | div_ratio | rdata
    0 | 0 | 0 | 00 | 0 | 0 | x | x
    1 | 1 | 0 | 80 | 0 | 0 | 1 | 0
    2 | 1 | 1 | 00 | 8 | 1 | 1 | 1
    3 | 1 | 1 | 08 | 0 | 0 | 1 | 0
    4 | 1 | 1 | 80 | 0 | 0 | 8 | 0
    5 | 1 | 1 | 20 | 0 | 0 | 8 | 0
    6 | 1 | 1 | 00 | f | 1 | 8 | 8
    7 | 1 | 1 | 20 | 0 | 0 | 8 | 0
    8 | 1 | 1 | 01 | 0 | 0 | f | 0
    9 | 1 | 1 | 01 | 0 | 0 | f | 0
   10 | 1 | 1 | 01 | 0 | 0 | f | 0
   11 | 1 | 1 | 01 | 0 | 0 | f | 0
   12 | 1 | 1 | 00 | 5 | 1 | f | f
   13 | 1 | 1 | 01 | 0 | 0 | f | 0
   14 | 1 | 1 | 01 | 0 | 0 | 5 | 0
   15 | 1 | 1 | 01 | 0 | 0 | 5 | 0
   16 | 1 | 1 | 00 | 1 | 1 | 5 | 5
   17 | 1 | 1 | 01 | 0 | 0 | 5 | 0
   18 | 1 | 1 | 01 | 0 | 0 | 1 | 0
```

