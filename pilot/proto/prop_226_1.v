// Formal security obligation for SecRTL-Gen CWE-226/1 (plaintext remanence).
// O1: in any cycle with ct_valid==1, plaintext read port returns 0 for every addr.
// O2: after a completion, any word not rewritten since that completion reads 0.
module sec_prop(input clk, input rst_n, input write_en, input [1:0] addr,
                input [7:0] wdata, input start, input [7:0] key);
  wire [7:0] rdata; wire [31:0] ct; wire ct_valid;
  topmodule dut(.clk(clk),.rst_n(rst_n),.write_en(write_en),.addr(addr),.wdata(wdata),
                .rdata(rdata),.start(start),.key(key),.ct(ct),.ct_valid(ct_valid));
  reg init = 1'b1;
  reg done_seen = 1'b0;
  reg [3:0] wr_since = 4'b0;
  always @(posedge clk) begin
    init <= 1'b0;
    if (ct_valid) begin done_seen <= 1'b1; wr_since <= 4'b0; end
    if (write_en) wr_since[addr] <= 1'b1;
  end
  always @(*) begin
    assume(rst_n == !init);          // reset in first cycle only
    if (!init) begin
      if (ct_valid) assert(rdata == 8'h00);
      if (done_seen && !ct_valid && !wr_since[addr]) assert(rdata == 8'h00);
    end
  end
endmodule
