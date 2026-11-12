`timescale 1ns/1ps
module replay_tb;
  reg clk;
  reg rst_n;
  reg save_req;
  reg [31:0] context_data;
  sec_prop h(.clk(clk), .rst_n(rst_n), .save_req(save_req), .context_data(context_data));
  initial begin
    clk = 1'b0;
    #2;  // step 1: inputs at t=2, check+update at posedge t=5
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b0;
    save_req = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 2: inputs at t=12, check+update at posedge t=15
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    save_req = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 3: inputs at t=22, check+update at posedge t=25
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    save_req = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 4: inputs at t=32, check+update at posedge t=35
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    save_req = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 5: inputs at t=42, check+update at posedge t=45
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    save_req = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 6: inputs at t=52, check+update at posedge t=55
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    save_req = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 7: inputs at t=62, check+update at posedge t=65
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    save_req = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 8: inputs at t=72, check+update at posedge t=75
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    save_req = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 9: inputs at t=82, check+update at posedge t=85
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    save_req = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 10: inputs at t=92, check+update at posedge t=95
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    save_req = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 11: inputs at t=102, check+update at posedge t=105
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    save_req = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 12: inputs at t=112, check+update at posedge t=115
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    save_req = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 13: inputs at t=122, check+update at posedge t=125
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    save_req = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 14: inputs at t=132, check+update at posedge t=135
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    save_req = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 15: inputs at t=142, check+update at posedge t=145
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    save_req = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 16: inputs at t=152, check+update at posedge t=155
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    save_req = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 17: inputs at t=162, check+update at posedge t=165
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    save_req = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 18: inputs at t=172, check+update at posedge t=175
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    save_req = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 19: inputs at t=182, check+update at posedge t=185
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    save_req = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 20: inputs at t=192, check+update at posedge t=195
    context_data = 32'b00000000000000000000000000000000;
    rst_n = 1'b1;
    save_req = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2 $finish;
  end
endmodule