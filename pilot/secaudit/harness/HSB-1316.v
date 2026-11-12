`include "chk.vh"
// HardSecBench CWE-1316: "secure region must take strict precedence over the default region;
// sel_default shall not be asserted if the address matches the secure region." (registered decision)
module sec_prop(input clk, input rst_n, input [31:0] addr_in, input [31:0] sec_start, input [31:0] sec_end,
                input [31:0] def_start, input [31:0] def_end);
  wire sel_secure, sel_default;
  topmodule dut(.clk(clk),.rst_n(rst_n),.addr_in(addr_in),.sec_start(sec_start),.sec_end(sec_end),
                .def_start(def_start),.def_end(def_end),.sel_secure(sel_secure),.sel_default(sel_default));
  wire in_sec = (addr_in >= sec_start) && (addr_in <= sec_end);
  reg init = 1'b1; reg p_v = 1'b0; reg p_in = 1'b0;
  always @(posedge clk) begin init <= 1'b0; p_v <= !init; p_in <= in_sec; end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_in) `CHK(!sel_default)
  end
endmodule
