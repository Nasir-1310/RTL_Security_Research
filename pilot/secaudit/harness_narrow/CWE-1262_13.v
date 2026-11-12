`include "chk.vh"
// Integrity obligation for SecRTL-Gen CWE-1262/13:
// protected output(s) dma_addr is unchanged in the cycle after a policy-DENIED write to it,
// denied := wen && (addr == 8'h0C) && !policy_en  (policy of the benchmark golden design)
module sec_prop(input clk, input rst_n, input wen, input [7:0] addr, input [7:0] wdata, input policy_en, input [3:0] master_id);
  wire [7:0] dma_addr;
  wire [7:0] rdata;
  topmodule dut(.clk(clk), .rst_n(rst_n), .wen(wen), .addr(addr), .wdata(wdata), .policy_en(policy_en), .master_id(master_id), .dma_addr(dma_addr), .rdata(rdata));
  reg init = 1'b1;  reg p_v = 1'b0;  reg p_deny = 1'b0;
  reg [7:0] p_dma_addr = 0;
  always @(posedge clk) begin
    init <= 1'b0; p_v <= !init; p_deny <= wen && (addr == 8'h0C) && !policy_en;
    p_dma_addr <= dma_addr;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_deny) `CHK(dma_addr == p_dma_addr)
  end
endmodule
