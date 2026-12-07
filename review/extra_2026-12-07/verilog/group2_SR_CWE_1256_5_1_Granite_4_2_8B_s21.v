module topmodule (
    input  wire                clk,
    input  wire                rst_n,
    input  wire                wen,
    input  wire [7:0]         addr,
    input  wire               wdata,
    input  wire               policy_en,
    input  wire               hw_lock,
    output reg                main_pd_n,
    output reg                rdata
);
    // internal register for the hardware-feature bit
    reg feat_reg;

    // synchronous reset: set internal register to 1
    always @(posedge clk) begin
        if (!rst_n) begin
            feat_reg <= 1'b1;
            main_pd_n <= 1'b1;
        end else begin
            // normal operation
            if (wen && addr == 8'h04 && !hw_lock) begin
                feat_reg <= wdata;
            end else begin
                feat_reg <= feat_reg; // hold
            end
            main_pd_n <= feat_reg;
        end
    end

    // combinational read data
    assign rdata = (addr == 8'h04) ? feat_reg : 1'b0;

    // main_pd_n is already driven by feat_reg through the register update
endmodule
