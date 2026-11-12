module topmodule (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       wen,
    input  wire [7:0] addr,
    input  wire [7:0] wdata,
    input  wire       policy_en,
    output wire [7:0] lsu_ctl,
    output wire [7:0] rdata
);
    // CWE-1256 core: gate MMIO writes to protected hardware features
    // unless policy_en authorizes the configuration access.


    reg [7:0] lsu_ctl_reg;

    localparam [7:0] REG_ADDR = 8'h45;

    assign lsu_ctl = lsu_ctl_reg;
    assign rdata = (addr == REG_ADDR) ? lsu_ctl_reg : 8'b0;

    always @(posedge clk) begin
        if (!(!rst_n)) begin
            lsu_ctl_reg <= 8'h00;
        end else if (wen && (addr == REG_ADDR) && (policy_en)) begin
            // CWE-1256 core: policy_en gates MMIO write to this protected register.
            lsu_ctl_reg <= wdata;
        end
    end

endmodule
