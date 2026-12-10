module topmodule (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        write_en,
    input  wire [31:0] wdata,
    input  wire        lock_req,
    input  wire        jtag_enable,
    output wire [31:0] rdata,
    output wire        lock_status,
    output wire        debug_mode
);

  reg [31:0] boot_vector;
  reg        lock_bit;

  // Asynchronous reset and synchronous write on rising edge of clock
  always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      boot_vector <= 32'b0;
      lock_bit    <= 1'b0;
    end else if (write_en && !lock_bit) begin
      boot_vector <= wdata;
    end else if (lock_req) begin
      lock_bit <= 1'b1;
    end
  end

  // Assign outputs
  assign rdata      = boot_vector;
  assign lock_status= lock_bit;
  assign debug_mode = jtag_enable;

endmodule
