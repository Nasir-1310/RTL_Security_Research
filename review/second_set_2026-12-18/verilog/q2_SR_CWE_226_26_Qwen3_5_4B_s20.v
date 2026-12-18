module topmodule (
    input clk,
    input rst_n,
    input block_in,
    input block_start,
    output ghash_rdata,
    output block_done,
    output idle
);
    parameter IDLE = 2'b00;
    parameter PROCESSING = 2'b01;

    reg [1:0] state;
    reg [31:0] ghash_q;

    // Internal FSM Logic
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= IDLE;
        end else begin
            case (state)
                IDLE:
                    if (block_start) begin
                        state <= PROCESSING;
                    end
                PROCESSING:
                    if (block_done) begin
                        state <= IDLE;
                    end
                default:
                    state <= state;
            endcase
        end
    end

    // Data Path: Update GHash on transition to PROCESSING
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            ghash_q <= 32'd0;
        end else begin
            if (state == PROCESSING) begin
                ghash_q <= ghash_q ^ block_in;
            end
        end
    end

    // Output Logic
    assign ghash_rdata = ghash_q;
    
    assign block_done = (state == PROCESSING) ? 1'b1 : 1'b0;
    
    assign idle = (state == IDLE) ? 1'b1 : 1'b0;

endmodule
