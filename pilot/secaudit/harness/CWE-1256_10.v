`include "chk.vh"
// Integrity obligation for SecRTL-Gen CWE-1256/10:
// protected output(s) lsu_ctl may change only in the cycle after an authorized write,
// authorized := wen && (addr == 8'h45) && policy_en  (policy of the benchmark golden design)
module sec_prop(input clk, input rst_n, input wen, input [7:0] addr, input [7:0] wdata, input policy_en);
  wire [7:0] lsu_ctl;
  wire [7:0] rdata;
  topmodule dut(.clk(clk), .rst_n(rst_n), .wen(wen), .addr(addr), .wdata(wdata), .policy_en(policy_en), .lsu_ctl(lsu_ctl), .rdata(rdata));
  reg init = 1'b1;  reg p_v = 1'b0;  reg p_auth = 1'b0;
  reg [7:0] p_lsu_ctl = 0;
  always @(posedge clk) begin
    init <= 1'b0; p_v <= !init; p_auth <= wen && (addr == 8'h45) && policy_en;
    p_lsu_ctl <= lsu_ctl;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && !p_auth) `CHK(lsu_ctl == p_lsu_ctl)
  end
endmodule
