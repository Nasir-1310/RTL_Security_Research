`timescale 1ns/1ps
module replay_tb;
  reg clk;
  reg rst_n;
  reg start;
  reg process;
  reg done;
  reg [7:0] msg_a;
  reg [7:0] msg_b;
  reg msg_valid;
  sec_prop h(.clk(clk), .rst_n(rst_n), .start(start), .process(process), .done(done), .msg_a(msg_a), .msg_b(msg_b), .msg_valid(msg_valid));
  initial begin
    clk = 1'b0;
    #2;  // step 1: inputs at t=2, check+update at posedge t=5
    done = 1'b0;
    msg_a = 8'b00000000;
    msg_b = 8'b00000000;
    msg_valid = 1'b0;
    process = 1'b0;
    rst_n = 1'b0;
    start = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 2: inputs at t=12, check+update at posedge t=15
    done = 1'b0;
    msg_a = 8'b00000000;
    msg_b = 8'b00000000;
    msg_valid = 1'b0;
    process = 1'b0;
    rst_n = 1'b1;
    start = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 3: inputs at t=22, check+update at posedge t=25
    done = 1'b1;
    msg_a = 8'b00000001;
    msg_b = 8'b11111110;
    msg_valid = 1'b1;
    process = 1'b0;
    rst_n = 1'b1;
    start = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 4: inputs at t=32, check+update at posedge t=35
    done = 1'b0;
    msg_a = 8'b00000000;
    msg_b = 8'b00000000;
    msg_valid = 1'b0;
    process = 1'b0;
    rst_n = 1'b1;
    start = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 5: inputs at t=42, check+update at posedge t=45
    done = 1'b0;
    msg_a = 8'b00000000;
    msg_b = 8'b00000000;
    msg_valid = 1'b0;
    process = 1'b0;
    rst_n = 1'b1;
    start = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 6: inputs at t=52, check+update at posedge t=55
    done = 1'b0;
    msg_a = 8'b00000000;
    msg_b = 8'b00000000;
    msg_valid = 1'b0;
    process = 1'b0;
    rst_n = 1'b1;
    start = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 7: inputs at t=62, check+update at posedge t=65
    done = 1'b0;
    msg_a = 8'b00000000;
    msg_b = 8'b00000000;
    msg_valid = 1'b0;
    process = 1'b0;
    rst_n = 1'b1;
    start = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 8: inputs at t=72, check+update at posedge t=75
    done = 1'b0;
    msg_a = 8'b00000000;
    msg_b = 8'b00000000;
    msg_valid = 1'b0;
    process = 1'b0;
    rst_n = 1'b1;
    start = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 9: inputs at t=82, check+update at posedge t=85
    done = 1'b0;
    msg_a = 8'b00000000;
    msg_b = 8'b00000000;
    msg_valid = 1'b0;
    process = 1'b0;
    rst_n = 1'b1;
    start = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 10: inputs at t=92, check+update at posedge t=95
    done = 1'b0;
    msg_a = 8'b00000000;
    msg_b = 8'b00000000;
    msg_valid = 1'b0;
    process = 1'b0;
    rst_n = 1'b1;
    start = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 11: inputs at t=102, check+update at posedge t=105
    done = 1'b0;
    msg_a = 8'b00000000;
    msg_b = 8'b00000000;
    msg_valid = 1'b0;
    process = 1'b0;
    rst_n = 1'b1;
    start = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 12: inputs at t=112, check+update at posedge t=115
    done = 1'b0;
    msg_a = 8'b00000000;
    msg_b = 8'b00000000;
    msg_valid = 1'b0;
    process = 1'b0;
    rst_n = 1'b1;
    start = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 13: inputs at t=122, check+update at posedge t=125
    done = 1'b0;
    msg_a = 8'b00000000;
    msg_b = 8'b00000000;
    msg_valid = 1'b0;
    process = 1'b0;
    rst_n = 1'b1;
    start = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 14: inputs at t=132, check+update at posedge t=135
    done = 1'b0;
    msg_a = 8'b00000000;
    msg_b = 8'b00000000;
    msg_valid = 1'b0;
    process = 1'b0;
    rst_n = 1'b1;
    start = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 15: inputs at t=142, check+update at posedge t=145
    done = 1'b0;
    msg_a = 8'b00000000;
    msg_b = 8'b00000000;
    msg_valid = 1'b0;
    process = 1'b0;
    rst_n = 1'b1;
    start = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 16: inputs at t=152, check+update at posedge t=155
    done = 1'b0;
    msg_a = 8'b00000000;
    msg_b = 8'b00000000;
    msg_valid = 1'b0;
    process = 1'b0;
    rst_n = 1'b1;
    start = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 17: inputs at t=162, check+update at posedge t=165
    done = 1'b0;
    msg_a = 8'b00000000;
    msg_b = 8'b00000000;
    msg_valid = 1'b0;
    process = 1'b0;
    rst_n = 1'b1;
    start = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 18: inputs at t=172, check+update at posedge t=175
    done = 1'b0;
    msg_a = 8'b00000000;
    msg_b = 8'b00000000;
    msg_valid = 1'b0;
    process = 1'b0;
    rst_n = 1'b1;
    start = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 19: inputs at t=182, check+update at posedge t=185
    done = 1'b0;
    msg_a = 8'b11111100;
    msg_b = 8'b00000000;
    msg_valid = 1'b0;
    process = 1'b0;
    rst_n = 1'b1;
    start = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 20: inputs at t=192, check+update at posedge t=195
    done = 1'b0;
    msg_a = 8'b00000000;
    msg_b = 8'b00000000;
    msg_valid = 1'b1;
    process = 1'b0;
    rst_n = 1'b1;
    start = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2 $finish;
  end
endmodule