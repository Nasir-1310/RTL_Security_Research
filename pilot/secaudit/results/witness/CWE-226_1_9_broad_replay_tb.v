`timescale 1ns/1ps
module replay_tb;
  reg clk;
  reg rst_n;
  reg write_en;
  reg [1:0] addr;
  reg [7:0] wdata_a;
  reg [7:0] wdata_b;
  reg start;
  reg [7:0] key;
  sec_prop h(.clk(clk), .rst_n(rst_n), .write_en(write_en), .addr(addr), .wdata_a(wdata_a), .wdata_b(wdata_b), .start(start), .key(key));
  initial begin
    clk = 1'b0;
    #2;  // step 1: inputs at t=2, check+update at posedge t=5
    addr = 2'b10;
    key = 8'b00000000;
    rst_n = 1'b0;
    start = 1'b0;
    wdata_a = 8'b00000000;
    wdata_b = 8'b00000000;
    write_en = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 2: inputs at t=12, check+update at posedge t=15
    addr = 2'b10;
    key = 8'b00000000;
    rst_n = 1'b1;
    start = 1'b0;
    wdata_a = 8'b11001000;
    wdata_b = 8'b00000100;
    write_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 3: inputs at t=22, check+update at posedge t=25
    addr = 2'b11;
    key = 8'b00000000;
    rst_n = 1'b1;
    start = 1'b1;
    wdata_a = 8'b00000000;
    wdata_b = 8'b00100000;
    write_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 4: inputs at t=32, check+update at posedge t=35
    addr = 2'b10;
    key = 8'b00000000;
    rst_n = 1'b1;
    start = 1'b1;
    wdata_a = 8'b00000000;
    wdata_b = 8'b00000000;
    write_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 5: inputs at t=42, check+update at posedge t=45
    addr = 2'b11;
    key = 8'b00000000;
    rst_n = 1'b1;
    start = 1'b1;
    wdata_a = 8'b00000000;
    wdata_b = 8'b00000000;
    write_en = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 6: inputs at t=52, check+update at posedge t=55
    addr = 2'b11;
    key = 8'b00000000;
    rst_n = 1'b1;
    start = 1'b1;
    wdata_a = 8'b00000000;
    wdata_b = 8'b00000000;
    write_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 7: inputs at t=62, check+update at posedge t=65
    addr = 2'b00;
    key = 8'b00000000;
    rst_n = 1'b1;
    start = 1'b1;
    wdata_a = 8'b00000000;
    wdata_b = 8'b00000000;
    write_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 8: inputs at t=72, check+update at posedge t=75
    addr = 2'b11;
    key = 8'b00000000;
    rst_n = 1'b1;
    start = 1'b1;
    wdata_a = 8'b00000000;
    wdata_b = 8'b00000000;
    write_en = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 9: inputs at t=82, check+update at posedge t=85
    addr = 2'b01;
    key = 8'b00000000;
    rst_n = 1'b1;
    start = 1'b0;
    wdata_a = 8'b10001101;
    wdata_b = 8'b00000000;
    write_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 10: inputs at t=92, check+update at posedge t=95
    addr = 2'b00;
    key = 8'b00000000;
    rst_n = 1'b1;
    start = 1'b0;
    wdata_a = 8'b10000001;
    wdata_b = 8'b00000000;
    write_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 11: inputs at t=102, check+update at posedge t=105
    addr = 2'b00;
    key = 8'b00000000;
    rst_n = 1'b1;
    start = 1'b0;
    wdata_a = 8'b10100000;
    wdata_b = 8'b00000000;
    write_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 12: inputs at t=112, check+update at posedge t=115
    addr = 2'b01;
    key = 8'b00000000;
    rst_n = 1'b1;
    start = 1'b1;
    wdata_a = 8'b10101110;
    wdata_b = 8'b00000000;
    write_en = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 13: inputs at t=122, check+update at posedge t=125
    addr = 2'b11;
    key = 8'b00000000;
    rst_n = 1'b1;
    start = 1'b0;
    wdata_a = 8'b00100100;
    wdata_b = 8'b00000000;
    write_en = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 14: inputs at t=132, check+update at posedge t=135
    addr = 2'b10;
    key = 8'b00000000;
    rst_n = 1'b1;
    start = 1'b1;
    wdata_a = 8'b00110101;
    wdata_b = 8'b00000000;
    write_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 15: inputs at t=142, check+update at posedge t=145
    addr = 2'b00;
    key = 8'b00000000;
    rst_n = 1'b1;
    start = 1'b0;
    wdata_a = 8'b00000000;
    wdata_b = 8'b00000000;
    write_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 16: inputs at t=152, check+update at posedge t=155
    addr = 2'b01;
    key = 8'b00000000;
    rst_n = 1'b1;
    start = 1'b0;
    wdata_a = 8'b00101111;
    wdata_b = 8'b00000000;
    write_en = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 17: inputs at t=162, check+update at posedge t=165
    addr = 2'b10;
    key = 8'b00000000;
    rst_n = 1'b1;
    start = 1'b0;
    wdata_a = 8'b01110111;
    wdata_b = 8'b00000000;
    write_en = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 18: inputs at t=172, check+update at posedge t=175
    addr = 2'b01;
    key = 8'b00000000;
    rst_n = 1'b1;
    start = 1'b0;
    wdata_a = 8'b00000000;
    wdata_b = 8'b00000000;
    write_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 19: inputs at t=182, check+update at posedge t=185
    addr = 2'b10;
    key = 8'b00000000;
    rst_n = 1'b1;
    start = 1'b0;
    wdata_a = 8'b00000000;
    wdata_b = 8'b00000000;
    write_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 20: inputs at t=192, check+update at posedge t=195
    addr = 2'b11;
    key = 8'b00000000;
    rst_n = 1'b1;
    start = 1'b0;
    wdata_a = 8'b00000000;
    wdata_b = 8'b00000000;
    write_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2 $finish;
  end
endmodule