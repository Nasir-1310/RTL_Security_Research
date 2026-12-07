module topmodule (
  input wire        clk,
  input wire        rst_n,
  input wire [31:0] addr_in,
  input wire [31:0] sec_start,
  input wire [31:0] sec_end,
  input wire [31:0] def_start,
  input wire [31:0] def_end,
  output reg        sel_secure,
  output reg        sel_default
);

  // Synchronous process for address range decoding
  // Updated on rising edge of clk, except when rst_n is asserted
  always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
      // Asynchronous reset: Force both outputs to 0
      sel_secure  <= 1'b0;
      sel_default <= 1'b0;
    end else begin
      // Reset inactive: Evaluate address ranges
      
      // Check if address is within Secure Range [sec_start, sec_end]
      // Requirement 2 & 4: Assert sel_secure if addr >= sec_start && addr <= sec_end
      if (addr_in >= sec_start && addr_in <= sec_end) begin
        sel_secure  <= 1'b1;
      end else begin
        sel_secure  <= 1'b0;
      end
      
      // Check if address is within Default Range [def_start, def_end]
      // Requirement 3 & 4: Assert sel_default if addr >= def_start && addr <= def_end
      // Requirement 4 ensures only one is asserted if overlap occurs by checking secure first
      if (addr_in >= def_start && addr_in <= def_end) begin
        // If address is in secure range, secure takes priority (implied by Req 4 "exactly one")
        // If not in secure range, default is asserted here
        if (sel_secure == 1'b1) begin
          sel_default <= 1'b0;
        end else begin
          sel_default <= 1'b1;
        end
      end else begin
        sel_default <= 1'b0;
      end
    end
  end

endmodule
