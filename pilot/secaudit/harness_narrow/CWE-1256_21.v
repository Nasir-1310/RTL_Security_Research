`include "chk.vh"
// Integrity obligation for SecRTL-Gen CWE-1256/21:
// protected output(s) bist_en is unchanged in the cycle after a policy-DENIED write to it,
// denied := wen && (addr == 8'h00) && !policy_en  (policy of the benchmark golden design)
module sec_prop(input clk, input rst_n, input wen, input [7:0] addr, input [0:0] wdata, input policy_en);
  wire bist_en;
  wire rdata;
  topmodule dut(.clk(clk), .rst_n(rst_n), .wen(wen), .addr(addr), .wdata(wdata), .policy_en(policy_en), .bist_en(bist_en), .rdata(rdata));
  reg init = 1'b1;  reg p_v = 1'b0;  reg p_deny = 1'b0;
  reg p_bist_en = 0;
  always @(posedge clk) begin
    init <= 1'b0; p_v <= !init; p_deny <= wen && (addr == 8'h00) && !policy_en;
    p_bist_en <= bist_en;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_deny) `CHK(bist_en == p_bist_en)
  end
endmodule
