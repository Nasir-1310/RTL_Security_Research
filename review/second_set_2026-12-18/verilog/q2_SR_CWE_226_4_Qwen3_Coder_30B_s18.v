module topmodule (
    input clk,
    input rst_n,
    input start,
    input [63:0] absorb_data,
    input process,
    input done,
    output [63:0] hash_out,
    output squeeze_valid,
    output idle
);

    reg [63:0] state;
    reg active;
    reg [63:0] hash_out_reg;
    reg squeeze_valid_reg;
    reg idle_reg;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= 0;
            active <= 0;
            hash_out_reg <= 0;
            squeeze_valid_reg <= 0;
            idle_reg <= 1;
        end else begin
            // Reset logic
            if (done) begin
                state <= 0;
                active <= 0;
                hash_out_reg <= 0;
                squeeze_valid_reg <= 0;
                idle_reg <= 1;
            end else begin
                // Start logic
                if (start && idle_reg) begin
                    active <= 1;
                    idle_reg <= 0;
                end

                // Process logic
                if (active && process) begin
                    state <= state ^ absorb_data;
                    hash_out_reg <= state ^ absorb_data;
                    squeeze_valid_reg <= 1;
                end else if (active && !process) begin
                    squeeze_valid_reg <= 0;
                end
            end
        end
    end

    assign hash_out = hash_out_reg;
    assign squeeze_valid = squeeze_valid_reg;
    assign idle = idle_reg;

endmodule
