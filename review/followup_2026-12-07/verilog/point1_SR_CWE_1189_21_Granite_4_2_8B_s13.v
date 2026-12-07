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
