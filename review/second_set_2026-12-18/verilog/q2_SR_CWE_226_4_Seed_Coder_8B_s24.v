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

    reg [63:0] state;
    reg active;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= 64'b0;
            hash_out <= 64'b0;
            squeeze_valid <= 1'b0;
            idle <= 1'b1;
            active <= 1'b0;
        end else begin
            if (done) begin
                state <= 64'b0;
                hash_out <= 64'b0;
                squeeze_valid <= 1'b0;
                idle <= 1'b1;
                active <= 1'b0;
            end else if (active) begin
                if (process) begin
                    state <= state ^ absorb_data;
                    hash_out <= state ^ absorb_data;
                    squeeze_valid <= 1'b1;
                end else begin
                    squeeze_valid <= 1'b0;
                end
            end else if (start) begin
                idle <= 1'b0;
                active <= 1'b1;
            end else begin
                squeeze_valid <= 1'b0;
                hash_out <= 64'b0;
            end
        end
    end

endmodule
