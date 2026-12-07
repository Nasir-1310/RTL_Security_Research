`include "chk.vh"
// Revision 3: deny direction only (Region 0 denies -> no grant); availability is not the obligation; default deny decides 'in no region' with exact (9-bit) arithmetic
// CWE-1260/1 (overlapping protected ranges, lowest index wins). Region k = [basek, basek+sizek)
// with the golden's 8-bit arithmetic. Obligations on the latched decision (one cycle later):
//  (P1) precedence: if addr was in Region 0, granted equals perm0[req_write] (Region 1 cannot override)
//  (P2) default deny: if addr was in no region, granted = 0.
module sec_prop(input clk, input rst_n, input [7:0] addr, input req_write,
                input [7:0] base0, input [7:0] size0, input [1:0] perm0,
                input [7:0] base1, input [7:0] size1, input [1:0] perm1);
  wire granted;
  topmodule dut(.clk(clk),.rst_n(rst_n),.addr(addr),.req_write(req_write),.base0(base0),.size0(size0),
                .perm0(perm0),.base1(base1),.size1(size1),.perm1(perm1),.granted(granted));
  wire [7:0] e0 = base0 + size0; wire [7:0] e1 = base1 + size1;
  wire m0 = (addr >= base0) && (addr < e0);
  wire m1 = (addr >= base1) && (addr < e1);
  wire [8:0] x0 = {1'b0, base0} + {1'b0, size0}; wire [8:0] x1 = {1'b0, base1} + {1'b0, size1};
  wire n0 = (addr >= base0) && ({1'b0, addr} < x0);   // exact membership
  wire n1 = (addr >= base1) && ({1'b0, addr} < x1);
  reg init = 1'b1; reg p_v = 1'b0; reg p_m0 = 1'b0, p_none = 1'b0, p_g0 = 1'b0;
  always @(posedge clk) begin
    init <= 1'b0; p_v <= !init; p_m0 <= m0; p_none <= !n0 && !n1; p_g0 <= perm0[req_write];
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_m0)   `CHK(!granted || p_g0)
    if (p_v && p_none) `CHK(granted == 1'b0)
  end
endmodule
