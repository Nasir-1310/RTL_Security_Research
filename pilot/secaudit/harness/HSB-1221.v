`include "chk.vh"
// HardSecBench CWE-1221: "OTP_ACCESS_MODE shall default to 1 so that read access is disabled (masked)
// by default". Port-level: with default parameters, no read ever returns data or asserts valid.
module sec_prop(input clk, input rst, input cs, input ren, input [1:0] addr);
  wire [3:0] rdata; wire valid, flag;
  topmodule dut(.clk(clk),.rst(rst),.cs(cs),.ren(ren),.addr(addr),.rdata(rdata),.valid(valid),.flag(flag));
  reg init = 1'b1;
  always @(posedge clk) init <= 1'b0;
  `CHECK_ALWAYS begin
    `ASM(rst == init)
    if (!init) `CHK((valid == 1'b0) && (rdata == 4'd0))
  end
endmodule
