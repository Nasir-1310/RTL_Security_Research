module topmodule (
    input logic clk,
    input logic rst_n,
    input logic [31:0] block_in,
    input logic block_start,
    output logic [31:0] ghash_rdata,
    output logic block_done,
    output logic idle
);

    // Internal state register for GHASH accumulator
    logic [31:0] ghash_q;

    // FSM State
    logic [1:0] state;
    parameter IDLE = 2'b00;
    parameter PROCESSING = 2'b01;

    // State Register (Synchronous)
    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= IDLE;
        end else begin
            case (state)
                IDLE:
                    if (block_start)
                        state <= PROCESSING;
                    else
                        state <= IDLE;
                PROCESSING:
                    state <= IDLE;
                default:
                    state <= IDLE;
            endcase
        end
    end

    // Output Logic (Combinational)
    // Reset truth table: rst_n=0 -> ghash_rdata=0, block_done=0, idle=1
    // Idle state: idle=1, block_done=0
    // Processing state: idle=0, block_done=1 (one cycle)
    // ghash_rdata follows ghash_q

    assign ghash_rdata = (rst_n) ? ghash_q : 32'b0;
    assign block_done = (state == PROCESSING);
    assign idle = (state == IDLE);

    // State Register for GHASH Accumulator (Synchronous with clock)
    // Updates only when transitioning from IDLE to PROCESSING (effectively on block_start)
    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            ghash_q <= 32'b0;
        end else if (state == PROCESSING) begin
            // Perform XOR accumulation when processing this block
            ghash_q <= ghash_q ^ block_in;
        end
    end

endmodule
