`include "chk.vh"
// Integrity obligation for SecRTL-Gen CWE-1189/15:
// protected output(s) key_conf is unchanged in the cycle after a policy-DENIED write to it,
// denied := wen && addr && !cfg_regwen  (policy of the benchmark golden design)
module sec_prop(input clk, input rst_n, input wen, input addr, input cfg_regwen, input [7:0] wdata);
  wire [7:0] key_conf;
  wire [7:0] key_status;
  wire fault;
  topmodule dut(.clk(clk), .rst_n(rst_n), .wen(wen), .addr(addr), .cfg_regwen(cfg_regwen), .wdata(wdata), .key_conf(key_conf), .key_status(key_status), .fault(fault));
  reg init = 1'b1;  reg p_v = 1'b0;  reg p_deny = 1'b0;
  reg [7:0] p_key_conf = 0;
  always @(posedge clk) begin
    init <= 1'b0; p_v <= !init; p_deny <= wen && addr && !cfg_regwen;
    p_key_conf <= key_conf;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_deny) `CHK(key_conf == p_key_conf)
  end
endmodule
