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
