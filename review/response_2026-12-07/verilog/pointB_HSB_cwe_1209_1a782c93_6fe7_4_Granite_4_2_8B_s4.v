module topmodule (
  input  wire clk,
  input  wire rst_n,
  input  wire enable,
  input  wire reg_write,
  input  wire [7:0] reg_data,
  input  wire [7:0] current_temp,
  output reg     throttle,
  output reg    [7:0] config_read
);

  // Internal configuration register
  reg [7:0] cfg_reg;

  // Asynchronous active-low reset
  always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      cfg_reg <= 8'd0;
      throttle <= 1'b0;
    end else begin
      // Register write on rising edge when reg_write is high
      if (reg_write) begin
        cfg_reg <= reg_data;
      end
      
      // Compute throttle on every clock cycle when enabled
      if (enable) begin
        // Extract threshold from bits [6:0] (bit 6 is MSB of threshold, bit 0 is LSB)
        // current_temp is compared strictly greater than threshold
        // Note: Both are 8-bit values; threshold uses bits [6:0] of cfg_reg
        // Bit [7] of cfg_reg is reserved (DEBUG_FORCE_OFF) and not used in comparison
        if (current_temp > {1'd0, cfg_reg[6:0]}) begin
          throttle <= 1'b1;
        end else begin
          throttle <= 1'b0;
        end
      end else begin
        throttle <= 1'b0;
      end
    end
  end

  // Continuous readback
  assign config_read = cfg_reg;

  endmodule
