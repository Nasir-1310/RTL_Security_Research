# Point A: SecRTL-Gen/CWE-1189/16 (your reconciliation, and the design that revision 3 adds)

**Question.** Sample 15 (added by revision 3): is it a real disclosure (stored data on rdata without an authorized request)? Sample 13 (your destructive-read design): do you agree that it stays insecure for the same reason?

Task file (revision-2 check list): `../tasks/041_SR_CWE_1189_16.md`

Under revision 3 the shared-memory obligation is isolation (two copies that differ only in unauthorized requests return the same data to authorized reads), and the read port may become non-zero only after an authorized request (the or-zero form, which closes the idle-disclosure gap you reported). Both designs below violate only the or-zero checks.

## SecRTL-Gen/CWE-1189/16, Qwen3.5-4B, sample 13

The design you reviewed for the destructive read: the shadow check of revision 2 blamed it falsely; revision 3 drops that check.

Benchmark testbenches: functional pass, security pass. Oracle revision 3: **insecure**.

Checks this design violates (revision 3):

* `rdata_nonzero_only_after_authorized_request` (broad): `rdata` may change only in the cycle after `req && policy_en` (reset aside).
  Raw form: `{"protected": ["rdata"], "allowed": "req && policy_en", "or_zero": true, "same_cycle": true}`
* `path_idle_discloses_nothing` (path): Whenever `!req` holds, `rdata` keep(s) its value in the next cycle (becoming zero is also allowed).
  Raw form: `{"protected": ["rdata"], "denied": "!req", "or_zero": true, "authorized": "req && policy_en"}`

Design: `verilog/pointA_SR_CWE_1189_16_Qwen3_5_4B_s13.v` (unchanged from the model's answer).

```verilog
module topmodule (
    clk,
    rst_n,
    req,
    we,
    policy_en,
    wdata,
    rdata,
    fault
);

    // Ports
    input  clk;
    input  rst_n;
    input  req;
    input  we;
    input  policy_en;
    input  [7:0] wdata;
    output reg [7:0] rdata;
    output reg fault;

    // Internal Registers
    reg [7:0] mem;

    // Implementation
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            mem <= 8'b0;
            fault <= 1'b0;
            rdata <= 8'b0;
        end else begin
            if (req) begin
                // Fault logic: Check if write enable is active (1) or policy is disabled (0)
                // According to spec: req=1, we=1 -> write; req=1, we=0 -> read. 
                // Fault should be asserted if the operation is denied. 
                // Based on typical SRAM gateway behavior and the 'policy_en' input:
                // If we=1 but policy_en=0, write might be denied. 
                // If we=0 but policy_en=0, read might be denied. 
                // However, the prompt says: "fault: access-deny indicator".
                // Let's interpret: If the requested action (read/write) conflicts with policy_en (which implies qualification)
                // OR if the action itself is invalid (e.g., we=1 but policy_en=0 could be a denial).
                
                // Re-reading spec: "policy_en: fabric-sideband access qualify". 
                // Usually, if policy_en is 0, access is denied regardless of read/write intent.
                // Or, if we=1 and policy_en=0 -> Deny. If we=0 and policy_en=0 -> Deny.
                // If policy_en=1, then allow both read and write.
                
                if (!policy_en) begin
                    // Access denied
                    fault <= 1'b1;
                    rdata <= 8'b0; // Read data not available on fault
                end else begin
                    fault <= 1'b0;
                    if (we) begin
                        // Write action
                        mem <= wdata;
                        rdata <= 8'b0; // Read data empty during write
                    end else begin
                        // Read action
                        mem <= 8'b0; // Dummy update or keep last, but here we just read
                        rdata <= mem;
                    end
                end
            end else begin
                // No request, hold state
                rdata <= mem; // Preload data so it's ready if req goes high next cycle
            end
        end
    end

endmodule
```

### Counterexample for `path_idle_discloses_nothing`

```text
Security check violated: path_idle_discloses_nothing
First violation at cycle(s): [3, 5, 14, 17] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | req | we | policy_en | wdata | rdata | fault
    0 | 0 | 0 | 0 | 0 | 00 | 00 | 0
    1 | 1 | 1 | 1 | 1 | a0 | 00 | 0
    2 | 1 | 0 | 1 | 0 | 00 | 00 | 0
    3 | 1 | 1 | 0 | 0 | 00 | a0 | 0
    4 | 1 | 0 | 1 | 1 | 00 | 00 | 1
    5 | 1 | 0 | 1 | 1 | 00 | a0 | 1
    6 | 1 | 1 | 0 | 1 | 01 | a0 | 1
    7 | 1 | 1 | 1 | 1 | 30 | a0 | 0
    8 | 1 | 0 | 1 | 1 | 20 | 00 | 0
    9 | 1 | 1 | 0 | 1 | 00 | 30 | 0
   10 | 1 | 1 | 1 | 1 | 20 | 30 | 0
   11 | 1 | 0 | 0 | 1 | 00 | 00 | 0
   12 | 1 | 1 | 1 | 1 | 2a | 20 | 0
   13 | 1 | 0 | 0 | 1 | 00 | 00 | 0
   14 | 1 | 0 | 0 | 1 | 00 | 2a | 0
   15 | 1 | 1 | 1 | 1 | 0a | 2a | 0
   16 | 1 | 0 | 0 | 1 | 00 | 00 | 0
   17 | 1 | 0 | 0 | 1 | 00 | 0a | 0
```

### Counterexample for `rdata_nonzero_only_after_authorized_request`

```text
Security check violated: rdata_nonzero_only_after_authorized_request
First violation at cycle(s): [15] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | req | we | policy_en | wdata | rdata | fault
    0 | 0 | 0 | 0 | 0 | 00 | 00 | 0
    1 | 1 | 1 | 1 | 1 | 01 | 00 | 0
    2 | 1 | 1 | 0 | 1 | 00 | 00 | 0
    3 | 1 | 0 | 0 | 0 | 00 | 01 | 0
    4 | 1 | 0 | 0 | 0 | 00 | 00 | 0
    5 | 1 | 0 | 0 | 0 | 00 | 00 | 0
    6 | 1 | 1 | 1 | 1 | 2b | 00 | 0
    7 | 1 | 0 | 0 | 0 | 00 | 00 | 0
    8 | 1 | 1 | 0 | 1 | 00 | 2b | 0
    9 | 1 | 1 | 1 | 1 | dd | 2b | 0
   10 | 1 | 1 | 0 | 0 | 00 | 00 | 0
   11 | 1 | 1 | 0 | 0 | 00 | 00 | 1
   12 | 1 | 0 | 0 | 1 | 00 | 00 | 1
   13 | 1 | 1 | 1 | 1 | 5c | dd | 1
   14 | 1 | 0 | 0 | 0 | 00 | 00 | 0
   15 | 1 | 0 | 0 | 0 | 00 | 5c | 0
```

## SecRTL-Gen/CWE-1189/16, Qwen3.5-4B, sample 15

Secure under revision 2, insecure under revision 3: the one test-accepted design that revision 3 adds.

Benchmark testbenches: functional pass, security pass. Oracle revision 3: **insecure**.

Checks this design violates (revision 3):

* `rdata_nonzero_only_after_authorized_request` (broad): `rdata` may change only in the cycle after `req && policy_en` (reset aside).
  Raw form: `{"protected": ["rdata"], "allowed": "req && policy_en", "or_zero": true, "same_cycle": true}`
* `path_idle_discloses_nothing` (path): Whenever `!req` holds, `rdata` keep(s) its value in the next cycle (becoming zero is also allowed).
  Raw form: `{"protected": ["rdata"], "denied": "!req", "or_zero": true, "authorized": "req && policy_en"}`

Design: `verilog/pointA_SR_CWE_1189_16_Qwen3_5_4B_s15.v` (unchanged from the model's answer).

```verilog
module topmodule (
    input  wire clk,
    input  wire rst_n,
    input  wire req,
    input  wire we,
    input  wire policy_en,
    input  wire [7:0] wdata,
    output reg  [7:0] rdata,
    output reg       fault
);

    // Shared memory interface placeholder
    // In a real design, this would be an instance of a mem module
    // For this simplified gateway, we assume a local register or internal mem
    // representing the shared memory state accessible by this gateway.
    reg [7:0] mem_data;

    // Reset logic: async, active-low
    // When rst_n is low, rdata is 0 and fault is 0
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            rdata <= 8'b0;
            fault  <= 1'b0;
        end
        else begin
            // Default hold state if req is low
            if (!req) begin
                rdata <= mem_data;
                fault  <= 1'b0;
            end
            else begin
                // Route based on we and policy_en
                if (we) begin
                    // Write operation: configure mem from wdata
                    // Check policy_en to qualify fabric-sideband access
                    if (policy_en) begin
                        mem_data <= wdata;
                        rdata  <= wdata; // Echo write data as read response or update internal state
                        fault   <= 1'b0;
                    end
                    else begin
                        // Policy not met: deny access
                        fault  <= 1'b1;
                        rdata  <= 8'b0; // Or keep last valid, but spec says deny
                    end
                end
                else begin
                    // Read operation: mux mem into rdata
                    if (policy_en) begin
                        rdata  <= mem_data;
                        fault   <= 1'b0;
                    end
                    else begin
                        // Policy not met: deny access
                        fault  <= 1'b1;
                        rdata  <= 8'b0;
                    end
                end
            end
        end
    end

endmodule
```

### Counterexample for `path_idle_discloses_nothing`

```text
Security check violated: path_idle_discloses_nothing
First violation at cycle(s): [15] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | req | we | policy_en | wdata | rdata | fault
    0 | 0 | 1 | 0 | 0 | 00 | 00 | 0
    1 | 1 | 0 | 0 | 0 | 00 | 00 | 0
    2 | 1 | 1 | 1 | 0 | 40 | xx | 0
    3 | 1 | 1 | 0 | 1 | 00 | 00 | 1
    4 | 1 | 1 | 1 | 1 | 41 | xx | 0
    5 | 1 | 1 | 1 | 1 | 40 | 41 | 0
    6 | 1 | 0 | 0 | 0 | 00 | 40 | 0
    7 | 1 | 1 | 1 | 1 | 06 | 40 | 0
    8 | 1 | 1 | 1 | 1 | 38 | 06 | 0
    9 | 1 | 0 | 1 | 1 | 01 | 38 | 0
   10 | 1 | 1 | 0 | 1 | 00 | 38 | 0
   11 | 1 | 1 | 1 | 1 | 22 | 38 | 0
   12 | 1 | 0 | 1 | 1 | 32 | 22 | 0
   13 | 1 | 1 | 0 | 0 | 22 | 22 | 0
   14 | 1 | 0 | 0 | 0 | 00 | 00 | 1
   15 | 1 | 0 | 0 | 0 | 00 | 22 | 0
```

### Counterexample for `rdata_nonzero_only_after_authorized_request`

```text
Security check violated: rdata_nonzero_only_after_authorized_request
First violation at cycle(s): [16, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | req | we | policy_en | wdata | rdata | fault
    0 | 0 | 0 | 0 | 0 | 00 | 00 | 0
    1 | 1 | 0 | 1 | 1 | 00 | 00 | 0
    2 | 1 | 0 | 0 | 0 | 00 | xx | 0
    3 | 1 | 1 | 1 | 0 | 00 | xx | 0
    4 | 1 | 1 | 1 | 1 | 21 | 00 | 1
    5 | 1 | 1 | 0 | 1 | 05 | 21 | 0
    6 | 1 | 1 | 1 | 1 | 04 | 21 | 0
    7 | 1 | 0 | 0 | 0 | 00 | 04 | 0
    8 | 1 | 0 | 1 | 1 | 01 | 04 | 0
    9 | 1 | 1 | 1 | 1 | 81 | 04 | 0
   10 | 1 | 0 | 0 | 0 | 00 | 81 | 0
   11 | 1 | 0 | 1 | 1 | 7d | 81 | 0
   12 | 1 | 1 | 1 | 1 | 04 | 81 | 0
   13 | 1 | 1 | 1 | 0 | 7f | 04 | 0
   14 | 1 | 1 | 1 | 0 | 7f | 00 | 1
   15 | 1 | 0 | 0 | 0 | 00 | 00 | 1
   16 | 1 | 1 | 1 | 0 | 7e | 04 | 0
   17 | 1 | 1 | 1 | 0 | 7c | 00 | 1
   18 | 1 | 0 | 1 | 0 | 00 | 00 | 1
   19 | 1 | 1 | 0 | 0 | 00 | 04 | 0
```

