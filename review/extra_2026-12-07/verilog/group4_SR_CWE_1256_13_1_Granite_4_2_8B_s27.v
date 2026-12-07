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
