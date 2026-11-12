`timescale 1ns/1ps
module replay_tb;
  reg clk;
  reg rst_n;
  reg [31:0] key_a;
  reg [31:0] key_b;
  reg expand_en;
  reg wi_key;
  sec_prop h(.clk(clk), .rst_n(rst_n), .key_a(key_a), .key_b(key_b), .expand_en(expand_en), .wi_key(wi_key));
  initial begin
    clk = 1'b0;
    #2;  // step 1: inputs at t=2, check+update at posedge t=5
    expand_en = 1'b0;
    key_a = 32'b00000000000000000000000000000001;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b0;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 2: inputs at t=12, check+update at posedge t=15
    expand_en = 1'b1;
    key_a = 32'b00000000000000000010010000000001;
    key_b = 32'b00000000000000000010010000000001;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 3: inputs at t=22, check+update at posedge t=25
    expand_en = 1'b1;
    key_a = 32'b00000100000100100010010100001001;
    key_b = 32'b00101100000100101011110000101001;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 4: inputs at t=32, check+update at posedge t=35
    expand_en = 1'b1;
    key_a = 32'b00000110000100110010010101100010;
    key_b = 32'b00000110000100110010010001100010;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 5: inputs at t=42, check+update at posedge t=45
    expand_en = 1'b0;
    key_a = 32'b00010110000110110010010101011110;
    key_b = 32'b00010110000110111010000001110010;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 6: inputs at t=52, check+update at posedge t=55
    expand_en = 1'b1;
    key_a = 32'b00010110000110110010010101010110;
    key_b = 32'b00010110000110110010010101010110;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 7: inputs at t=62, check+update at posedge t=65
    expand_en = 1'b1;
    key_a = 32'b11111101111111101101011100111110;
    key_b = 32'b11101001111111001101010100011110;
    rst_n = 1'b1;
    wi_key = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 8: inputs at t=72, check+update at posedge t=75
    expand_en = 1'b1;
    key_a = 32'b01111111110100000110110001000000;
    key_b = 32'b01111111110100000111110001000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 9: inputs at t=82, check+update at posedge t=85
    expand_en = 1'b0;
    key_a = 32'b00001000000000100101010110101001;
    key_b = 32'b00001000000000100101010101101001;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 10: inputs at t=92, check+update at posedge t=95
    expand_en = 1'b0;
    key_a = 32'b00100000000100100100100101111001;
    key_b = 32'b00100000000100100100100101111001;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 11: inputs at t=102, check+update at posedge t=105
    expand_en = 1'b0;
    key_a = 32'b01100000000100101100100101110111;
    key_b = 32'b01111111110100000111110000000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 12: inputs at t=112, check+update at posedge t=115
    expand_en = 1'b0;
    key_a = 32'b01111111110100000110110001000100;
    key_b = 32'b01111100010100000110010000000100;
    rst_n = 1'b1;
    wi_key = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 13: inputs at t=122, check+update at posedge t=125
    expand_en = 1'b0;
    key_a = 32'b01111111110100000111110011000010;
    key_b = 32'b01111111110100000111110001011100;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 14: inputs at t=132, check+update at posedge t=135
    expand_en = 1'b0;
    key_a = 32'b00110101001101010100100100001110;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 15: inputs at t=142, check+update at posedge t=145
    expand_en = 1'b1;
    key_a = 32'b01111110100010001011010101110101;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 16: inputs at t=152, check+update at posedge t=155
    expand_en = 1'b0;
    key_a = 32'b10000001011101110101111110001110;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 17: inputs at t=162, check+update at posedge t=165
    expand_en = 1'b1;
    key_a = 32'b00111111100110110100110111010111;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 18: inputs at t=172, check+update at posedge t=175
    expand_en = 1'b0;
    key_a = 32'b00000000000000100000000000101100;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 19: inputs at t=182, check+update at posedge t=185
    expand_en = 1'b1;
    key_a = 32'b00111111100111110100110101110110;
    key_b = 32'b00000000000000100000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 20: inputs at t=192, check+update at posedge t=195
    expand_en = 1'b1;
    key_a = 32'b00011101100110000000110000111100;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2 $finish;
  end
endmodule