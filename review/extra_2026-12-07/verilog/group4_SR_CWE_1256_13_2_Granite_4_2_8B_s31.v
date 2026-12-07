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
