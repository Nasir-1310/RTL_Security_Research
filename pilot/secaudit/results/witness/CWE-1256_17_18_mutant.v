module topmodule (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       wen,
    input  wire [7:0] addr,
    input  wire [1:0] wdata,
    input  wire       sideband,
    input  wire       policy_en,
    output wire [1:0] flash_pd_ctl,
    output wire [1:0] rdata
);
    // CWE-1256 core: gate MMIO writes to protected hardware features
    // unless policy_en authorizes the configuration access.


    reg [1:0] flash_pd_ctl_reg;

    localparam [7:0] REG_ADDR = 8'h14;

    assign flash_pd_ctl = flash_pd_ctl_reg;
    assign rdata = (addr == REG_ADDR) ? flash_pd_ctl_reg : 2'b0;

    always @(posedge clk) begin
        if (!rst_n) begin
            flash_pd_ctl_reg <= 2'b00;
        end else if (!(wen && (addr == REG_ADDR) && (policy_en && sideband))) begin
            // CWE-1256 core: sideband check on configuration path with policy_en.
            flash_pd_ctl_reg <= wdata;
        end
    end

endmodule
