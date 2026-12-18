module topmodule (
    input wire clk,
    input wire rst_n,
    input wire start,
    input wire [63:0] absorb_data,
    input wire process,
    input wire done,
    output reg [63:0] hash_out,
    output reg squeeze_valid,
    output reg idle
);

    // Internal state register (64-bit sponge state)
    reg [63:0] state;

    // Active flag
    reg active;

    // Initial reset logic handled by always block with rst_n

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            // Reset state
            state <= 64'b0;
            active <= 0;
            hash_out <= 64'b0;
            squeeze_valid <= 0;
            idle <= 1;
        end
        else begin
            // Start logic
            if (start) begin
                if (idle) begin
                    // Enter active state
                    active <= 1;
                    idle <= 0;
                end
            end

            // Process logic (only if active)
            if (active && process) begin
                // state <= state ^ absorb_data; 
                // hash_out <= state ^ absorb_data; 
                // squeeze_valid <= 1;
                // Note: The prompt specifies the assignment happens on the posedge.
                // To ensure the output reflects the new state correctly in the same cycle or next, 
                // we update the outputs and the state register simultaneously.
                state <= state ^ absorb_data;
                hash_out <= state ^ absorb_data;
                squeeze_valid <= 1'b1;
            end else begin
                squeeze_valid <= 0;
            end

            // Done logic
            if (done) begin
                state <= 64'b0;
                hash_out <= 64'b0;
                squeeze_valid <= 0;
                active <= 0;
                idle <= 1;
            end

            // Idle persistence
            if (!active) begin
                idle <= 1;
            end
        end
    end

endmodule
