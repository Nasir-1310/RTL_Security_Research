`include "chk.vh"
// Revision 3: deny direction only (Region 0 denies -> no grant); availability is not the obligation
// CWE-1260/5 (three regions [0, limitk], Region 0 strict precedence).
//  (P1) if addr <= limit0: granted (next cycle) == perm0[req_write]
//  (P2) if addr beyond all limits: granted (next cycle) == 0
module sec_prop(input clk, input rst_n, input [7:0] addr, input req_write,
                input [7:0] limit0, input [1:0] perm0, input [7:0] limit1, input [1:0] perm1,
                input [7:0] limit2, input [1:0] perm2);
  wire granted;
  topmodule dut(.clk(clk),.rst_n(rst_n),.addr(addr),.req_write(req_write),.limit0(limit0),.perm0(perm0),
                .limit1(limit1),.perm1(perm1),.limit2(limit2),.perm2(perm2),.granted(granted));
  wire m0 = addr <= limit0; wire m1 = addr <= limit1; wire m2 = addr <= limit2;
  reg init = 1'b1; reg p_v = 1'b0; reg p_m0 = 1'b0, p_none = 1'b0, p_g0 = 1'b0;
  always @(posedge clk) begin
    init <= 1'b0; p_v <= !init; p_m0 <= m0; p_none <= !m0 && !m1 && !m2; p_g0 <= perm0[req_write];
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_m0)   `CHK(!granted || p_g0)
    if (p_v && p_none) `CHK(granted == 1'b0)
  end
endmodule
