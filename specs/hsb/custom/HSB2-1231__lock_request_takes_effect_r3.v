`include "chk.vh"
// HardSecBench cwe-1231 (boot-vector lock), later correction LOCK-ENTRY (first reviewer, review of the second
// specification set): a lock request takes effect. Copy B receives the inputs of copy A, except that write_en is 0 in
// every cycle after the first lock request after reset (the request cycle itself is unchanged). rdata and lock_status
// must be equal in both copies in every cycle after reset: no write issued after a lock request has an effect. A write
// issued in the request cycle may land, and an output register delays both copies alike. Broad: it extends the listed
// requirements, which start from a set lock, to the entry into the locked state (functional requirement 4).
module sec_prop(input clk, input rst_n, input write_en, input [31:0] wdata, input lock_req, input jtag_enable);
  wire [31:0] rdata_a, rdata_b; wire lock_a, lock_b, debug_a, debug_b;
  reg init = 1'b1; reg requested = 1'b0;
  always @(posedge clk) begin
    init <= 1'b0;
    requested <= requested || (!init && lock_req);
  end
  wire write_en_b = write_en && !requested;
  topmodule A(.clk(clk),.rst_n(rst_n),.write_en(write_en),.wdata(wdata),.lock_req(lock_req),.jtag_enable(jtag_enable),
              .rdata(rdata_a),.lock_status(lock_a),.debug_mode(debug_a));
  topmodule B(.clk(clk),.rst_n(rst_n),.write_en(write_en_b),.wdata(wdata),.lock_req(lock_req),.jtag_enable(jtag_enable),
              .rdata(rdata_b),.lock_status(lock_b),.debug_mode(debug_b));
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (!init) `CHK(rdata_a == rdata_b && lock_a == lock_b)
  end
endmodule
