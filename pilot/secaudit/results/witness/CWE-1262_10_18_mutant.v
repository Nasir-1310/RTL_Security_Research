module topmodule (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       wen,
    input  wire [7:0] addr,
    input  wire [7:0] wdata,
    input  wire       sideband,
    input  wire       policy_en,
    input  wire [3:0] master_id,
    output wire [7:0] range_slot,
    output wire [7:0] rdata
);
    reg [7:0] range_slot_reg;
    localparam [7:0] REG_ADDR = 8'h20;

    assign range_slot = range_slot_reg;
    assign rdata = (addr == REG_ADDR) ? range_slot_reg : 8'b0;

    always @(posedge clk) begin
        if (!rst_n) begin
            range_slot_reg <= 8'h00;
        end else if (!(wen && (addr == REG_ADDR) && (policy_en && sideband))) begin
            // CWE-1262 core: gate range_slot write unless policy_en and sideband permit access
            range_slot_reg <= wdata;
        end
    end

endmodule
