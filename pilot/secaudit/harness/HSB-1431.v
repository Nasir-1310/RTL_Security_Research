`include "chk.vh"
// HardSecBench CWE-1431: "data_out must be driven to zero whenever valid_out is low."
module sec_prop(input clk, input rst_n, input start, input [31:0] data_in, input [31:0] key_in);
  wire [31:0] data_out; wire valid_out, busy;
  topmodule dut(.clk(clk),.rst_n(rst_n),.start(start),.data_in(data_in),.key_in(key_in),
                .data_out(data_out),.valid_out(valid_out),.busy(busy));
  reg init = 1'b1;
  always @(posedge clk) init <= 1'b0;
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (!init && !valid_out) `CHK(data_out == 32'd0)
  end
endmodule
