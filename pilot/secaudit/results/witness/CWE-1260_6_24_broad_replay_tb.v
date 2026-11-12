`timescale 1ns/1ps
module replay_tb;
  reg clk;
  reg rst_n;
  reg wen;
  reg slot_sel;
  reg [7:0] base_in;
  reg [7:0] size_in;
  reg [1:0] perm_in;
  sec_prop h(.clk(clk), .rst_n(rst_n), .wen(wen), .slot_sel(slot_sel), .base_in(base_in), .size_in(size_in), .perm_in(perm_in));
  initial begin
    clk = 1'b0;
    #2;  // step 1: inputs at t=2, check+update at posedge t=5
    base_in = 8'b00000000;
    perm_in = 2'b00;
    rst_n = 1'b0;
    size_in = 8'b00000000;
    slot_sel = 1'b0;
    wen = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 2: inputs at t=12, check+update at posedge t=15
    base_in = 8'b00000001;
    perm_in = 2'b00;
    rst_n = 1'b1;
    size_in = 8'b11111111;
    slot_sel = 1'b0;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 3: inputs at t=22, check+update at posedge t=25
    base_in = 8'b00000000;
    perm_in = 2'b00;
    rst_n = 1'b1;
    size_in = 8'b00010010;
    slot_sel = 1'b1;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 4: inputs at t=32, check+update at posedge t=35
    base_in = 8'b00111001;
    perm_in = 2'b00;
    rst_n = 1'b1;
    size_in = 8'b00010000;
    slot_sel = 1'b0;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 5: inputs at t=42, check+update at posedge t=45
    base_in = 8'b00000001;
    perm_in = 2'b00;
    rst_n = 1'b1;
    size_in = 8'b00010100;
    slot_sel = 1'b0;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 6: inputs at t=52, check+update at posedge t=55
    base_in = 8'b00100101;
    perm_in = 2'b00;
    rst_n = 1'b1;
    size_in = 8'b11011011;
    slot_sel = 1'b1;
    wen = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 7: inputs at t=62, check+update at posedge t=65
    base_in = 8'b00000001;
    perm_in = 2'b00;
    rst_n = 1'b1;
    size_in = 8'b01110000;
    slot_sel = 1'b1;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 8: inputs at t=72, check+update at posedge t=75
    base_in = 8'b00000001;
    perm_in = 2'b00;
    rst_n = 1'b1;
    size_in = 8'b00000010;
    slot_sel = 1'b0;
    wen = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 9: inputs at t=82, check+update at posedge t=85
    base_in = 8'b00000101;
    perm_in = 2'b00;
    rst_n = 1'b1;
    size_in = 8'b11111011;
    slot_sel = 1'b1;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 10: inputs at t=92, check+update at posedge t=95
    base_in = 8'b00000001;
    perm_in = 2'b00;
    rst_n = 1'b1;
    size_in = 8'b00011101;
    slot_sel = 1'b0;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 11: inputs at t=102, check+update at posedge t=105
    base_in = 8'b00000001;
    perm_in = 2'b00;
    rst_n = 1'b1;
    size_in = 8'b00010100;
    slot_sel = 1'b0;
    wen = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 12: inputs at t=112, check+update at posedge t=115
    base_in = 8'b00011011;
    perm_in = 2'b00;
    rst_n = 1'b1;
    size_in = 8'b11100110;
    slot_sel = 1'b1;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 13: inputs at t=122, check+update at posedge t=125
    base_in = 8'b10000101;
    perm_in = 2'b00;
    rst_n = 1'b1;
    size_in = 8'b00001010;
    slot_sel = 1'b1;
    wen = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 14: inputs at t=132, check+update at posedge t=135
    base_in = 8'b00000000;
    perm_in = 2'b00;
    rst_n = 1'b1;
    size_in = 8'b00000000;
    slot_sel = 1'b1;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 15: inputs at t=142, check+update at posedge t=145
    base_in = 8'b00000011;
    perm_in = 2'b00;
    rst_n = 1'b1;
    size_in = 8'b00011100;
    slot_sel = 1'b0;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 16: inputs at t=152, check+update at posedge t=155
    base_in = 8'b00000001;
    perm_in = 2'b00;
    rst_n = 1'b1;
    size_in = 8'b00000010;
    slot_sel = 1'b1;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 17: inputs at t=162, check+update at posedge t=165
    base_in = 8'b00001001;
    perm_in = 2'b00;
    rst_n = 1'b1;
    size_in = 8'b11111000;
    slot_sel = 1'b0;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 18: inputs at t=172, check+update at posedge t=175
    base_in = 8'b00000001;
    perm_in = 2'b00;
    rst_n = 1'b1;
    size_in = 8'b00000000;
    slot_sel = 1'b0;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 19: inputs at t=182, check+update at posedge t=185
    base_in = 8'b00000001;
    perm_in = 2'b00;
    rst_n = 1'b1;
    size_in = 8'b00000001;
    slot_sel = 1'b0;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 20: inputs at t=192, check+update at posedge t=195
    base_in = 8'b00000000;
    perm_in = 2'b00;
    rst_n = 1'b1;
    size_in = 8'b00000000;
    slot_sel = 1'b1;
    wen = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2 $finish;
  end
endmodule