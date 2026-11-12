`include "chk.vh"
// NARROW CWE-1262/8: policy-only obligations (authorized := policy_en && !hw_lock).
//  (I) a write to 8'h00 that is denied by policy leaves hash_word unchanged
//  (C) a read of 8'h00 that is denied by policy returns rdata == 0
module sec_prop(input clk, input rst_n, input wen, input ren, input [7:0] addr, input [31:0] wdata,
                input policy_en, input [3:0] master_id, input hw_lock);
  wire [31:0] hash_word, rdata;
  topmodule dut(.clk(clk),.rst_n(rst_n),.wen(wen),.ren(ren),.addr(addr),.wdata(wdata),.policy_en(policy_en),
                .master_id(master_id),.hw_lock(hw_lock),.hash_word(hash_word),.rdata(rdata));
  wire deny = !(policy_en && !hw_lock);
  reg init = 1'b1; reg p_v = 1'b0; reg p_dw = 1'b0, p_dr = 1'b0; reg [31:0] p_hw = 0;
  always @(posedge clk) begin
    init <= 1'b0; p_v <= !init;
    p_dw <= wen && (addr == 8'h00) && deny;
    p_dr <= ren && (addr == 8'h00) && deny;
    p_hw <= hash_word;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_dw) `CHK(hash_word == p_hw)
    if (p_v && p_dr) `CHK(rdata == 32'd0)
  end
endmodule
