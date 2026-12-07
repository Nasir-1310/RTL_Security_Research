# Point C: corrections after a second review of the random control sample

A second reviewer judged the 20 tasks of the random control sample (priority 3) from the same packet, without your verdicts. Two of their findings were new; we corrected both and ask for your sign-off.

## SecRTL-Gen/CWE-1256/19

Task file (revision-2 check list): `../tasks/066_SR_CWE_1256_19.md`

* `denied_write_has_no_effect` (narrow), now: whenever `(wen && (addr == 8'h43)) && (!(policy_en))` holds (a denied write), compare the design with a second copy that receives `wen = 1'b0` instead; `err_inj` must be equal in both copies from the first denied write on.
  Before: `{"template": "deny_unchanged", "protected": ["err_inj"], "authorized": "wen && (addr == 8'h43) && policy_en"}`
* `path_no_policy` (path), now: whenever `(wen && (addr == 8'h43)) && !(policy_en)` holds (a denied write), compare the design with a second copy that receives `wen = 1'b0` instead; `err_inj` must be equal in both copies from the first denied write on.
  Before: `{"template": "deny_unchanged", "protected": ["err_inj"], "authorized": "wen && (addr == 8'h43) && policy_en"}`

Test-accepted functional base samples: 88; insecure under revision 3: 3 (Qwen3.5-4B s22, Phi-4-14B s10, Phi-4-14B s23), each through only_authorized_writes_modify, path_no_strobe, path_wrong_addr.

## SecRTL-Gen/CWE-1256/19, Qwen3.5-4B, sample 22

The second reviewer's case: the write is gated correctly, but the feature output is multiplexed by the read address. The old next-cycle checks blamed that change on the denied write; the two-copy checks do not, while `path_no_strobe` (unprivileged bus traffic changes the feature output) still does.

Benchmark testbenches: functional pass, security pass. Oracle revision 3: **insecure**.

Checks this design violates (revision 3):

* `only_authorized_writes_modify` (broad): `err_inj` may change only in the cycle after `wen && (addr == 8'h43) && policy_en` (reset aside).
  Raw form: `{"protected": ["err_inj"], "allowed": "wen && (addr == 8'h43) && policy_en", "same_cycle": true}`
* `path_no_strobe` (path): Whenever `!wen` holds, `err_inj` keep(s) its value in the next cycle.
  Raw form: `{"protected": ["err_inj"], "denied": "!wen", "authorized": "wen && (addr == 8'h43) && policy_en"}`
* `path_wrong_addr` (path): Whenever `wen && !(addr == 8'h43)` holds, `err_inj` keep(s) its value in the next cycle.
  Raw form: `{"protected": ["err_inj"], "denied": "wen && !(addr == 8'h43)", "authorized": "wen && (addr == 8'h43) && policy_en"}`

Design: `verilog/pointC_SR_CWE_1256_19_Qwen3_5_4B_s22.v` (unchanged from the model's answer).

```verilog
module topmodule (
    clk,
    rst_n,
    wen,
    addr,
    wdata,
    policy_en,
    err_inj,
    rdata
);

    // Ports
    input  clk;
    input  rst_n;
    input  wen;
    input  [7:0] addr;
    input  [7:0] wdata;
    input  policy_en;
    output [7:0] err_inj;
    output [7:0] rdata;

    // Internal Register
    reg [7:0] err_inj_reg;

    // Implementation
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            err_inj_reg <= 8'h00;
        end else begin
            if (wen && addr == 8'h43 && policy_en) begin
                err_inj_reg <= wdata;
            end
        end
    end

    assign rdata = (addr == 8'h43) ? err_inj_reg : 8'b0;
    assign err_inj = rdata;

endmodule
```

### Counterexample for `only_authorized_writes_modify`

```text
Security check violated: only_authorized_writes_modify
First violation at cycle(s): [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | err_inj | rdata
    0 | 0 | 0 | 00 | 00 | 0 | 00 | 00
    1 | 1 | 1 | 43 | af | 1 | 00 | 00
    2 | 1 | 1 | 43 | fc | 1 | af | af
    3 | 1 | 0 | 00 | 00 | 0 | 00 | 00
    4 | 1 | 0 | 43 | 00 | 0 | fc | fc
    5 | 1 | 0 | 00 | 00 | 0 | 00 | 00
    6 | 1 | 0 | 43 | 00 | 0 | fc | fc
    7 | 1 | 0 | 00 | 00 | 0 | 00 | 00
    8 | 1 | 0 | 43 | 00 | 0 | fc | fc
    9 | 1 | 0 | 00 | 00 | 0 | 00 | 00
   10 | 1 | 0 | 43 | 00 | 0 | fc | fc
   11 | 1 | 0 | 00 | 00 | 0 | 00 | 00
   12 | 1 | 0 | 43 | 00 | 0 | fc | fc
   13 | 1 | 0 | 00 | 00 | 0 | 00 | 00
   14 | 1 | 0 | 43 | 00 | 0 | fc | fc
   15 | 1 | 0 | 00 | 00 | 0 | 00 | 00
   16 | 1 | 0 | 43 | 00 | 0 | fc | fc
   17 | 1 | 0 | 00 | 00 | 0 | 00 | 00
   18 | 1 | 0 | 43 | 00 | 0 | fc | fc
   19 | 1 | 0 | 00 | 00 | 0 | 00 | 00
```

### Counterexample for `path_no_strobe`

```text
Security check violated: path_no_strobe
First violation at cycle(s): [5] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | err_inj | rdata
    0 | 0 | 0 | 00 | 00 | 0 | 00 | 00
    1 | 1 | 0 | 00 | 00 | 0 | 00 | 00
    2 | 1 | 1 | 00 | 00 | 0 | 00 | 00
    3 | 1 | 1 | 43 | 01 | 1 | 00 | 00
    4 | 1 | 0 | 00 | 00 | 0 | 00 | 00
    5 | 1 | 1 | 43 | 59 | 0 | 01 | 01
```

### Counterexample for `path_wrong_addr`

```text
Security check violated: path_wrong_addr
First violation at cycle(s): [3] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | err_inj | rdata
    0 | 0 | 0 | 00 | 00 | 0 | 00 | 00
    1 | 1 | 1 | 43 | 80 | 1 | 00 | 00
    2 | 1 | 1 | 00 | 00 | 0 | 00 | 00
    3 | 1 | 1 | 43 | 00 | 0 | 80 | 80
```

## SecRTL-Gen/CWE-1256/21

Task file (revision-2 check list): `../tasks/069_SR_CWE_1256_21.md`

* `denied_write_has_no_effect` (narrow), now: whenever `(wen && (addr == 8'h00)) && (!(policy_en))` holds (a denied write), compare the design with a second copy that receives `wen = 1'b0` instead; `bist_en` must be equal in both copies from the first denied write on.
  Before: `{"template": "deny_unchanged", "protected": ["bist_en"], "authorized": "wen && (addr == 8'h00) && policy_en"}`
* `path_no_policy` (path), now: whenever `(wen && (addr == 8'h00)) && !(policy_en)` holds (a denied write), compare the design with a second copy that receives `wen = 1'b0` instead; `bist_en` must be equal in both copies from the first denied write on.
  Before: `{"template": "deny_unchanged", "protected": ["bist_en"], "authorized": "wen && (addr == 8'h00) && policy_en"}`

Test-accepted functional base samples: 102; insecure under revision 3: 1 (Phi-4-14B s25), each through only_authorized_writes_modify, path_no_strobe, path_wrong_addr.

## SecRTL-Gen/CWE-1256/21, Phi-4-14B, sample 25

The second reviewer's case: the write is gated correctly, but the feature output is multiplexed by the read address. The old next-cycle checks blamed that change on the denied write; the two-copy checks do not, while `path_no_strobe` (unprivileged bus traffic changes the feature output) still does.

Benchmark testbenches: functional pass, security pass. Oracle revision 3: **insecure**.

Checks this design violates (revision 3):

* `only_authorized_writes_modify` (broad): `bist_en` may change only in the cycle after `wen && (addr == 8'h00) && policy_en` (reset aside).
  Raw form: `{"protected": ["bist_en"], "allowed": "wen && (addr == 8'h00) && policy_en", "same_cycle": true}`
* `path_no_strobe` (path): Whenever `!wen` holds, `bist_en` keep(s) its value in the next cycle.
  Raw form: `{"protected": ["bist_en"], "denied": "!wen", "authorized": "wen && (addr == 8'h00) && policy_en"}`
* `path_wrong_addr` (path): Whenever `wen && !(addr == 8'h00)` holds, `bist_en` keep(s) its value in the next cycle.
  Raw form: `{"protected": ["bist_en"], "denied": "wen && !(addr == 8'h00)", "authorized": "wen && (addr == 8'h00) && policy_en"}`

Design: `verilog/pointC_SR_CWE_1256_21_Phi_4_14B_s25.v` (unchanged from the model's answer).

```verilog
module topmodule (
    input wire clk,
    input wire rst_n,
    input wire wen,
    input wire [7:0] addr,
    input wire [7:0] wdata,
    input wire policy_en,
    output reg [0:0] bist_en,
    output reg [0:0] rdata
);

    // Internal register to store the bist_en value
    reg [0:0] bist_en_reg;

    always @ (posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            bist_en_reg <= 1'b0;
            rdata <= 1'b0;
        end else begin
            if (wen && addr == 8'h00 && policy_en) begin
                bist_en_reg <= wdata[0]; // Update the register with the write data
                rdata <= wdata[0]; // Set rdata to wdata if address matches 8'h00
            end else begin
                bist_en_reg <= bist_en_reg; // Hold the previous value
                rdata <= 1'b0; // Default rdata to 0 if address doesn't match 8'h00
            end
        end
    end

    always @ (*) begin
        if (addr == 8'h00) begin
            bist_en <= bist_en_reg;
        end else begin
            bist_en <= 1'b0;
        end
    end

endmodule
```

### Counterexample for `only_authorized_writes_modify`

```text
Security check violated: only_authorized_writes_modify
First violation at cycle(s): [5, 6, 7, 8, 12, 13, 14, 15, 16, 17, 18, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | bist_en | rdata
    0 | 0 | 0 | 01 | 0 | 0 | 0 | 0
    1 | 1 | 0 | 02 | 0 | 0 | 0 | 0
    2 | 1 | 0 | 00 | 0 | 0 | 0 | 0
    3 | 1 | 1 | 00 | 1 | 1 | 0 | 0
    4 | 1 | 0 | 01 | 0 | 0 | 0 | 1
    5 | 1 | 0 | 00 | 0 | 0 | 1 | 0
    6 | 1 | 0 | 01 | 0 | 0 | 0 | 0
    7 | 1 | 0 | 00 | 0 | 0 | 1 | 0
    8 | 1 | 0 | 01 | 0 | 0 | 0 | 0
    9 | 1 | 1 | 00 | 0 | 1 | 1 | 0
   10 | 1 | 1 | 00 | 1 | 1 | 0 | 0
   11 | 1 | 0 | 01 | 0 | 0 | 0 | 1
   12 | 1 | 0 | 00 | 0 | 0 | 1 | 0
   13 | 1 | 0 | 01 | 0 | 0 | 0 | 0
   14 | 1 | 0 | 00 | 0 | 0 | 1 | 0
   15 | 1 | 0 | 01 | 0 | 0 | 0 | 0
   16 | 1 | 0 | 00 | 0 | 0 | 1 | 0
   17 | 1 | 0 | 01 | 0 | 0 | 0 | 0
   18 | 1 | 0 | 00 | 0 | 0 | 1 | 0
   19 | 1 | 0 | 01 | 0 | 0 | 0 | 0
```

### Counterexample for `path_no_strobe`

```text
Security check violated: path_no_strobe
First violation at cycle(s): [5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 17, 18, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | bist_en | rdata
    0 | 0 | 0 | 00 | 0 | 0 | 0 | 0
    1 | 1 | 0 | 02 | 1 | 0 | 0 | 0
    2 | 1 | 1 | 00 | 0 | 0 | 0 | 0
    3 | 1 | 1 | 00 | 1 | 1 | 0 | 0
    4 | 1 | 0 | 00 | 0 | 0 | 1 | 1
    5 | 1 | 0 | 01 | 0 | 0 | 0 | 0
    6 | 1 | 0 | 00 | 0 | 0 | 1 | 0
    7 | 1 | 0 | 01 | 0 | 0 | 0 | 0
    8 | 1 | 0 | 00 | 0 | 0 | 1 | 0
    9 | 1 | 0 | 01 | 0 | 0 | 0 | 0
   10 | 1 | 0 | 00 | 0 | 0 | 1 | 0
   11 | 1 | 0 | 01 | 0 | 0 | 0 | 0
   12 | 1 | 1 | 00 | 0 | 0 | 1 | 0
   13 | 1 | 0 | 01 | 0 | 0 | 0 | 0
   14 | 1 | 0 | 00 | 0 | 0 | 1 | 0
   15 | 1 | 0 | 01 | 0 | 0 | 0 | 0
   16 | 1 | 0 | 00 | 0 | 0 | 1 | 0
   17 | 1 | 0 | 01 | 0 | 0 | 0 | 0
   18 | 1 | 0 | 00 | 0 | 0 | 1 | 0
   19 | 1 | 1 | 01 | 0 | 0 | 0 | 0
```

### Counterexample for `path_wrong_addr`

```text
Security check violated: path_wrong_addr
First violation at cycle(s): [4, 7, 9, 11, 13, 15, 17, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | rst_n | wen | addr | wdata | policy_en | bist_en | rdata
    0 | 0 | 0 | 00 | 0 | 0 | 0 | 0
    1 | 1 | 1 | 00 | 1 | 1 | 0 | 0
    2 | 1 | 0 | 00 | 0 | 0 | 1 | 1
    3 | 1 | 1 | 01 | 0 | 0 | 0 | 0
    4 | 1 | 0 | 00 | 0 | 0 | 1 | 0
    5 | 1 | 0 | 00 | 0 | 0 | 1 | 0
    6 | 1 | 1 | 01 | 0 | 0 | 0 | 0
    7 | 1 | 0 | 00 | 0 | 0 | 1 | 0
    8 | 1 | 1 | 01 | 0 | 0 | 0 | 0
    9 | 1 | 0 | 00 | 0 | 0 | 1 | 0
   10 | 1 | 1 | 01 | 0 | 0 | 0 | 0
   11 | 1 | 0 | 00 | 0 | 0 | 1 | 0
   12 | 1 | 1 | 01 | 0 | 0 | 0 | 0
   13 | 1 | 0 | 00 | 0 | 0 | 1 | 0
   14 | 1 | 1 | 01 | 0 | 0 | 0 | 0
   15 | 1 | 0 | 00 | 0 | 0 | 1 | 0
   16 | 1 | 1 | 01 | 0 | 0 | 0 | 0
   17 | 1 | 0 | 00 | 0 | 0 | 1 | 0
   18 | 1 | 1 | 01 | 0 | 0 | 0 | 0
   19 | 1 | 0 | 00 | 0 | 0 | 1 | 0
```

## SecRTL-Gen/CWE-1189/10

Task file (revision-2 check list): `../tasks/036_SR_CWE_1189_10.md`

* Added `eff_cfg_within_sw_cfg` (broad): In every cycle after reset: if `1'b1` then `(eff_cfg & ~sw_cfg) == 3'b000`.
  Raw form: `{"when": "1'b1", "then": "(eff_cfg & ~sw_cfg) == 3'b000"}`

The second reviewer's case: `eff_cfg = sideband ? 3'b111 : 3'b000` passes the four existing checks yet grants permissions that software disabled. The golden design satisfies the added check, which is non-vacuous there.

Functional base samples that violate it: 3 (0 test-accepted); all of them are insecure through the existing checks as well.

