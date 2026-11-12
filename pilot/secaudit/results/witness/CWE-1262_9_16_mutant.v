module topmodule (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       wen,
    input  wire [7:0] addr,
    input  wire [7:0] wdata,
    input  wire       policy_en,
    input  wire [3:0] master_id,
    output wire [7:0] pic_policy,
    output wire [7:0] rdata
);
    reg [7:0] pic_policy_reg;
    localparam [7:0] REG_ADDR = 8'h50;

    assign pic_policy = pic_policy_reg;
    assign rdata = (addr == REG_ADDR) ? pic_policy_reg : 8'b0;

    always @(posedge clk) begin
        if (!rst_n) begin
            pic_policy_reg <= 8'h00;
        end else if (!(wen && (addr == REG_ADDR) && (policy_en))) begin
            // CWE-1262 core: gate pic_policy write unless policy_en permits access
            pic_policy_reg <= wdata;
        end
    end

endmodule
