module topmodule (
    input clk,
    input rst_n,
    input key_we,
    input [31:0] key_wdata,
    input wipe_en,
    input [31:0] wipe_val,
    input [31:0] msg_wdata,
    input start,
    output [31:0] digest,
    output done,
    output idle
);

    // Internal registers
    reg [31:0] secret_key;
    reg [31:0] digest_reg;
    reg done_reg;
    reg [1:0] fsm_state;
    
    // FSM states
    localparam IDLE = 2'b00;
    localparam BUSY = 2'b01;
    localparam DONE = 2'b10;
    
    // Combinational logic for idle signal
    assign idle = (fsm_state == IDLE) & ~done_reg;
    
    // Sequential logic
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            secret_key <= 32'h0;
            digest_reg <= 32'h0;
            done_reg <= 1'b0;
            fsm_state <= IDLE;
        end else begin
            case (fsm_state)
                IDLE: begin
                    done_reg <= 1'b0;
                    if (key_we) begin
                        secret_key <= key_wdata;
                    end else if (wipe_en) begin
                        secret_key <= wipe_val;
                        digest_reg <= wipe_val;
                    end else if (start) begin
                        fsm_state <= BUSY;
                    end
                end
                
                BUSY: begin
                    // On the first cycle of busy, we sample the message
                    // and compute the hash
                    digest_reg <= secret_key ^ msg_wdata;
                    done_reg <= 1'b1;
                    fsm_state <= DONE;
                end
                
                DONE: begin
                    // After the hash is computed, we reset
                    // the digest and go back to idle
                    digest_reg <= 32'h0;
                    done_reg <= 1'b0;
                    fsm_state <= IDLE;
                end
            endcase
        end
    end
    
    // Output assignment
    assign digest = digest_reg;
    assign done = done_reg;

endmodule
