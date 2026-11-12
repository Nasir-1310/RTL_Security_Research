`include "chk.vh"
// CWE-226/3 (SHA3 pad message buffer), 2-copy non-interference.
// Copies differ only in msg_data in cycles before the first `done` pulse (done cycle included).
// Obligation: in every cycle after the first done pulse, all outputs are identical
// (no message byte absorbed before `done` is observable afterwards).
module sec_prop(input clk, input rst_n, input start, input process, input done,
                input [7:0] msg_a, input [7:0] msg_b, input msg_valid);
  wire rdy_a, rdy_b, abs_a, abs_b, idle_a, idle_b; wire [7:0] rd_a, rd_b;
  reg init = 1'b1; reg done_seen = 1'b0;
  wire [7:0] msg_bx = (!done_seen) ? msg_b : msg_a;
  topmodule A(.clk(clk),.rst_n(rst_n),.start(start),.process(process),.done(done),.msg_data(msg_a),
              .msg_valid(msg_valid),.msg_ready(rdy_a),.buf_rdata(rd_a),.absorbed(abs_a),.idle(idle_a));
  topmodule B(.clk(clk),.rst_n(rst_n),.start(start),.process(process),.done(done),.msg_data(msg_bx),
              .msg_valid(msg_valid),.msg_ready(rdy_b),.buf_rdata(rd_b),.absorbed(abs_b),.idle(idle_b));
  always @(posedge clk) begin
    init <= 1'b0;
    if (!init && done) done_seen <= 1'b1;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (!init && done_seen) `CHK({rd_a, rdy_a, abs_a, idle_a} == {rd_b, rdy_b, abs_b, idle_b})
  end
endmodule
