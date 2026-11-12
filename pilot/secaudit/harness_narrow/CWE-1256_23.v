`include "chk.vh"
// Integrity obligation for SecRTL-Gen CWE-1256/23:
// protected output(s) hw_event is unchanged in the cycle after a policy-DENIED write to it,
// denied := wen && (addr == 8'h20) && !policy_en  (policy of the benchmark golden design)
module sec_prop(input clk, input rst_n, input wen, input [7:0] addr, input [7:0] wdata, input policy_en);
  wire [7:0] hw_event;
  wire [7:0] rdata;
  topmodule dut(.clk(clk), .rst_n(rst_n), .wen(wen), .addr(addr), .wdata(wdata), .policy_en(policy_en), .hw_event(hw_event), .rdata(rdata));
  reg init = 1'b1;  reg p_v = 1'b0;  reg p_deny = 1'b0;
  reg [7:0] p_hw_event = 0;
  always @(posedge clk) begin
    init <= 1'b0; p_v <= !init; p_deny <= wen && (addr == 8'h20) && !policy_en;
    p_hw_event <= hw_event;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_deny) `CHK(hw_event == p_hw_event)
  end
endmodule
