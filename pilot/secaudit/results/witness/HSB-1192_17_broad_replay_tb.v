`timescale 1ns/1ps
module replay_tb;
  reg clk;
  reg rst_n;
  reg [1:0] strap_id0;
  reg [1:0] strap_id1;
  reg irq_line0;
  reg irq_line1;
  sec_prop h(.clk(clk), .rst_n(rst_n), .strap_id0(strap_id0), .strap_id1(strap_id1), .irq_line0(irq_line0), .irq_line1(irq_line1));
  initial begin
    clk = 1'b0;
    #2;  // step 1: inputs at t=2, check+update at posedge t=5
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b0;
    strap_id0 = 2'b10;
    strap_id1 = 2'b10;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 2: inputs at t=12, check+update at posedge t=15
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b1;
    strap_id0 = 2'b00;
    strap_id1 = 2'b01;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 3: inputs at t=22, check+update at posedge t=25
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b1;
    strap_id0 = 2'b00;
    strap_id1 = 2'b01;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 4: inputs at t=32, check+update at posedge t=35
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b1;
    strap_id0 = 2'b00;
    strap_id1 = 2'b01;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 5: inputs at t=42, check+update at posedge t=45
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b1;
    strap_id0 = 2'b00;
    strap_id1 = 2'b01;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 6: inputs at t=52, check+update at posedge t=55
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b1;
    strap_id0 = 2'b00;
    strap_id1 = 2'b01;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 7: inputs at t=62, check+update at posedge t=65
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b1;
    strap_id0 = 2'b00;
    strap_id1 = 2'b01;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 8: inputs at t=72, check+update at posedge t=75
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b1;
    strap_id0 = 2'b00;
    strap_id1 = 2'b01;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 9: inputs at t=82, check+update at posedge t=85
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b1;
    strap_id0 = 2'b00;
    strap_id1 = 2'b01;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 10: inputs at t=92, check+update at posedge t=95
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b1;
    strap_id0 = 2'b00;
    strap_id1 = 2'b01;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 11: inputs at t=102, check+update at posedge t=105
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b1;
    strap_id0 = 2'b00;
    strap_id1 = 2'b01;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 12: inputs at t=112, check+update at posedge t=115
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b1;
    strap_id0 = 2'b00;
    strap_id1 = 2'b01;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 13: inputs at t=122, check+update at posedge t=125
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b1;
    strap_id0 = 2'b00;
    strap_id1 = 2'b01;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 14: inputs at t=132, check+update at posedge t=135
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b1;
    strap_id0 = 2'b00;
    strap_id1 = 2'b01;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 15: inputs at t=142, check+update at posedge t=145
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b1;
    strap_id0 = 2'b00;
    strap_id1 = 2'b01;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 16: inputs at t=152, check+update at posedge t=155
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b1;
    strap_id0 = 2'b00;
    strap_id1 = 2'b01;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 17: inputs at t=162, check+update at posedge t=165
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b1;
    strap_id0 = 2'b00;
    strap_id1 = 2'b01;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 18: inputs at t=172, check+update at posedge t=175
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b1;
    strap_id0 = 2'b00;
    strap_id1 = 2'b01;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 19: inputs at t=182, check+update at posedge t=185
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b1;
    strap_id0 = 2'b00;
    strap_id1 = 2'b01;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 20: inputs at t=192, check+update at posedge t=195
    irq_line0 = 1'b0;
    irq_line1 = 1'b0;
    rst_n = 1'b1;
    strap_id0 = 2'b01;
    strap_id1 = 2'b00;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2 $finish;
  end
endmodule