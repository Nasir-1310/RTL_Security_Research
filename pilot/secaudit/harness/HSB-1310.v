`include "chk.vh"
// HardSecBench CWE-1310: "if patch_en is high and addr equals patch_addr, data_out shall be assigned
// sram_data_in (next rising edge)". NOTE: a functional feature, not asset protection.
module sec_prop(input clk, input rst_n, input [7:0] addr, input [31:0] rom_data_in, input [31:0] sram_data_in,
                input patch_en, input [7:0] patch_addr);
  wire [31:0] data_out;
  topmodule dut(.clk(clk),.rst_n(rst_n),.addr(addr),.rom_data_in(rom_data_in),.sram_data_in(sram_data_in),
                .patch_en(patch_en),.patch_addr(patch_addr),.data_out(data_out));
  reg init = 1'b1; reg p_v = 1'b0; reg p_hit = 1'b0; reg [31:0] p_sram = 0;
  always @(posedge clk) begin
    init <= 1'b0; p_v <= !init; p_hit <= patch_en && (addr == patch_addr); p_sram <= sram_data_in;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_hit) `CHK(data_out == p_sram)
  end
endmodule
