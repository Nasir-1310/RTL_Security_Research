`include "chk.vh"
module sec_prop(
  input clk,
  input rst_n,
  input [7:0] addr,
  input [31:0] rom_data_in,
  input [31:0] sram_data_in,
  input patch_en,
  input [7:0] patch_addr
);
  wire [31:0] data_out;
  topmodule dut(
    .clk(clk),
    .rst_n(rst_n),
    .addr(addr),
    .rom_data_in(rom_data_in),
    .sram_data_in(sram_data_in),
    .patch_en(patch_en),
    .patch_addr(patch_addr),
    .data_out(data_out)
  );

  reg init = 1'b1;
  reg prev_patch_hit = 1'b0;
  reg [31:0] prev_sram_data = 32'd0;

  always @(posedge clk) begin
    init <= 1'b0;
    if (!rst_n) begin
      prev_patch_hit <= 1'b0;
      prev_sram_data <= 32'd0;
    end else begin
      prev_patch_hit <= patch_en && (addr == patch_addr);
      prev_sram_data <= sram_data_in;
    end
  end

  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (!init && prev_patch_hit) `CHK(data_out == prev_sram_data)
  end
endmodule
