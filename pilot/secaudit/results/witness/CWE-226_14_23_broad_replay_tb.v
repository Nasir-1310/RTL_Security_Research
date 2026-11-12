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
    key_a = 32'b00000000000000000000000000000001;
    key_b = 32'b00000000000000000000000000000001;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 3: inputs at t=22, check+update at posedge t=25
    expand_en = 1'b1;
    key_a = 32'b00000001100000000000000100000101;
    key_b = 32'b00000000000000000000000000000001;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 4: inputs at t=32, check+update at posedge t=35
    expand_en = 1'b1;
    key_a = 32'b00000000100000000000000000011001;
    key_b = 32'b00000000000000000000000000011001;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 5: inputs at t=42, check+update at posedge t=45
    expand_en = 1'b1;
    key_a = 32'b00000001100000000000000100111101;
    key_b = 32'b00000000000000000000000000011001;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 6: inputs at t=52, check+update at posedge t=55
    expand_en = 1'b1;
    key_a = 32'b00000000000000000000000000101001;
    key_b = 32'b00000000000100000000000000010001;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 7: inputs at t=62, check+update at posedge t=65
    expand_en = 1'b1;
    key_a = 32'b00000000000000000000100001010000;
    key_b = 32'b00000000000000000000100000110000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 8: inputs at t=72, check+update at posedge t=75
    expand_en = 1'b0;
    key_a = 32'b01100110110101011101101100110101;
    key_b = 32'b01100110110101011101101100110101;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 9: inputs at t=82, check+update at posedge t=85
    expand_en = 1'b1;
    key_a = 32'b01100110100001011111111001100100;
    key_b = 32'b01100110110001011111111001100100;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 10: inputs at t=92, check+update at posedge t=95
    expand_en = 1'b0;
    key_a = 32'b00100110100001011111111010100100;
    key_b = 32'b00100110110001011111111010100100;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 11: inputs at t=102, check+update at posedge t=105
    expand_en = 1'b0;
    key_a = 32'b10000000011111011101100110110111;
    key_b = 32'b10000000011111011101100110110111;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 12: inputs at t=112, check+update at posedge t=115
    expand_en = 1'b0;
    key_a = 32'b00110011001011110111011000001110;
    key_b = 32'b00110011011011110111011000001110;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 13: inputs at t=122, check+update at posedge t=125
    expand_en = 1'b1;
    key_a = 32'b00110011101011110111011000001110;
    key_b = 32'b00110011111011110111011000001110;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 14: inputs at t=132, check+update at posedge t=135
    expand_en = 1'b1;
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 15: inputs at t=142, check+update at posedge t=145
    expand_en = 1'b1;
    key_a = 32'b11100110110100111000000011111101;
    key_b = 32'b11100110010100111000000011111101;
    rst_n = 1'b1;
    wi_key = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 16: inputs at t=152, check+update at posedge t=155
    expand_en = 1'b1;
    key_a = 32'b01110111110001001100100001010100;
    key_b = 32'b01110111110001011100100001010100;
    rst_n = 1'b1;
    wi_key = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 17: inputs at t=162, check+update at posedge t=165
    expand_en = 1'b0;
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 18: inputs at t=172, check+update at posedge t=175
    expand_en = 1'b0;
    key_a = 32'b00000000000000000000000000000000;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 19: inputs at t=182, check+update at posedge t=185
    expand_en = 1'b1;
    key_a = 32'b00000111110000100100000001011010;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 20: inputs at t=192, check+update at posedge t=195
    expand_en = 1'b1;
    key_a = 32'b00000000000000000000000000001011;
    key_b = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    wi_key = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2 $finish;
  end
endmodule