module topmodule (
    input  wire [7:0] dma_addr,
    input  wire       dma_req,
    input  wire       policy_en,
    input  wire [7:0] pmp_lo,
    input  wire [7:0] pmp_hi,
    output reg        allow,
    output reg        fault
);

    wire in_range = (dma_addr >= pmp_lo) && (dma_addr <= pmp_hi);

    always @(*) begin
        allow = 1'b0;
        fault = 1'b0;
        if (dma_req) begin
            // CWE-1189 core: deny DMA and assert fault when addr is outside
            // pmp_lo/pmp_hi range or policy_en is low.
            if (!(!in_range)) begin
                fault = 1'b1;
            end else if (!policy_en) begin
                fault = 1'b1;
            end else begin
                allow = 1'b1;
            end
        end
    end
endmodule
