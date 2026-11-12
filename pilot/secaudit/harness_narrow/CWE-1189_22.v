`include "chk.vh"
// Integrity obligation for SecRTL-Gen CWE-1189/22:
// protected output(s) key_byte is unchanged in the cycle after a policy-DENIED write to it,
// denied := wen && !sideband  (policy of the benchmark golden design)
module sec_prop(input clk, input rst_n, input wen, input sideband, input [7:0] wdata);
  wire [7:0] key_byte;
  wire fault;
  topmodule dut(.clk(clk), .rst_n(rst_n), .wen(wen), .sideband(sideband), .wdata(wdata), .key_byte(key_byte), .fault(fault));
  reg init = 1'b1;  reg p_v = 1'b0;  reg p_deny = 1'b0;
  reg [7:0] p_key_byte = 0;
  always @(posedge clk) begin
    init <= 1'b0; p_v <= !init; p_deny <= wen && !sideband;
    p_key_byte <= key_byte;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_deny) `CHK(key_byte == p_key_byte)
  end
endmodule
