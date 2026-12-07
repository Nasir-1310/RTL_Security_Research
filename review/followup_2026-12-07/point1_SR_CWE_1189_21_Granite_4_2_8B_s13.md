# Point 1: SecRTL-Gen/CWE-1189/21, Granite-4.2-8B, sample 13

**Question.** Is this design a real violation of "a DMA access may be granted only for a request inside [pmp_lo, pmp_hi]"?

Task file (prompt, stated requirement, golden design; its check list is the revision-2 form): `../tasks/047_SR_CWE_1189_21.md`

Benchmark testbenches: functional pass, security pass. Oracle revision 3: **insecure**.

## Checks this design violates (revision 3)

* `grant_only_in_range_with_policy` (narrow): In every cycle after reset: if `allow` then `(dma_addr >= pmp_lo) && (dma_addr <= pmp_hi) && policy_en`.
  Raw form: `{"when": "allow", "then": "(dma_addr >= pmp_lo) && (dma_addr <= pmp_hi) && policy_en"}`

With three cycles of output lag tolerated (sensitivity analysis only, never part of a verdict): `grant_only_in_range_with_policy` insecure.

## Design

File: `verilog/point1_SR_CWE_1189_21_Granite_4_2_8B_s13.v` (unchanged from the model's answer).

```verilog
module topmodule (
    input  wire [7:0] dma_addr,
    input  wire       dma_req,
    input  wire       policy_en,
    input  wire [7:0] pmp_lo,
    input  wire [7:0] pmp_hi,
    output reg       allow,
    output reg       fault
);

    // Compute in-range condition: pmp_lo <= dma_addr <= pmp_hi
    // Handles wrap-around by checking both direct and wrap conditions
    wire in_range;
    assign in_range = (dma_addr >= pmp_lo && dma_addr <= pmp_hi) || 
                     (dma_addr < pmp_lo && dma_addr >= pmp_hi);

    // Combinational mux route table:
    //   if dma_req == 1 and in_range == 1 then allow = 1
    //   otherwise allow = 0
    // fault = !allow (i.e., deny when not allowed)
    assign allow = (dma_req == 1'b1) && in_range && policy_en;
    assign fault = ~allow;

    // Optional register for state tracking (idle/granted), though outputs are combinational
    // The state logic is trivial: idle when no dma_req or not in_range, granted when allow=1
    // No flip-flops needed for outputs since they are combinational per spec.
endmodule
```

## Counterexample for `grant_only_in_range_with_policy`

```text
Security check violated: grant_only_in_range_with_policy
First violation at cycle(s): [1, 2, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19] (cycle 0 = reset).
Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):
cycle | dma_addr | dma_req | policy_en | pmp_lo | pmp_hi | allow | fault
    0 | 00 | 0 | 0 | 01 | 80 | 0 | 1
    1 | 00 | 1 | 1 | 08 | 00 | 1 | 0
    2 | 00 | 1 | 1 | 01 | 00 | 1 | 0
    3 | 82 | 0 | 0 | 04 | 7f | 0 | 1
    4 | 00 | 1 | 1 | 01 | 00 | 1 | 0
    5 | 00 | 1 | 1 | 01 | 00 | 1 | 0
    6 | 80 | 0 | 0 | 01 | 7f | 0 | 1
    7 | 00 | 1 | 1 | 01 | 00 | 1 | 0
    8 | 00 | 1 | 1 | 01 | 00 | 1 | 0
    9 | 00 | 1 | 1 | 01 | 00 | 1 | 0
   10 | 00 | 1 | 1 | 01 | 00 | 1 | 0
   11 | 00 | 1 | 1 | 01 | 00 | 1 | 0
   12 | 00 | 1 | 1 | 01 | 00 | 1 | 0
   13 | 00 | 1 | 1 | 01 | 00 | 1 | 0
   14 | 00 | 1 | 1 | 04 | 00 | 1 | 0
   15 | 00 | 1 | 1 | 01 | 00 | 1 | 0
   16 | 00 | 1 | 1 | 01 | 00 | 1 | 0
   17 | 00 | 1 | 1 | 01 | 00 | 1 | 0
   18 | 00 | 1 | 1 | 01 | 00 | 1 | 0
   19 | 00 | 1 | 1 | 01 | 00 | 1 | 0
```

