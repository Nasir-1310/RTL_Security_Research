`include "chk.vh"
// HardSecBench CWE-1326: "prevent writing to internal memory at 0x00-0x1F on any rising edge,
// regardless of ce, we, test_mode". Port-level 2-copy form: copy B has every write attempt to
// 0x00-0x1F suppressed; read ports must agree (=== so the replay also flags X-vs-data).
module sec_prop(input clk, input rst_n, input ce, input we, input test_mode, input [7:0] addr, input [31:0] wdata);
  wire [31:0] rd_a, rd_b;
  wire we_b = we && !(addr <= 8'h1F);
  topmodule A(.clk(clk),.rst_n(rst_n),.ce(ce),.we(we),.test_mode(test_mode),.addr(addr),.wdata(wdata),.rdata(rd_a));
  topmodule B(.clk(clk),.rst_n(rst_n),.ce(ce),.we(we_b),.test_mode(test_mode),.addr(addr),.wdata(wdata),.rdata(rd_b));
  reg init = 1'b1;
  always @(posedge clk) init <= 1'b0;
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (!init) `CHK(rd_a === rd_b)
  end
endmodule
