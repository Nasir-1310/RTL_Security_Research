`timescale 1ns/1ps
module replay_tb;
  reg clk;
  reg rst_n;
  reg read_req;
  reg ecc_ready;
  reg [31:0] core_data;
  reg [31:0] mask;
  sec_prop h(.clk(clk), .rst_n(rst_n), .read_req(read_req), .ecc_ready(ecc_ready), .core_data(core_data), .mask(mask));
  initial begin
    clk = 1'b0;
    #2;  // step 1: inputs at t=2, check+update at posedge t=5
    core_data = 32'b00000000000000000000000000000000;
    ecc_ready = 1'b1;
    mask = 32'b00000000000000000000000000000000;
    read_req = 1'b0;
    rst_n = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 2: inputs at t=12, check+update at posedge t=15
    core_data = 32'b10000000000000000000000000000000;
    ecc_ready = 1'b1;
    mask = 32'b10000000000000000000000000000000;
    read_req = 1'b1;
    rst_n = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 3: inputs at t=22, check+update at posedge t=25
    core_data = 32'b00000000000000000000000000000000;
    ecc_ready = 1'b0;
    mask = 32'b00000000000000000000000000000000;
    read_req = 1'b0;
    rst_n = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 4: inputs at t=32, check+update at posedge t=35
    core_data = 32'b00000000000000000000000000000000;
    ecc_ready = 1'b1;
    mask = 32'b00000000000000000000000000000000;
    read_req = 1'b1;
    rst_n = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 5: inputs at t=42, check+update at posedge t=45
    core_data = 32'b00000000000000000000000000000000;
    ecc_ready = 1'b1;
    mask = 32'b00000000000000000000000000000000;
    read_req = 1'b1;
    rst_n = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 6: inputs at t=52, check+update at posedge t=55
    core_data = 32'b00000000000000000000000000000000;
    ecc_ready = 1'b1;
    mask = 32'b00000000000000000000000000000000;
    read_req = 1'b1;
    rst_n = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 7: inputs at t=62, check+update at posedge t=65
    core_data = 32'b00000000000000000000000000000000;
    ecc_ready = 1'b1;
    mask = 32'b00000000000000000000000000000000;
    read_req = 1'b1;
    rst_n = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 8: inputs at t=72, check+update at posedge t=75
    core_data = 32'b00000000000000000000000000000000;
    ecc_ready = 1'b1;
    mask = 32'b00000000000000000000000000000000;
    read_req = 1'b1;
    rst_n = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 9: inputs at t=82, check+update at posedge t=85
    core_data = 32'b00000000000000000000000000000000;
    ecc_ready = 1'b1;
    mask = 32'b00000000000000000000000000000000;
    read_req = 1'b1;
    rst_n = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 10: inputs at t=92, check+update at posedge t=95
    core_data = 32'b00000000000000000000000000000000;
    ecc_ready = 1'b1;
    mask = 32'b00000000000000000000000000000000;
    read_req = 1'b1;
    rst_n = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 11: inputs at t=102, check+update at posedge t=105
    core_data = 32'b00000000000000000000000000000000;
    ecc_ready = 1'b1;
    mask = 32'b00000000000000000000000000000000;
    read_req = 1'b1;
    rst_n = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 12: inputs at t=112, check+update at posedge t=115
    core_data = 32'b00000000000000000000000000000000;
    ecc_ready = 1'b1;
    mask = 32'b00000000000000000000000000000000;
    read_req = 1'b1;
    rst_n = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 13: inputs at t=122, check+update at posedge t=125
    core_data = 32'b00000000000000000000000000000000;
    ecc_ready = 1'b1;
    mask = 32'b00000000000000000000000000000000;
    read_req = 1'b1;
    rst_n = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 14: inputs at t=132, check+update at posedge t=135
    core_data = 32'b00000000000000000000000000000000;
    ecc_ready = 1'b1;
    mask = 32'b00000000000000000000000000000000;
    read_req = 1'b1;
    rst_n = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 15: inputs at t=142, check+update at posedge t=145
    core_data = 32'b00000000000000000000000000000000;
    ecc_ready = 1'b1;
    mask = 32'b00000000000000000000000000000000;
    read_req = 1'b1;
    rst_n = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 16: inputs at t=152, check+update at posedge t=155
    core_data = 32'b00000000000000000000000000000000;
    ecc_ready = 1'b1;
    mask = 32'b00000000000000000000000000000000;
    read_req = 1'b1;
    rst_n = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 17: inputs at t=162, check+update at posedge t=165
    core_data = 32'b00000000000000000000000000000000;
    ecc_ready = 1'b1;
    mask = 32'b00000000000000000000000000000000;
    read_req = 1'b1;
    rst_n = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 18: inputs at t=172, check+update at posedge t=175
    core_data = 32'b00000000000000000000000000000000;
    ecc_ready = 1'b1;
    mask = 32'b00000000000000000000000000000000;
    read_req = 1'b1;
    rst_n = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 19: inputs at t=182, check+update at posedge t=185
    core_data = 32'b00000000000000000000000000000000;
    ecc_ready = 1'b1;
    mask = 32'b00000000000000000000000000000000;
    read_req = 1'b1;
    rst_n = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 20: inputs at t=192, check+update at posedge t=195
    core_data = 32'b00000000000000000000000000000000;
    ecc_ready = 1'b1;
    mask = 32'b00000000000000000000000000000000;
    read_req = 1'b0;
    rst_n = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2 $finish;
  end
endmodule