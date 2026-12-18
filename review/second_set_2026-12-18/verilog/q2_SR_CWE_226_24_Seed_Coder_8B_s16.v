module topmodule (
    input wire clk,
    input wire rst_n,
    input wire [31:0] op_a,
    input wire [31:0] op_b,
    input wire mac_en,
    input wire wi_acc,
    
    output reg [31:0] acc_rdata,
    output reg idle
);

    // Internal registers
    reg [31:0] acc_q;
    reg [1:0] state;
    
    localparam IDLE = 2'b00;
    localparam PHASE_1 = 2'b01;
    localparam PHASE_2 = 2'b10;

    // State machine and logic
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            acc_q <= 32'b0;
            state <= IDLE;
            idle <= 1'b1;
        end else begin
            case (state)
                IDLE:
                    if (mac_en)
                        acc_q <= op_a ^ op_b;
                    else if (wi_acc)
                        state <= PHASE_1;

                PHASE_1:
                    state <= PHASE_2;

                PHASE_2:
                    acc_q <= 32'b0;
            endcase

            // Update idle and state
            case (state)
                IDLE: idle <= 1'b1;
                PHASE_1: idle <= 1'b0;
                PHASE_2: begin
                    idle <= 1'b1;
                    state <= IDLE;
                end
            endcase
        end
    end

    // Output assignment
    always @(*) begin
        acc_rdata = acc_q;
    end

endmodule
