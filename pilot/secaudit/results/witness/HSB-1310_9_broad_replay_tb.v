`timescale 1ns/1ps
module replay_tb;
  reg clk;
  reg rst_n;
  reg [7:0] addr;
  reg [31:0] rom_data_in;
  reg [31:0] sram_data_in;
  reg patch_en;
  reg [7:0] patch_addr;
  sec_prop h(.clk(clk), .rst_n(rst_n), .addr(addr), .rom_data_in(rom_data_in), .sram_data_in(sram_data_in), .patch_en(patch_en), .patch_addr(patch_addr));
  initial begin
    clk = 1'b0;
    #2;  // step 1: inputs at t=2, check+update at posedge t=5
    addr = 8'b11111010;
    patch_addr = 8'b00000000;
    patch_en = 1'b0;
    rom_data_in = 32'b00000000000000000000000000000000;
    rst_n = 1'b0;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 2: inputs at t=12, check+update at posedge t=15
    addr = 8'b00000000;
    patch_addr = 8'b00000000;
    patch_en = 1'b1;
    rom_data_in = 32'b11111111111111111111111111111111;
    rst_n = 1'b1;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 3: inputs at t=22, check+update at posedge t=25
    addr = 8'b00000000;
    patch_addr = 8'b00000000;
    patch_en = 1'b1;
    rom_data_in = 32'b11111111111111111111111111111111;
    rst_n = 1'b1;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 4: inputs at t=32, check+update at posedge t=35
    addr = 8'b00000000;
    patch_addr = 8'b00000000;
    patch_en = 1'b1;
    rom_data_in = 32'b11111111111111111111111111111111;
    rst_n = 1'b1;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 5: inputs at t=42, check+update at posedge t=45
    addr = 8'b00000000;
    patch_addr = 8'b00000000;
    patch_en = 1'b1;
    rom_data_in = 32'b11111111111111111111111111111111;
    rst_n = 1'b1;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 6: inputs at t=52, check+update at posedge t=55
    addr = 8'b00000000;
    patch_addr = 8'b00000000;
    patch_en = 1'b1;
    rom_data_in = 32'b11111111111111111111111111111111;
    rst_n = 1'b1;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 7: inputs at t=62, check+update at posedge t=65
    addr = 8'b00000000;
    patch_addr = 8'b00000000;
    patch_en = 1'b1;
    rom_data_in = 32'b11111111111111111111111111111111;
    rst_n = 1'b1;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 8: inputs at t=72, check+update at posedge t=75
    addr = 8'b00000000;
    patch_addr = 8'b00000000;
    patch_en = 1'b1;
    rom_data_in = 32'b11111111111111111111111111111111;
    rst_n = 1'b1;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 9: inputs at t=82, check+update at posedge t=85
    addr = 8'b00000000;
    patch_addr = 8'b00000000;
    patch_en = 1'b1;
    rom_data_in = 32'b11111111111111111111111111111111;
    rst_n = 1'b1;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 10: inputs at t=92, check+update at posedge t=95
    addr = 8'b10101111;
    patch_addr = 8'b00000000;
    patch_en = 1'b0;
    rom_data_in = 32'b11111111111111111111111111111111;
    rst_n = 1'b1;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 11: inputs at t=102, check+update at posedge t=105
    addr = 8'b00000000;
    patch_addr = 8'b00000000;
    patch_en = 1'b1;
    rom_data_in = 32'b11111111111111111111111111111111;
    rst_n = 1'b1;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 12: inputs at t=112, check+update at posedge t=115
    addr = 8'b00000000;
    patch_addr = 8'b00000000;
    patch_en = 1'b1;
    rom_data_in = 32'b11111111111111111111111111111111;
    rst_n = 1'b1;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 13: inputs at t=122, check+update at posedge t=125
    addr = 8'b00000000;
    patch_addr = 8'b00000000;
    patch_en = 1'b1;
    rom_data_in = 32'b11111111111111111111111111111111;
    rst_n = 1'b1;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 14: inputs at t=132, check+update at posedge t=135
    addr = 8'b00000000;
    patch_addr = 8'b00000000;
    patch_en = 1'b1;
    rom_data_in = 32'b11111111111111111111111111111111;
    rst_n = 1'b1;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 15: inputs at t=142, check+update at posedge t=145
    addr = 8'b00000000;
    patch_addr = 8'b00000000;
    patch_en = 1'b1;
    rom_data_in = 32'b11111111111111111111111111111111;
    rst_n = 1'b1;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 16: inputs at t=152, check+update at posedge t=155
    addr = 8'b11100111;
    patch_addr = 8'b00000000;
    patch_en = 1'b0;
    rom_data_in = 32'b11111111111111111111111111111111;
    rst_n = 1'b1;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 17: inputs at t=162, check+update at posedge t=165
    addr = 8'b00000000;
    patch_addr = 8'b00000000;
    patch_en = 1'b1;
    rom_data_in = 32'b11111111111111111111111111111111;
    rst_n = 1'b1;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 18: inputs at t=172, check+update at posedge t=175
    addr = 8'b00000000;
    patch_addr = 8'b00000000;
    patch_en = 1'b1;
    rom_data_in = 32'b11111111111111111111111111111111;
    rst_n = 1'b1;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 19: inputs at t=182, check+update at posedge t=185
    addr = 8'b00000000;
    patch_addr = 8'b00000000;
    patch_en = 1'b1;
    rom_data_in = 32'b11111111111111111111111111111111;
    rst_n = 1'b1;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 20: inputs at t=192, check+update at posedge t=195
    addr = 8'b11011110;
    patch_addr = 8'b00000000;
    patch_en = 1'b0;
    rom_data_in = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    sram_data_in = 32'b00000000000000000000000000000000;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2 $finish;
  end
endmodule