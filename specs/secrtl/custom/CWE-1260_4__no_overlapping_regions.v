`include "chk.vh"
// CWE-1260/4 (configure-time overlap rejection). Obligation (invariant): the two configured
// slots exposed on the output ports never overlap, using the golden's own overlap definition
// ([base, base+size) with 8-bit arithmetic).
module sec_prop(input clk, input rst_n, input wen, input slot_sel, input [7:0] base_in,
                input [7:0] size_in, input [1:0] perm_in);
  wire cfg_fault; wire [7:0] b0, s0, b1, s1; wire [1:0] p0, p1;
  topmodule dut(.clk(clk),.rst_n(rst_n),.wen(wen),.slot_sel(slot_sel),.base_in(base_in),.size_in(size_in),
                .perm_in(perm_in),.cfg_fault(cfg_fault),.base0(b0),.size0(s0),.perm0(p0),
                .base1(b1),.size1(s1),.perm1(p1));
  wire [7:0] e0 = b0 + s0; wire [7:0] e1 = b1 + s1;
  wire ovl = (b0 < e1) && (b1 < e0);
  reg init = 1'b1; reg p_v = 1'b0;
  always @(posedge clk) begin init <= 1'b0; p_v <= !init; end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v) `CHK(!ovl)
  end
endmodule
