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

    reg [63:0] state;
    reg active;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            hash_out <= 64'h0;
            squeeze_valid <= 1'b0;
            idle <= 1'b1;
            active <= 1'b0;
            state <= 64'h0;
        end else begin
            // Reset state on done
            if (done) begin
                hash_out <= 64'h0;
                squeeze_valid <= 1'b0;
                idle <= 1'b1;
                active <= 1'b0;
                state <= 64'h0;
            end else begin
                // Start logic
                if (start && idle) begin
                    idle <= 1'b0;
                    active <= 1'b1;
                end

                // Process logic
                if (process && active) begin
                    state <= state ^ absorb_data;
                    hash_out <= state ^ absorb_data;
                    squeeze_valid <= 1'b1;
                end else begin
                    squeeze_valid <= 1'b0;
                end

                // Keep idle low during active
                if (active) begin
                    idle <= 1'b0;
                end
            end
        end
    end
endmodule
