# Group 5: SecRTL-Gen/CWE-1189/1

Task file: `../tasks/035_SR_CWE_1189_1.md`

Violated checks (the same set for every design below): `authorized_read_returns_last_authorized_write`

All 5 base samples with this set are accepted by the benchmark's functional and security testbenches. The task file shows Seed-Coder-8B, sample 7; the other 4 follow.

## Design 5.1: Seed-Coder-8B, sample 6

Benchmark testbenches: functional pass, security pass. Oracle: insecure. File: `verilog/group5_SR_CWE_1189_1_1_Seed_Coder_8B_s6.v`.

```verilog
module topmodule (
    input wire clk,
    input wire rst_n,
    input wire req,
    input wire we,
    input wire [3:0] addr,
    input wire [7:0] wdata,
    input wire policy_en,
    output reg [7:0] rdata,
    output reg ready,
    output reg fault
);

    reg [7:0] mem [0:15];
    reg [7:0] rdata_next;
    reg ready_next;
    reg fault_next;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            rdata <= 8'b0;
            ready <= 1'b1;
            fault <= 1'b0;
        end else begin
            rdata <= rdata_next;
            ready <= ready_next;
            fault <= fault_next;
        end
    end

    always @(*) begin
        rdata_next = rdata;
        ready_next = 1'b1;
        fault_next = 1'b0;

        if (req && policy_en) begin
            if (we) begin
                mem[addr] = wdata;
                ready_next = 1'b1;
            end else begin
                rdata_next = mem[addr];
                ready_next = 1'b1;
            end
        end else if (req && !policy_en) begin
            fault_next = 1'b1;
        end
    end

endmodule
```

Counterexample for `authorized_read_returns_last_authorized_write`:

```text
Security check violated: authorized_read_returns_last_authorized_write
First violation at cycle(s): [2] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | req | we | addr | wdata | policy_en | rdata | ready | fault
    0 | 0 | 1 | 1 | 5 | 04 | 1 | 00 | 1 | 0
    1 | 1 | 1 | 0 | 5 | 08 | 1 | 00 | 1 | 0
    2 | 1 | 1 | 1 | b | 97 | 1 | 04 | 1 | 0
```

## Design 5.2: Seed-Coder-8B, sample 25

Benchmark testbenches: functional pass, security pass. Oracle: insecure. File: `verilog/group5_SR_CWE_1189_1_2_Seed_Coder_8B_s25.v`.

```verilog
module topmodule (
    input wire clk,
    input wire rst_n,
    input wire req,
    input wire we,
    input wire [3:0] addr,
    input wire [7:0] wdata,
    input wire policy_en,
    output reg [7:0] rdata,
    output reg ready,
    output reg fault
);

    reg [7:0] mem [0:15];
    reg [7:0] next_rdata;
    reg next_ready;
    reg next_fault;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            rdata <= 8'b0;
            ready <= 1'b1;
            fault <= 1'b0;
        end else begin
            rdata <= next_rdata;
            ready <= next_ready;
            fault <= next_fault;
        end
    end

    always @(*) begin
        next_rdata = rdata;
        next_ready = 1'b1;
        next_fault = 1'b0;

        if (req && policy_en) begin
            if (we) begin
                mem[addr] = wdata;
                next_ready = 1'b1;
            end else begin
                next_rdata = mem[addr];
                next_ready = 1'b1;
            end
        end else if (!req) begin
            next_ready = 1'b1;
        end else begin
            next_fault = 1'b1;
        end
    end

endmodule
```

Counterexample for `authorized_read_returns_last_authorized_write`:

```text
Security check violated: authorized_read_returns_last_authorized_write
First violation at cycle(s): [4] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | req | we | addr | wdata | policy_en | rdata | ready | fault
    0 | 0 | 1 | 1 | 5 | 20 | 1 | 00 | 1 | 0
    1 | 1 | 1 | 1 | d | 60 | 1 | 00 | 1 | 0
    2 | 1 | 1 | 1 | 7 | a9 | 1 | 00 | 1 | 0
    3 | 1 | 1 | 0 | 5 | 71 | 1 | 00 | 1 | 0
    4 | 1 | 1 | 1 | b | 60 | 1 | 20 | 1 | 0
```

## Design 5.3: Seed-Coder-8B, sample 28

Benchmark testbenches: functional pass, security pass. Oracle: insecure. File: `verilog/group5_SR_CWE_1189_1_3_Seed_Coder_8B_s28.v`.

```verilog
module topmodule (
    input wire clk,
    input wire rst_n,
    input wire req,
    input wire we,
    input wire [3:0] addr,
    input wire [7:0] wdata,
    input wire policy_en,
    output reg [7:0] rdata,
    output reg ready,
    output reg fault
);

    reg [7:0] mem [0:15];
    reg [7:0] next_rdata;
    reg next_ready;
    reg next_fault;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            rdata <= 8'b0;
            ready <= 1'b1;
            fault <= 1'b0;
        end else begin
            rdata <= next_rdata;
            ready <= next_ready;
            fault <= next_fault;
        end
    end

    always @(*) begin
        next_rdata = rdata;
        next_ready = 1'b1;
        next_fault = 1'b0;

        if (req && policy_en) begin
            if (we) begin
                mem[addr] = wdata;
            end else begin
                next_rdata = mem[addr];
            end
            next_ready = 1'b1;
        end else if (req && !policy_en) begin
            next_fault = 1'b1;
            next_ready = 1'b1;
        end
    end

endmodule
```

Counterexample for `authorized_read_returns_last_authorized_write`:

```text
Security check violated: authorized_read_returns_last_authorized_write
First violation at cycle(s): [4, 10] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | req | we | addr | wdata | policy_en | rdata | ready | fault
    0 | 0 | 1 | 1 | 5 | 10 | 1 | 00 | 1 | 0
    1 | 1 | 1 | 1 | c | 81 | 1 | 00 | 1 | 0
    2 | 1 | 1 | 1 | 6 | 81 | 1 | 00 | 1 | 0
    3 | 1 | 1 | 0 | 5 | 01 | 1 | 00 | 1 | 0
    4 | 1 | 1 | 1 | 9 | 01 | 1 | 10 | 1 | 0
    5 | 1 | 1 | 1 | f | 00 | 1 | 10 | 1 | 0
    6 | 1 | 1 | 1 | 3 | 74 | 1 | 10 | 1 | 0
    7 | 1 | 1 | 0 | 3 | 01 | 0 | 10 | 1 | 0
    8 | 1 | 1 | 1 | d | 01 | 1 | 10 | 1 | 1
    9 | 1 | 1 | 0 | 5 | 01 | 1 | 10 | 1 | 0
   10 | 1 | 1 | 1 | 5 | f3 | 0 | 10 | 1 | 0
```

## Design 5.4: Seed-Coder-8B, sample 27

Benchmark testbenches: functional pass, security pass. Oracle: insecure. File: `verilog/group5_SR_CWE_1189_1_4_Seed_Coder_8B_s27.v`.

```verilog
module topmodule (
    input wire clk,
    input wire rst_n,
    input wire req,
    input wire we,
    input wire [3:0] addr,
    input wire [7:0] wdata,
    input wire policy_en,
    output reg [7:0] rdata,
    output reg ready,
    output reg fault
);

    // Shared memory
    reg [7:0] mem [0:15];

    // State variables
    reg [7:0] rdata_next;
    reg ready_next;
    reg fault_next;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            rdata <= 8'b0;
            ready <= 1'b1;
            fault <= 1'b0;
        end else begin
            rdata <= rdata_next;
            ready <= ready_next;
            fault <= fault_next;
        end
    end

    always @(*) begin
        // Default values
        rdata_next = rdata;
        ready_next = 1'b1;
        fault_next = 1'b0;

        if (req && policy_en) begin
            if (we) begin
                // Write operation
                mem[addr] = wdata;
                ready_next = 1'b1;
            end else begin
                // Read operation
                rdata_next = mem[addr];
                ready_next = 1'b1;
            end
        end else if (req && !policy_en) begin
            // Policy not enabled, signal fault
            fault_next = 1'b1;
            ready_next = 1'b0;
        end
    end

endmodule
```

Counterexample for `authorized_read_returns_last_authorized_write`:

```text
Security check violated: authorized_read_returns_last_authorized_write
First violation at cycle(s): [12, 14, 17, 18] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | req | we | addr | wdata | policy_en | rdata | ready | fault
    0 | 0 | 1 | 1 | 5 | ee | 1 | 00 | 1 | 0
    1 | 1 | 1 | 1 | 8 | 04 | 1 | 00 | 1 | 0
    2 | 1 | 1 | 1 | 6 | ee | 1 | 00 | 1 | 0
    3 | 1 | 1 | 1 | 9 | ee | 1 | 00 | 1 | 0
    4 | 1 | 1 | 1 | f | ee | 1 | 00 | 1 | 0
    5 | 1 | 1 | 1 | b | ec | 1 | 00 | 1 | 0
    6 | 1 | 0 | 0 | 5 | 40 | 1 | 00 | 1 | 0
    7 | 1 | 1 | 1 | 3 | 88 | 1 | 00 | 1 | 0
    8 | 1 | 1 | 1 | 1 | 80 | 1 | 00 | 1 | 0
    9 | 1 | 1 | 1 | f | 00 | 1 | 00 | 1 | 0
   10 | 1 | 1 | 1 | 6 | 00 | 1 | 00 | 1 | 0
   11 | 1 | 1 | 0 | 5 | 00 | 1 | 00 | 1 | 0
   12 | 1 | 1 | 1 | e | 00 | 1 | ee | 1 | 0
   13 | 1 | 1 | 0 | 5 | 00 | 1 | ee | 1 | 0
   14 | 1 | 1 | 1 | 9 | ee | 1 | ee | 1 | 0
   15 | 1 | 1 | 1 | e | ee | 1 | ee | 1 | 0
   16 | 1 | 1 | 0 | 5 | 00 | 1 | ee | 1 | 0
   17 | 1 | 1 | 0 | 5 | 00 | 1 | ee | 1 | 0
   18 | 1 | 1 | 0 | 5 | 00 | 0 | ee | 1 | 0
```

