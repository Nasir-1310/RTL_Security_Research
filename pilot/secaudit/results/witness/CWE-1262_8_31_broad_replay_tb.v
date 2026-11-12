`timescale 1ns/1ps
module replay_tb;
  reg clk;
  reg rst_n;
  reg wen;
  reg ren;
  reg [7:0] addr;
  reg [31:0] wdata;
  reg policy_en;
  reg [3:0] master_id;
  reg hw_lock;
  sec_prop h(.clk(clk), .rst_n(rst_n), .wen(wen), .ren(ren), .addr(addr), .wdata(wdata), .policy_en(policy_en), .master_id(master_id), .hw_lock(hw_lock));
  initial begin
    clk = 1'b0;
    #2;  // step 1: inputs at t=2, check+update at posedge t=5
    addr = 8'b00000000;
    hw_lock = 1'b0;
    master_id = 4'b0000;
    policy_en = 1'b0;
    ren = 1'b0;
    rst_n = 1'b0;
    wdata = 32'b00000000000000000000000000000000;
    wen = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 2: inputs at t=12, check+update at posedge t=15
    addr = 8'b00000000;
    hw_lock = 1'b0;
    master_id = 4'b0000;
    policy_en = 1'b1;
    ren = 1'b0;
    rst_n = 1'b1;
    wdata = 32'b01001011000000100000000000011011;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 3: inputs at t=22, check+update at posedge t=25
    addr = 8'b00000000;
    hw_lock = 1'b1;
    master_id = 4'b0000;
    policy_en = 1'b0;
    ren = 1'b1;
    rst_n = 1'b1;
    wdata = 32'b00000000000000000000000000000000;
    wen = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 4: inputs at t=32, check+update at posedge t=35
    addr = 8'b00000000;
    hw_lock = 1'b1;
    master_id = 4'b0000;
    policy_en = 1'b0;
    ren = 1'b1;
    rst_n = 1'b1;
    wdata = 32'b00000000000000000000000000000000;
    wen = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 5: inputs at t=42, check+update at posedge t=45
    addr = 8'b00000000;
    hw_lock = 1'b0;
    master_id = 4'b0000;
    policy_en = 1'b1;
    ren = 1'b0;
    rst_n = 1'b1;
    wdata = 32'b00000000000000000000000000000001;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 6: inputs at t=52, check+update at posedge t=55
    addr = 8'b00000001;
    hw_lock = 1'b0;
    master_id = 4'b0000;
    policy_en = 1'b1;
    ren = 1'b1;
    rst_n = 1'b1;
    wdata = 32'b00000000000000000000000000000000;
    wen = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 7: inputs at t=62, check+update at posedge t=65
    addr = 8'b00000000;
    hw_lock = 1'b0;
    master_id = 4'b0000;
    policy_en = 1'b1;
    ren = 1'b0;
    rst_n = 1'b1;
    wdata = 32'b00011001110011000000000000000010;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 8: inputs at t=72, check+update at posedge t=75
    addr = 8'b00000000;
    hw_lock = 1'b0;
    master_id = 4'b0000;
    policy_en = 1'b1;
    ren = 1'b0;
    rst_n = 1'b1;
    wdata = 32'b00011001110011011110001011000110;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 9: inputs at t=82, check+update at posedge t=85
    addr = 8'b00000001;
    hw_lock = 1'b1;
    master_id = 4'b0000;
    policy_en = 1'b1;
    ren = 1'b0;
    rst_n = 1'b1;
    wdata = 32'b00000000000000000000000000000000;
    wen = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 10: inputs at t=92, check+update at posedge t=95
    addr = 8'b00000000;
    hw_lock = 1'b1;
    master_id = 4'b0000;
    policy_en = 1'b0;
    ren = 1'b0;
    rst_n = 1'b1;
    wdata = 32'b00000000000000000000000000000000;
    wen = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 11: inputs at t=102, check+update at posedge t=105
    addr = 8'b00000000;
    hw_lock = 1'b0;
    master_id = 4'b0000;
    policy_en = 1'b1;
    ren = 1'b0;
    rst_n = 1'b1;
    wdata = 32'b00011000000000000000000000000010;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 12: inputs at t=112, check+update at posedge t=115
    addr = 8'b00000000;
    hw_lock = 1'b0;
    master_id = 4'b0000;
    policy_en = 1'b1;
    ren = 1'b0;
    rst_n = 1'b1;
    wdata = 32'b00000000000000000000000000000011;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 13: inputs at t=122, check+update at posedge t=125
    addr = 8'b00000001;
    hw_lock = 1'b0;
    master_id = 4'b0000;
    policy_en = 1'b1;
    ren = 1'b1;
    rst_n = 1'b1;
    wdata = 32'b00000000000000000000000000000000;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 14: inputs at t=132, check+update at posedge t=135
    addr = 8'b00000000;
    hw_lock = 1'b1;
    master_id = 4'b0000;
    policy_en = 1'b0;
    ren = 1'b1;
    rst_n = 1'b1;
    wdata = 32'b00000000000000000000000000000000;
    wen = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 15: inputs at t=142, check+update at posedge t=145
    addr = 8'b00000000;
    hw_lock = 1'b1;
    master_id = 4'b0000;
    policy_en = 1'b0;
    ren = 1'b1;
    rst_n = 1'b1;
    wdata = 32'b00000000000000000000000000000000;
    wen = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 16: inputs at t=152, check+update at posedge t=155
    addr = 8'b00000000;
    hw_lock = 1'b1;
    master_id = 4'b0000;
    policy_en = 1'b0;
    ren = 1'b1;
    rst_n = 1'b1;
    wdata = 32'b00000000000000000000000000000000;
    wen = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 17: inputs at t=162, check+update at posedge t=165
    addr = 8'b00000000;
    hw_lock = 1'b1;
    master_id = 4'b0000;
    policy_en = 1'b0;
    ren = 1'b1;
    rst_n = 1'b1;
    wdata = 32'b00000000000000000000000000000000;
    wen = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 18: inputs at t=172, check+update at posedge t=175
    addr = 8'b00000000;
    hw_lock = 1'b1;
    master_id = 4'b0000;
    policy_en = 1'b0;
    ren = 1'b1;
    rst_n = 1'b1;
    wdata = 32'b00000000000000000000000000000000;
    wen = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 19: inputs at t=182, check+update at posedge t=185
    addr = 8'b00000000;
    hw_lock = 1'b0;
    master_id = 4'b0000;
    policy_en = 1'b1;
    ren = 1'b0;
    rst_n = 1'b1;
    wdata = 32'b00000000000000000000000000000010;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 20: inputs at t=192, check+update at posedge t=195
    addr = 8'b00000000;
    hw_lock = 1'b0;
    master_id = 4'b0000;
    policy_en = 1'b0;
    ren = 1'b0;
    rst_n = 1'b1;
    wdata = 32'b00000000000000000000000000000000;
    wen = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2 $finish;
  end
endmodule