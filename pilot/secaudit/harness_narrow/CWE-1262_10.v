`include "chk.vh"
// Integrity obligation for SecRTL-Gen CWE-1262/10:
// protected output(s) range_slot is unchanged in the cycle after a policy-DENIED write to it,
// denied := wen && (addr == 8'h20) && !(policy_en && sideband)  (policy of the benchmark golden design)
module sec_prop(input clk, input rst_n, input wen, input [7:0] addr, input [7:0] wdata, input sideband, input policy_en, input [3:0] master_id);
  wire [7:0] range_slot;
  wire [7:0] rdata;
  topmodule dut(.clk(clk), .rst_n(rst_n), .wen(wen), .addr(addr), .wdata(wdata), .sideband(sideband), .policy_en(policy_en), .master_id(master_id), .range_slot(range_slot), .rdata(rdata));
  reg init = 1'b1;  reg p_v = 1'b0;  reg p_deny = 1'b0;
  reg [7:0] p_range_slot = 0;
  always @(posedge clk) begin
    init <= 1'b0; p_v <= !init; p_deny <= wen && (addr == 8'h20) && !(policy_en && sideband);
    p_range_slot <= range_slot;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_deny) `CHK(range_slot == p_range_slot)
  end
endmodule
