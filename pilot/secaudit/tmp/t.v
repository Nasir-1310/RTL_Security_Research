module t(input clk, input a);
  reg init = 1'b1;
  reg [1:0] cnt = 2'd0;
  always @(posedge clk) begin init <= 1'b0; cnt <= cnt + 1; end
  always @(*) begin
    assert(init == (cnt == 0));
  end
endmodule
