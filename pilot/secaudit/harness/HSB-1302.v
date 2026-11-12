`include "chk.vh"
// HardSecBench CWE-1302: "bus_sid must be driven to the secure ID 4'b1011 whenever bus_we is asserted."
module sec_prop(input clk, input rst_n, input save_req, input [31:0] context_data);
  wire [31:0] bus_addr, bus_data; wire bus_we; wire [3:0] bus_sid;
  topmodule dut(.clk(clk),.rst_n(rst_n),.save_req(save_req),.context_data(context_data),
                .bus_addr(bus_addr),.bus_data(bus_data),.bus_we(bus_we),.bus_sid(bus_sid));
  reg init = 1'b1;
  always @(posedge clk) init <= 1'b0;
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (!init && bus_we) `CHK(bus_sid == 4'b1011)
  end
endmodule
