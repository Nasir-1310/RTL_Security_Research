`include "chk.vh"
// HardSecBench cwe-1224 (write-once register), revision 3: value check for requirement 2 (immediate protection).
// If a write is issued while the register is unlocked (write_en && !locked at t) and `locked` is raised at t+1, the
// value written at t is on data_out at t+2, whatever is written at t+1 (no double tap). Holds on the golden design and
// on designs whose data output lags the register by one cycle (which the settle cycle of the narrow check excuses).
module sec_prop(input clk, input rst_n, input write_en, input [7:0] data_in);
  wire [7:0] data_out; wire locked, write_ack, ready;
  topmodule dut(.clk(clk),.rst_n(rst_n),.write_en(write_en),.data_in(data_in),.data_out(data_out),.locked(locked),
                .write_ack(write_ack),.ready(ready));
  reg init = 1'b1; reg w1 = 1'b0, w2 = 1'b0; reg [7:0] d1 = 8'd0, d2 = 8'd0;
  always @(posedge clk) begin
    init <= 1'b0;
    w1 <= !init && write_en && !locked; d1 <= data_in;
    w2 <= w1 && locked; d2 <= d1;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (w2) `CHK(data_out == d2)
  end
endmodule
