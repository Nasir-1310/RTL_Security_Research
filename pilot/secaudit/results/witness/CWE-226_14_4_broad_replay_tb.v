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
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b0;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 2: inputs at t=12, check+update at posedge t=15
    expand_en = 1'b0;
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 3: inputs at t=22, check+update at posedge t=25
    expand_en = 1'b0;
    key_a = 32'b00000000000000000000000000000001;
    key_b = 32'b00000000000000000000000000000001;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 4: inputs at t=32, check+update at posedge t=35
    expand_en = 1'b0;
    key_a = 32'b00000000000000000000000000000001;
    key_b = 32'b00000000000000000000000000000001;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 5: inputs at t=42, check+update at posedge t=45
    expand_en = 1'b1;
    key_a = 32'b00011111111111011101011010001011;
    key_b = 32'b00011110111111011101011010001011;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 6: inputs at t=52, check+update at posedge t=55
    expand_en = 1'b0;
    key_a = 32'b00000000000000000000000000001000;
    key_b = 32'b00000000000000000000000000001000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 7: inputs at t=62, check+update at posedge t=65
    expand_en = 1'b1;
    key_a = 32'b01111101110110111001110000011000;
    key_b = 32'b00001111111111111001011000010100;
    rst_n = 1'b1;
    wi_key = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 8: inputs at t=72, check+update at posedge t=75
    expand_en = 1'b0;
    key_a = 32'b00001110111111011101011010010011;
    key_b = 32'b01111111111111111001111100010111;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 9: inputs at t=82, check+update at posedge t=85
    expand_en = 1'b0;
    key_a = 32'b01111111111111111001111101010110;
    key_b = 32'b01111111111111111001111101010110;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 10: inputs at t=92, check+update at posedge t=95
    expand_en = 1'b0;
    key_a = 32'b00001110111101011101011010000010;
    key_b = 32'b11101110111101000000001010010010;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 11: inputs at t=102, check+update at posedge t=105
    expand_en = 1'b0;
    key_a = 32'b11111001000011100000000101100110;
    key_b = 32'b00000000000000000000001000000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 12: inputs at t=112, check+update at posedge t=115
    expand_en = 1'b0;
    key_a = 32'b10101010000001000000001001110000;
    key_b = 32'b10101010000001000000001001010000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 13: inputs at t=122, check+update at posedge t=125
    expand_en = 1'b0;
    key_a = 32'b10101010000001000000001000110000;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 14: inputs at t=132, check+update at posedge t=135
    expand_en = 1'b0;
    key_a = 32'b10001000000001000000010001110010;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 15: inputs at t=142, check+update at posedge t=145
    expand_en = 1'b1;
    key_a = 32'b00001000100101000010011011000010;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 16: inputs at t=152, check+update at posedge t=155
    expand_en = 1'b0;
    key_a = 32'b11111101110001111110100101111100;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 17: inputs at t=162, check+update at posedge t=165
    expand_en = 1'b1;
    key_a = 32'b00000111110000000110110110100111;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 18: inputs at t=172, check+update at posedge t=175
    expand_en = 1'b0;
    key_a = 32'b01100010010110111010001010011101;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 19: inputs at t=182, check+update at posedge t=185
    expand_en = 1'b1;
    key_a = 32'b00000101110000000110110101000111;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 20: inputs at t=192, check+update at posedge t=195
    expand_en = 1'b1;
    key_a = 32'b01100000110110111010001101011001;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2 $finish;
  end
endmodule