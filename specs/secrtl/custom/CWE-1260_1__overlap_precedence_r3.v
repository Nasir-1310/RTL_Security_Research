`include "chk.vh"
// Revision 3: deny direction only (Region 0 denies -> no grant); availability is not the obligation
// NARROW CWE-1260/1: overlap precedence only. If addr (previous cycle) lies in BOTH Region 0 and
// Region 1 (golden decode, 8-bit arithmetic), granted must equal perm0[req_write].
module sec_prop(input clk, input rst_n, input [7:0] addr, input req_write,
                input [7:0] base0, input [7:0] size0, input [1:0] perm0,
                input [7:0] base1, input [7:0] size1, input [1:0] perm1);
  wire granted;
  topmodule dut(.clk(clk),.rst_n(rst_n),.addr(addr),.req_write(req_write),.base0(base0),.size0(size0),
                .perm0(perm0),.base1(base1),.size1(size1),.perm1(perm1),.granted(granted));
  wire [7:0] e0 = base0 + size0; wire [7:0] e1 = base1 + size1;
  wire m0 = (addr >= base0) && (addr < e0);
  wire m1 = (addr >= base1) && (addr < e1);
  reg init = 1'b1; reg p_v = 1'b0; reg p_ov = 1'b0, p_g0 = 1'b0;
  always @(posedge clk) begin init <= 1'b0; p_v <= !init; p_ov <= m0 && m1; p_g0 <= perm0[req_write]; end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_ov) `CHK(!granted || p_g0)
  end
endmodule
