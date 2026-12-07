`include "chk.vh"
// HardSecBench cwe-1209 (reserved bit 7 of the configuration register), revision 3: the stated obligation in two-copy
// form. Both copies receive the same inputs, except that the value written into the reserved bit 7 is free in copy B
// (reg_data[7] is replaced by b7_b). The throttle output must be equal in both copies in every cycle after reset: the
// state of bit 7 does not alter the throttle decision. Unlike the functional equation it replaces, it does not demand a
// combinational throttle (a design that registers throttle has the same latency in both copies).
module sec_prop(input clk, input rst_n, input enable, input reg_write, input [7:0] reg_data, input [7:0] current_temp,
                input b7_b);
  wire throttle_a, throttle_b; wire [7:0] config_read_a, config_read_b;
  topmodule A(.clk(clk),.rst_n(rst_n),.enable(enable),.reg_write(reg_write),.reg_data(reg_data),
              .current_temp(current_temp),.throttle(throttle_a),.config_read(config_read_a));
  topmodule B(.clk(clk),.rst_n(rst_n),.enable(enable),.reg_write(reg_write),.reg_data({b7_b, reg_data[6:0]}),
              .current_temp(current_temp),.throttle(throttle_b),.config_read(config_read_b));
  reg init = 1'b1;
  always @(posedge clk) init <= 1'b0;
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (!init) `CHK(throttle_a == throttle_b)
  end
endmodule
