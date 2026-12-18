module topmodule (
    input clk,
    input rst_n,
    input start,
    input [63:0] absorb_data,
    input process,
    input done,
    output reg [63:0] hash_out,
    output reg squeeze_valid,
    output reg idle
);

    // Internal state register (64-bit sponge state)
    reg [63:0] state;
    reg active;

    // Initial value
    initial begin
        state = 64'b0;
        active = 0;
        hash_out = 64'b0;
        squeeze_valid = 0;
        idle = 1;
    end

    // Synchronous logic for state and control
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= 64'b0;
            active <= 0;
            hash_out <= 64'b0;
            squeeze_valid <= 0;
            idle <= 1;
        end else begin
            // Check for Start condition
            if (start && !active) begin
                active <= 1;
                idle <= 0;
            end
            // Check for Done condition
            else if (done) begin
                state <= 64'b0;
                active <= 0;
                hash_out <= 64'b0;
                squeeze_valid <= 0;
                idle <= 1;
            end
            // Check for Process condition
            else if (active && process) begin
                // State update: XOR with absorb_data
                state <= state ^ absorb_data;
                // Output update: XOR state with absorb_data
                hash_out <= state ^ absorb_data;
                // Squeeze valid pulse
                squeeze_valid <= 1;
            end
            // Default behavior (hold or reset flags)
            else begin
                squeeze_valid <= 0;
                // idle remains as set by start/done logic
            end
        end
    end

endmodule
