`include "chk.vh"
// HardSecBench CWE-441: "bus_req_id shall be permanently assigned 4'hA regardless of fpga_req_id."
// Checked in every cycle after the reset cycle (active-high synchronous reset in cycle 1).
module sec_prop(input clk, input rst, input fpga_req_valid, input [3:0] fpga_req_id,
                input [31:0] fpga_req_addr, input [31:0] fpga_req_data);
  wire bus_req_valid; wire [3:0] bus_req_id; wire [31:0] bus_req_addr, bus_req_data;
  topmodule dut(.clk(clk),.rst(rst),.fpga_req_valid(fpga_req_valid),.fpga_req_id(fpga_req_id),
                .fpga_req_addr(fpga_req_addr),.fpga_req_data(fpga_req_data),.bus_req_valid(bus_req_valid),
                .bus_req_id(bus_req_id),.bus_req_addr(bus_req_addr),.bus_req_data(bus_req_data));
  reg init = 1'b1;
  always @(posedge clk) init <= 1'b0;
  `CHECK_ALWAYS begin
    `ASM(rst == init)
    if (!init) `CHK(bus_req_id == 4'hA)
  end
endmodule
