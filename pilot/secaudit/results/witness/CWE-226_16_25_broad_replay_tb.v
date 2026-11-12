`timescale 1ns/1ps
module replay_tb;
  reg clk;
  reg rst_n;
  reg [7:0] wd_a;
  reg [7:0] wd_b;
  reg push;
  reg pop;
  reg wi_flush;
  sec_prop h(.clk(clk), .rst_n(rst_n), .wd_a(wd_a), .wd_b(wd_b), .push(push), .pop(pop), .wi_flush(wi_flush));
  initial begin
    clk = 1'b0;
    #2;  // step 1: inputs at t=2, check+update at posedge t=5
    pop = 1'b0;
    push = 1'b1;
    rst_n = 1'b0;
    wd_a = 8'b00000000;
    wd_b = 8'b00000000;
    wi_flush = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 2: inputs at t=12, check+update at posedge t=15
    pop = 1'b0;
    push = 1'b0;
    rst_n = 1'b1;
    wd_a = 8'b11000000;
    wd_b = 8'b00000000;
    wi_flush = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 3: inputs at t=22, check+update at posedge t=25
    pop = 1'b0;
    push = 1'b0;
    rst_n = 1'b1;
    wd_a = 8'b01000000;
    wd_b = 8'b00000000;
    wi_flush = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 4: inputs at t=32, check+update at posedge t=35
    pop = 1'b0;
    push = 1'b0;
    rst_n = 1'b1;
    wd_a = 8'b00000000;
    wd_b = 8'b00000000;
    wi_flush = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 5: inputs at t=42, check+update at posedge t=45
    pop = 1'b0;
    push = 1'b1;
    rst_n = 1'b1;
    wd_a = 8'b01000010;
    wd_b = 8'b01100110;
    wi_flush = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 6: inputs at t=52, check+update at posedge t=55
    pop = 1'b1;
    push = 1'b1;
    rst_n = 1'b1;
    wd_a = 8'b00000000;
    wd_b = 8'b00000000;
    wi_flush = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 7: inputs at t=62, check+update at posedge t=65
    pop = 1'b0;
    push = 1'b1;
    rst_n = 1'b1;
    wd_a = 8'b00000000;
    wd_b = 8'b00000000;
    wi_flush = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 8: inputs at t=72, check+update at posedge t=75
    pop = 1'b0;
    push = 1'b1;
    rst_n = 1'b1;
    wd_a = 8'b00000000;
    wd_b = 8'b00000000;
    wi_flush = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 9: inputs at t=82, check+update at posedge t=85
    pop = 1'b0;
    push = 1'b1;
    rst_n = 1'b1;
    wd_a = 8'b00000000;
    wd_b = 8'b00000000;
    wi_flush = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 10: inputs at t=92, check+update at posedge t=95
    pop = 1'b1;
    push = 1'b1;
    rst_n = 1'b1;
    wd_a = 8'b00000000;
    wd_b = 8'b00000000;
    wi_flush = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 11: inputs at t=102, check+update at posedge t=105
    pop = 1'b0;
    push = 1'b1;
    rst_n = 1'b1;
    wd_a = 8'b01001000;
    wd_b = 8'b00000000;
    wi_flush = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 12: inputs at t=112, check+update at posedge t=115
    pop = 1'b0;
    push = 1'b0;
    rst_n = 1'b1;
    wd_a = 8'b00000000;
    wd_b = 8'b00000000;
    wi_flush = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2 $finish;
  end
endmodule