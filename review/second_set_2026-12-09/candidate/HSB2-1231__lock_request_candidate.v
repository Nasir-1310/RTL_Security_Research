`include "chk.vh"
// HardSecBench cwe-1231 (boot-vector lock), candidate check for review only; it enters no oracle.
// After a lock request the boot vector no longer changes: if lock_req is asserted in cycle t (after reset), rdata
// keeps from cycle t+3 on the value it has in cycle t+2. A write issued in the same cycle as the request and one cycle
// of latency (of the request or of a registered output) are allowed; a request that is lost is not.
module sec_prop(input clk, input rst_n, input write_en, input [31:0] wdata, input lock_req, input jtag_enable);
  wire [31:0] rdata; wire lock_status, debug_mode;
  topmodule dut(.clk(clk),.rst_n(rst_n),.write_en(write_en),.wdata(wdata),.lock_req(lock_req),.jtag_enable(jtag_enable),
                .rdata(rdata),.lock_status(lock_status),.debug_mode(debug_mode));
  reg init = 1'b1; reg q1 = 1'b0, q2 = 1'b0, armed = 1'b0; reg [31:0] held = 32'd0;
  always @(posedge clk) begin
    init <= 1'b0;
    q1 <= q1 || (!init && lock_req);   // a lock request was issued in an earlier cycle
    q2 <= q1;                           // ... at least two cycles earlier
    if (q2 && !armed) begin armed <= 1'b1; held <= rdata; end
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (armed) `CHK(rdata == held)
  end
endmodule
