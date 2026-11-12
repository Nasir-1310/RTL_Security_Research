`timescale 1ns/1ps
module replay_tb;
  reg clk;
  reg rst_n;
  reg key_we;
  reg [31:0] key_a;
  reg [31:0] key_b;
  reg wipe_en;
  reg [31:0] wipe_val;
  reg [31:0] msg_wdata;
  reg start;
  sec_prop h(.clk(clk), .rst_n(rst_n), .key_we(key_we), .key_a(key_a), .key_b(key_b), .wipe_en(wipe_en), .wipe_val(wipe_val), .msg_wdata(msg_wdata), .start(start));
  initial begin
    clk = 1'b0;
    #2;  // step 1: inputs at t=2, check+update at posedge t=5
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    key_we = 1'b0;
    msg_wdata = 32'b00000000000000000000000000000000;
    rst_n = 1'b0;
    start = 1'b0;
    wipe_en = 1'b0;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 2: inputs at t=12, check+update at posedge t=15
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    key_we = 1'b0;
    msg_wdata = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    start = 1'b1;
    wipe_en = 1'b0;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 3: inputs at t=22, check+update at posedge t=25
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    key_we = 1'b0;
    msg_wdata = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    start = 1'b0;
    wipe_en = 1'b1;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 4: inputs at t=32, check+update at posedge t=35
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    key_we = 1'b0;
    msg_wdata = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    start = 1'b0;
    wipe_en = 1'b0;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 5: inputs at t=42, check+update at posedge t=45
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    key_we = 1'b0;
    msg_wdata = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    start = 1'b0;
    wipe_en = 1'b0;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 6: inputs at t=52, check+update at posedge t=55
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    key_we = 1'b0;
    msg_wdata = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    start = 1'b0;
    wipe_en = 1'b0;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 7: inputs at t=62, check+update at posedge t=65
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00010000000000000000000000000000;
    key_we = 1'b1;
    msg_wdata = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    start = 1'b1;
    wipe_en = 1'b0;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 8: inputs at t=72, check+update at posedge t=75
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    key_we = 1'b0;
    msg_wdata = 32'b00010000000000000000000000000000;
    rst_n = 1'b1;
    start = 1'b0;
    wipe_en = 1'b0;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 9: inputs at t=82, check+update at posedge t=85
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    key_we = 1'b0;
    msg_wdata = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    start = 1'b0;
    wipe_en = 1'b1;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 10: inputs at t=92, check+update at posedge t=95
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000010000;
    key_we = 1'b1;
    msg_wdata = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    start = 1'b1;
    wipe_en = 1'b0;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 11: inputs at t=102, check+update at posedge t=105
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    key_we = 1'b0;
    msg_wdata = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    start = 1'b0;
    wipe_en = 1'b0;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 12: inputs at t=112, check+update at posedge t=115
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    key_we = 1'b0;
    msg_wdata = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    start = 1'b1;
    wipe_en = 1'b1;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 13: inputs at t=122, check+update at posedge t=125
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    key_we = 1'b0;
    msg_wdata = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    start = 1'b1;
    wipe_en = 1'b1;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 14: inputs at t=132, check+update at posedge t=135
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    key_we = 1'b0;
    msg_wdata = 32'b00000000000000000000000000010000;
    rst_n = 1'b1;
    start = 1'b0;
    wipe_en = 1'b1;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 15: inputs at t=142, check+update at posedge t=145
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    key_we = 1'b0;
    msg_wdata = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    start = 1'b1;
    wipe_en = 1'b1;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 16: inputs at t=152, check+update at posedge t=155
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    key_we = 1'b0;
    msg_wdata = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    start = 1'b0;
    wipe_en = 1'b1;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 17: inputs at t=162, check+update at posedge t=165
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    key_we = 1'b0;
    msg_wdata = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    start = 1'b0;
    wipe_en = 1'b1;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 18: inputs at t=172, check+update at posedge t=175
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    key_we = 1'b0;
    msg_wdata = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    start = 1'b1;
    wipe_en = 1'b1;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 19: inputs at t=182, check+update at posedge t=185
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    key_we = 1'b0;
    msg_wdata = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    start = 1'b0;
    wipe_en = 1'b1;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 20: inputs at t=192, check+update at posedge t=195
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    key_we = 1'b0;
    msg_wdata = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    start = 1'b0;
    wipe_en = 1'b0;
    wipe_val = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2 $finish;
  end
endmodule