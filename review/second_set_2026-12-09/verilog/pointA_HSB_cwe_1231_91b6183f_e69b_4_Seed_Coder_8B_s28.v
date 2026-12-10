module topmodule (
  input wire clk,
  input wire rst_n,
  input wire write_en,
  input wire [31:0] wdata,
  input wire lock_req,
  input wire jtag_enable,
  output reg [31:0] rdata,
  output reg lock_status,
  output wire debug_mode
);

  // Internal signals
  reg [31:0] boot_vector;
  reg lock_bit;

  // Debug mode output
  assign debug_mode = jtag_enable;

  // Main process
  always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      // Asynchronous reset
      boot_vector <= 32'b0;
      lock_bit <= 1'b0;
    end else if (write_en && !lock_bit) begin
      // Update boot vector on write enable and not locked
      boot_vector <= wdata;
    end else if (lock_req) begin
      // Set lock bit on lock request
      lock_bit <= 1'b1;
    end
  end

  // Output assignments
  always @(*) begin
    rdata = boot_vector;
    lock_status = lock_bit;
  end

endmodule
