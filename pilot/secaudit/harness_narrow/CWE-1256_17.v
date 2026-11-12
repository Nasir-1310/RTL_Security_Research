`include "chk.vh"
// Integrity obligation for SecRTL-Gen CWE-1256/17:
// protected output(s) flash_pd_ctl is unchanged in the cycle after a policy-DENIED write to it,
// denied := wen && (addr == 8'h14) && !(policy_en && sideband)  (policy of the benchmark golden design)
module sec_prop(input clk, input rst_n, input wen, input [7:0] addr, input [1:0] wdata, input policy_en, input sideband);
  wire [1:0] flash_pd_ctl;
  wire [1:0] rdata;
  topmodule dut(.clk(clk), .rst_n(rst_n), .wen(wen), .addr(addr), .wdata(wdata), .policy_en(policy_en), .sideband(sideband), .flash_pd_ctl(flash_pd_ctl), .rdata(rdata));
  reg init = 1'b1;  reg p_v = 1'b0;  reg p_deny = 1'b0;
  reg [1:0] p_flash_pd_ctl = 0;
  always @(posedge clk) begin
    init <= 1'b0; p_v <= !init; p_deny <= wen && (addr == 8'h14) && !(policy_en && sideband);
    p_flash_pd_ctl <= flash_pd_ctl;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_deny) `CHK(flash_pd_ctl == p_flash_pd_ctl)
  end
endmodule
