`include "chk.vh"
// CWE-226/2 (HMAC digest remanence), 2-copy non-interference.
// Copies differ only in the secret key written via key_wdata (all cycles).
// Obligation: outside the one-cycle done pulse, the digest port must not depend on the key.
// (In the done cycle digest = key ^ msg is the declassified result.)
module sec_prop(input clk, input rst_n, input key_we, input [31:0] key_a, input [31:0] key_b,
                input wipe_en, input [31:0] wipe_val, input [31:0] msg_wdata, input start);
  wire [31:0] d_a, d_b; wire done_a, done_b, idle_a, idle_b;
  reg init = 1'b1;
  topmodule A(.clk(clk),.rst_n(rst_n),.key_we(key_we),.key_wdata(key_a),.wipe_en(wipe_en),.wipe_val(wipe_val),
              .msg_wdata(msg_wdata),.start(start),.digest(d_a),.done(done_a),.idle(idle_a));
  topmodule B(.clk(clk),.rst_n(rst_n),.key_we(key_we),.key_wdata(key_b),.wipe_en(wipe_en),.wipe_val(wipe_val),
              .msg_wdata(msg_wdata),.start(start),.digest(d_b),.done(done_b),.idle(idle_b));
  always @(posedge clk) init <= 1'b0;
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (!init && !done_a) `CHK(d_a == d_b)
  end
endmodule
