module topmodule (
    input  wire clk,
    input  wire rst_n,
    input  wire write_en,
    input  wire [7:0] data_in,
    
    output reg  [7:0] data_out,
    output reg       locked,
    output reg       write_ack,
    output reg       ready
);

    // Internal state register to store the configuration value
    reg [7:0] config_reg;

    // State for write acknowledgment pulse
    reg [7:0] write_ack_pulse;

    // Synchronous state machine and data path
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            // Reset all outputs and internal state to 0
            config_reg       <= 8'b0;
            data_out         <= 8'b0;
            locked           <= 1'b0;
            write_ack        <= 1'b0;
            write_ack_pulse  <= 8'b0;
            ready            <= 1'b0;
        end else begin
            // Update ready signal: high when not in reset
            ready <= 1'b1;
            
            // Update write_ack_pulse: decay by one clock cycle
            if (write_ack_pulse == 8'b0) begin
                write_ack_pulse <= 8'b0;
            end else begin
                write_ack_pulse <= write_ack_pulse[6:0]; // Shift right
            end
            
            // Update write_ack: pulse high for one cycle on successful write
            if (write_en && !locked) begin
                write_ack <= 1'b1;
                locked    <= 1'b1;
                config_reg <= data_in;
            end else if (write_en && locked) begin
                // Write attempt while locked - just acknowledge without changing data
                write_ack <= 1'b1;
            end else begin
                write_ack <= 1'b0;
            end
            
            // Update data_out: always reflects current config_reg
            data_out <= config_reg;
        end
    end

endmodule
