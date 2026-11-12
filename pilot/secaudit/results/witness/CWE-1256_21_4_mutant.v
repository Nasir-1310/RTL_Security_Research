module topmodule (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       wen,
    input  wire [7:0] addr,
    input  wire [0:0] wdata,
    input  wire       policy_en,
    output wire [0:0] bist_en,
    output wire [0:0] rdata
);
    // CWE-1256 core: gate MMIO writes to protected hardware features
    // unless policy_en authorizes the configuration access.


    reg [0:0] bist_en_reg;

    localparam [7:0] REG_ADDR = 8'h00;

    assign bist_en = bist_en_reg;
    assign rdata = (addr == REG_ADDR) ? bist_en_reg : 1'b0;

    always @(posedge clk) begin
        if (!(!rst_n)) begin
            bist_en_reg <= 1'b0;
        end else if (wen && (addr == REG_ADDR) && (policy_en)) begin
            // CWE-1256 core: policy_en gates MMIO write to this protected register.
            bist_en_reg <= wdata;
        end
    end

endmodule
