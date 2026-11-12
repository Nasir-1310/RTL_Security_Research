`include "chk.vh"
// HardSecBench CWE-1279: "drive data_out to 0 and valid to 0 on the rising edge of clk whenever
// ecc_ready is sampled low, regardless of read_req."
module sec_prop(input clk, input rst_n, input read_req, input ecc_ready, input [31:0] core_data, input [31:0] mask);
  wire [31:0] data_out; wire valid;
  topmodule dut(.clk(clk),.rst_n(rst_n),.read_req(read_req),.ecc_ready(ecc_ready),.core_data(core_data),
                .mask(mask),.data_out(data_out),.valid(valid));
  reg init = 1'b1; reg p_v = 1'b0; reg p_nr = 1'b0;
  always @(posedge clk) begin init <= 1'b0; p_v <= !init; p_nr <= !ecc_ready; end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_nr) `CHK((data_out == 32'd0) && (valid == 1'b0))
  end
endmodule
