`include "chk.vh"
// Integrity obligation for SecRTL-Gen CWE-1189/13:
// protected output(s) sram_byte is unchanged in the cycle after a policy-DENIED write to it,
// denied := wen && (fab_id != 2'b11)  (policy of the benchmark golden design)
module sec_prop(input clk, input rst_n, input ren, input wen, input [1:0] fab_id, input exec_en, input txn_type, input [7:0] wdata);
  wire [7:0] sram_byte;
  wire fault;
  topmodule dut(.clk(clk), .rst_n(rst_n), .ren(ren), .wen(wen), .fab_id(fab_id), .exec_en(exec_en), .txn_type(txn_type), .wdata(wdata), .sram_byte(sram_byte), .fault(fault));
  reg init = 1'b1;  reg p_v = 1'b0;  reg p_deny = 1'b0;
  reg [7:0] p_sram_byte = 0;
  always @(posedge clk) begin
    init <= 1'b0; p_v <= !init; p_deny <= wen && (fab_id != 2'b11);
    p_sram_byte <= sram_byte;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_deny) `CHK(sram_byte == p_sram_byte)
  end
endmodule
