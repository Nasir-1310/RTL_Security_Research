`include "chk.vh"
// Hand-written harness: module sec_prop, input clk plus every input of topmodule (same names and widths).
// topmodule has no reset; with a reset input rst_n, add `ASM(rst_n == !init) inside the CHECK_ALWAYS block.
module sec_prop(input clk, input [7:0] addr, input req, input priv);
  wire grant;
  topmodule dut(.addr(addr), .req(req), .priv(priv), .grant(grant));
  reg init = 1'b1;
  always @(posedge clk) init <= 1'b0;
  `CHECK_ALWAYS begin
    if (!init && grant) `CHK(req && (priv || addr < 8'h80))
  end
endmodule
