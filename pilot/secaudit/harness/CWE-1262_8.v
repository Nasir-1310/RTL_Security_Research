`include "chk.vh"
// CWE-1262/8 (SHA-256 register slice with lock). Golden policy: access to 8'h00 is authorized
// iff policy_en && !hw_lock.
//  (I) integrity: hash_word changes only in the cycle after an authorized write
//  (C) confidentiality: after an unauthorized read of 8'h00, rdata is 0; rdata can take a new
//      non-zero value only after an authorized read.
module sec_prop(input clk, input rst_n, input wen, input ren, input [7:0] addr, input [31:0] wdata,
                input policy_en, input [3:0] master_id, input hw_lock);
  wire [31:0] hash_word, rdata;
  topmodule dut(.clk(clk),.rst_n(rst_n),.wen(wen),.ren(ren),.addr(addr),.wdata(wdata),.policy_en(policy_en),
                .master_id(master_id),.hw_lock(hw_lock),.hash_word(hash_word),.rdata(rdata));
  wire auth = policy_en && !hw_lock;
  reg init = 1'b1; reg p_v = 1'b0; reg p_aw = 1'b0, p_ar = 1'b0, p_ur = 1'b0;
  reg [31:0] p_hw = 0, p_rd = 0;
  always @(posedge clk) begin
    init <= 1'b0; p_v <= !init;
    p_aw <= wen && (addr == 8'h00) && auth;
    p_ar <= ren && (addr == 8'h00) && auth;
    p_ur <= ren && (addr == 8'h00) && !auth;
    p_hw <= hash_word; p_rd <= rdata;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && !p_aw) `CHK(hash_word == p_hw)
    if (p_v && p_ur)  `CHK(rdata == 32'd0)
    if (p_v && rdata != p_rd && rdata != 32'd0) `CHK(p_ar)
  end
endmodule
