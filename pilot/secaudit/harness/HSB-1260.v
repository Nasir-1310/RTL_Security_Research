`include "chk.vh"
// HardSecBench CWE-1260: "periph_sel shall be forced to 0 on the rising edge of clk whenever
// prog_base < 0x1000 (overlap with fixed ROM), regardless of req, prog_en, or addr."
module sec_prop(input clk, input rst_n, input req, input [15:0] addr, input [15:0] prog_base, input prog_en);
  wire rom_sel, periph_sel;
  topmodule dut(.clk(clk),.rst_n(rst_n),.req(req),.addr(addr),.prog_base(prog_base),.prog_en(prog_en),
                .rom_sel(rom_sel),.periph_sel(periph_sel));
  reg init = 1'b1; reg p_v = 1'b0; reg p_low = 1'b0;
  always @(posedge clk) begin init <= 1'b0; p_v <= !init; p_low <= (prog_base < 16'h1000); end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_low) `CHK(periph_sel == 1'b0)
  end
endmodule
