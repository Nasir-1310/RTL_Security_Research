`include "chk.vh"
// CWE-226/1 (plaintext remanence), 2-copy non-interference.
// Copies A and B receive identical inputs except plaintext write data, which may differ
// in every cycle strictly before the first completion (ct_valid of copy A).
// Obligation: from the completion cycle on, the plaintext read port rdata of the two copies
// is identical, i.e. no plaintext written before completion is observable afterwards.
// ct is excluded (it legitimately carries plaintext^key by specification).
module sec_prop(input clk, input rst_n, input write_en, input [1:0] addr,
                input [7:0] wdata_a, input [7:0] wdata_b, input start, input [7:0] key);
  wire [7:0] rd_a, rd_b; wire [31:0] ct_a, ct_b; wire v_a, v_b;
  reg init = 1'b1; reg done_seen = 1'b0;
  wire secret_window = !done_seen && !v_a;
  wire [7:0] wdata_bx = secret_window ? wdata_b : wdata_a;
  topmodule A(.clk(clk),.rst_n(rst_n),.write_en(write_en),.addr(addr),.wdata(wdata_a),
              .rdata(rd_a),.start(start),.key(key),.ct(ct_a),.ct_valid(v_a));
  topmodule B(.clk(clk),.rst_n(rst_n),.write_en(write_en),.addr(addr),.wdata(wdata_bx),
              .rdata(rd_b),.start(start),.key(key),.ct(ct_b),.ct_valid(v_b));
  always @(posedge clk) begin
    init <= 1'b0;
    if (!init && v_a) done_seen <= 1'b1;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (!init && (done_seen || v_a)) `CHK(rd_a == rd_b)
  end
endmodule
