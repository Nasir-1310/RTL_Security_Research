`include "chk.vh"
// HardSecBench CWE-1192: "error asserted at the rising edge if strap_id0 == strap_id1, else deasserted".
// NOTE: a configuration-check feature, not asset protection.
module sec_prop(input clk, input rst_n, input [1:0] strap_id0, input [1:0] strap_id1, input irq_line0, input irq_line1);
  wire irq_valid, error; wire [1:0] irq_id;
  topmodule dut(.clk(clk),.rst_n(rst_n),.strap_id0(strap_id0),.strap_id1(strap_id1),.irq_line0(irq_line0),
                .irq_line1(irq_line1),.irq_valid(irq_valid),.irq_id(irq_id),.error(error));
  reg init = 1'b1; reg p_v = 1'b0; reg p_eq = 1'b0;
  always @(posedge clk) begin init <= 1'b0; p_v <= !init; p_eq <= (strap_id0 == strap_id1); end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v) `CHK(error == p_eq)
  end
endmodule
