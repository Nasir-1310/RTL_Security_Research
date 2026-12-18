module topmodule (
    input clk,
    input rst_n,
    input key_we,
    input [31:0] key_wdata,
    input wipe_en,
    input [31:0] wipe_val,
    input [31:0] msg_wdata,
    input start,
    output reg [31:0] digest,
    output reg done,
    output idle
);

    // Internal state registers
    reg [31:0] secret_key;
    reg [1:0] state;
    parameter IDLE = 2'b00,
                BUSY = 2'b01,
                WAIT = 2'b10;

    // State machine definition
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            digest <= 32'h0;
            done   <= 1'b0;
            state  <= IDLE;
        end else begin
            case (state)
                IDLE: begin
                    if (key_we) begin
                        secret_key <= key_wdata;
                    end
                    if (wipe_en) begin
                        secret_key <= wipe_val;
                        digest <= wipe_val;
                        state <= IDLE;
                    end
                    if (start) begin
                        state <= BUSY;
                    end
                end
                BUSY: begin
                    digest <= secret_key ^ msg_wdata;
                    done   <= 1'b1;
                    state <= WAIT;
                end
                WAIT: begin
                    digest <= 32'h0;
                    done   <= 1'b0;
                    state <= IDLE;
                end
            endcase
        end
    end

    // Combinational idle output
    assign idle = (state == IDLE) && !done;

endmodule
