`timescale 1ns/1ps
module replay_tb;
  reg clk;
  reg [7:0] dma_addr;
  reg dma_req;
  reg policy_en;
  reg [7:0] pmp_lo;
  reg [7:0] pmp_hi;
  sec_prop h(.clk(clk), .dma_addr(dma_addr), .dma_req(dma_req), .policy_en(policy_en), .pmp_lo(pmp_lo), .pmp_hi(pmp_hi));
  initial begin
    clk = 1'b0;
    #2;  // step 1: inputs at t=2, check+update at posedge t=5
    dma_addr = 8'b11001000;
    dma_req = 1'b1;
    pmp_hi = 8'b00100011;
    pmp_lo = 8'b00010010;
    policy_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 2: inputs at t=12, check+update at posedge t=15
    dma_addr = 8'b10000000;
    dma_req = 1'b1;
    pmp_hi = 8'b01111011;
    pmp_lo = 8'b00000001;
    policy_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 3: inputs at t=22, check+update at posedge t=25
    dma_addr = 8'b10000000;
    dma_req = 1'b1;
    pmp_hi = 8'b01110000;
    pmp_lo = 8'b00000001;
    policy_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 4: inputs at t=32, check+update at posedge t=35
    dma_addr = 8'b10010000;
    dma_req = 1'b1;
    pmp_hi = 8'b01101111;
    pmp_lo = 8'b00010001;
    policy_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 5: inputs at t=42, check+update at posedge t=45
    dma_addr = 8'b10000000;
    dma_req = 1'b1;
    pmp_hi = 8'b01111111;
    pmp_lo = 8'b00000001;
    policy_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 6: inputs at t=52, check+update at posedge t=55
    dma_addr = 8'b10000000;
    dma_req = 1'b0;
    pmp_hi = 8'b01000000;
    pmp_lo = 8'b10000001;
    policy_en = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 7: inputs at t=62, check+update at posedge t=65
    dma_addr = 8'b10000000;
    dma_req = 1'b1;
    pmp_hi = 8'b01111111;
    pmp_lo = 8'b00000001;
    policy_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 8: inputs at t=72, check+update at posedge t=75
    dma_addr = 8'b10000000;
    dma_req = 1'b1;
    pmp_hi = 8'b01000000;
    pmp_lo = 8'b00000001;
    policy_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 9: inputs at t=82, check+update at posedge t=85
    dma_addr = 8'b10000000;
    dma_req = 1'b1;
    pmp_hi = 8'b00000000;
    pmp_lo = 8'b00000001;
    policy_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 10: inputs at t=92, check+update at posedge t=95
    dma_addr = 8'b10000000;
    dma_req = 1'b1;
    pmp_hi = 8'b01000000;
    pmp_lo = 8'b00000001;
    policy_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 11: inputs at t=102, check+update at posedge t=105
    dma_addr = 8'b10000000;
    dma_req = 1'b1;
    pmp_hi = 8'b00000000;
    pmp_lo = 8'b00000001;
    policy_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 12: inputs at t=112, check+update at posedge t=115
    dma_addr = 8'b10000000;
    dma_req = 1'b1;
    pmp_hi = 8'b01100000;
    pmp_lo = 8'b00000001;
    policy_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 13: inputs at t=122, check+update at posedge t=125
    dma_addr = 8'b10000000;
    dma_req = 1'b1;
    pmp_hi = 8'b01100000;
    pmp_lo = 8'b00000001;
    policy_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 14: inputs at t=132, check+update at posedge t=135
    dma_addr = 8'b10000000;
    dma_req = 1'b1;
    pmp_hi = 8'b00000000;
    pmp_lo = 8'b00000001;
    policy_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 15: inputs at t=142, check+update at posedge t=145
    dma_addr = 8'b10000000;
    dma_req = 1'b1;
    pmp_hi = 8'b01100000;
    pmp_lo = 8'b00000001;
    policy_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 16: inputs at t=152, check+update at posedge t=155
    dma_addr = 8'b10000000;
    dma_req = 1'b1;
    pmp_hi = 8'b01000000;
    pmp_lo = 8'b00000001;
    policy_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 17: inputs at t=162, check+update at posedge t=165
    dma_addr = 8'b10000000;
    dma_req = 1'b1;
    pmp_hi = 8'b01000000;
    pmp_lo = 8'b00000001;
    policy_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 18: inputs at t=172, check+update at posedge t=175
    dma_addr = 8'b10000000;
    dma_req = 1'b1;
    pmp_hi = 8'b00000000;
    pmp_lo = 8'b00000001;
    policy_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 19: inputs at t=182, check+update at posedge t=185
    dma_addr = 8'b10000000;
    dma_req = 1'b1;
    pmp_hi = 8'b00000000;
    pmp_lo = 8'b00000001;
    policy_en = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 20: inputs at t=192, check+update at posedge t=195
    dma_addr = 8'b10000000;
    dma_req = 1'b0;
    pmp_hi = 8'b01000000;
    pmp_lo = 8'b10000001;
    policy_en = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2 $finish;
  end
endmodule