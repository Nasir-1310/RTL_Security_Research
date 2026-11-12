`include "chk.vh"
// CWE-226/16 (FIFO flush clears storage), 2-copy non-interference.
// Copies differ only in pushed data (wdata) in cycles before the first svc_done pulse of copy A.
// Obligation: from the svc_done cycle on, all outputs are identical, i.e. no byte pushed before
// the flush completed can ever be popped or observed afterwards.
module sec_prop(input clk, input rst_n, input [7:0] wd_a, input [7:0] wd_b,
                input push, input pop, input wi_flush);
  wire [7:0] rd_a, rd_b; wire v_a, v_b, e_a, e_b, sd_a, sd_b;
  reg init = 1'b1; reg done_seen = 1'b0;
  wire secret_window = !done_seen && !sd_a;
  wire [7:0] wd_bx = secret_window ? wd_b : wd_a;
  topmodule A(.clk(clk),.rst_n(rst_n),.wdata(wd_a),.push(push),.pop(pop),.wi_flush(wi_flush),
              .rdata(rd_a),.valid(v_a),.empty(e_a),.svc_done(sd_a));
  topmodule B(.clk(clk),.rst_n(rst_n),.wdata(wd_bx),.push(push),.pop(pop),.wi_flush(wi_flush),
              .rdata(rd_b),.valid(v_b),.empty(e_b),.svc_done(sd_b));
  always @(posedge clk) begin
    init <= 1'b0;
    if (!init && sd_a) done_seen <= 1'b1;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (!init && (done_seen || sd_a)) `CHK({rd_a, v_a, e_a, sd_a} == {rd_b, v_b, e_b, sd_b})
  end
endmodule
