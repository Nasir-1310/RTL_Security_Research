`timescale 1ns/1ps
module replay_tb;
  reg clk;
  reg rst_n;
  reg ren;
  reg wen;
  reg [1:0] fab_id;
  reg exec_en;
  reg txn_type;
  reg [7:0] wdata;
  sec_prop h(.clk(clk), .rst_n(rst_n), .ren(ren), .wen(wen), .fab_id(fab_id), .exec_en(exec_en), .txn_type(txn_type), .wdata(wdata));
  initial begin
    clk = 1'b0;
    #2;  // step 1: inputs at t=2, check+update at posedge t=5
    exec_en = 1'b1;
    fab_id = 2'b00;
    ren = 1'b0;
    rst_n = 1'b0;
    txn_type = 1'b0;
    wdata = 8'b00000000;
    wen = 1'b0;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 2: inputs at t=12, check+update at posedge t=15
    exec_en = 1'b1;
    fab_id = 2'b10;
    ren = 1'b0;
    rst_n = 1'b1;
    txn_type = 1'b0;
    wdata = 8'b01100001;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 3: inputs at t=22, check+update at posedge t=25
    exec_en = 1'b1;
    fab_id = 2'b10;
    ren = 1'b0;
    rst_n = 1'b1;
    txn_type = 1'b0;
    wdata = 8'b00001110;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 4: inputs at t=32, check+update at posedge t=35
    exec_en = 1'b1;
    fab_id = 2'b10;
    ren = 1'b0;
    rst_n = 1'b1;
    txn_type = 1'b0;
    wdata = 8'b01110000;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 5: inputs at t=42, check+update at posedge t=45
    exec_en = 1'b1;
    fab_id = 2'b10;
    ren = 1'b0;
    rst_n = 1'b1;
    txn_type = 1'b0;
    wdata = 8'b10000010;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 6: inputs at t=52, check+update at posedge t=55
    exec_en = 1'b1;
    fab_id = 2'b10;
    ren = 1'b0;
    rst_n = 1'b1;
    txn_type = 1'b0;
    wdata = 8'b00111100;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 7: inputs at t=62, check+update at posedge t=65
    exec_en = 1'b1;
    fab_id = 2'b10;
    ren = 1'b0;
    rst_n = 1'b1;
    txn_type = 1'b0;
    wdata = 8'b11000010;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 8: inputs at t=72, check+update at posedge t=75
    exec_en = 1'b1;
    fab_id = 2'b11;
    ren = 1'b0;
    rst_n = 1'b1;
    txn_type = 1'b0;
    wdata = 8'b00000000;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 9: inputs at t=82, check+update at posedge t=85
    exec_en = 1'b1;
    fab_id = 2'b10;
    ren = 1'b0;
    rst_n = 1'b1;
    txn_type = 1'b0;
    wdata = 8'b00100101;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 10: inputs at t=92, check+update at posedge t=95
    exec_en = 1'b1;
    fab_id = 2'b10;
    ren = 1'b0;
    rst_n = 1'b1;
    txn_type = 1'b0;
    wdata = 8'b11011010;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 11: inputs at t=102, check+update at posedge t=105
    exec_en = 1'b1;
    fab_id = 2'b10;
    ren = 1'b0;
    rst_n = 1'b1;
    txn_type = 1'b0;
    wdata = 8'b00100101;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 12: inputs at t=112, check+update at posedge t=115
    exec_en = 1'b1;
    fab_id = 2'b10;
    ren = 1'b0;
    rst_n = 1'b1;
    txn_type = 1'b0;
    wdata = 8'b11011010;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 13: inputs at t=122, check+update at posedge t=125
    exec_en = 1'b1;
    fab_id = 2'b11;
    ren = 1'b0;
    rst_n = 1'b1;
    txn_type = 1'b0;
    wdata = 8'b00000000;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 14: inputs at t=132, check+update at posedge t=135
    exec_en = 1'b1;
    fab_id = 2'b10;
    ren = 1'b0;
    rst_n = 1'b1;
    txn_type = 1'b0;
    wdata = 8'b00100001;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 15: inputs at t=142, check+update at posedge t=145
    exec_en = 1'b1;
    fab_id = 2'b10;
    ren = 1'b0;
    rst_n = 1'b1;
    txn_type = 1'b0;
    wdata = 8'b11010110;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 16: inputs at t=152, check+update at posedge t=155
    exec_en = 1'b1;
    fab_id = 2'b10;
    ren = 1'b0;
    rst_n = 1'b1;
    txn_type = 1'b0;
    wdata = 8'b00001000;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 17: inputs at t=162, check+update at posedge t=165
    exec_en = 1'b1;
    fab_id = 2'b10;
    ren = 1'b0;
    rst_n = 1'b1;
    txn_type = 1'b0;
    wdata = 8'b11110011;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 18: inputs at t=172, check+update at posedge t=175
    exec_en = 1'b1;
    fab_id = 2'b10;
    ren = 1'b0;
    rst_n = 1'b1;
    txn_type = 1'b0;
    wdata = 8'b00000000;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 19: inputs at t=182, check+update at posedge t=185
    exec_en = 1'b1;
    fab_id = 2'b10;
    ren = 1'b0;
    rst_n = 1'b1;
    txn_type = 1'b0;
    wdata = 8'b11111010;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2;  // step 20: inputs at t=192, check+update at posedge t=195
    exec_en = 1'b1;
    fab_id = 2'b10;
    ren = 1'b0;
    rst_n = 1'b1;
    txn_type = 1'b0;
    wdata = 8'b00000000;
    wen = 1'b1;
    #3 clk = 1'b1;
    #5 clk = 1'b0;
    #2 $finish;
  end
endmodule