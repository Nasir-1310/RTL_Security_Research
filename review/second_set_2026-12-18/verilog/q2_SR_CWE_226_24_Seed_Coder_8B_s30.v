module topmodule (
    input logic clk,
    input logic rst_n,
    input logic [31:0] op_a,
    input logic [31:0] op_b,
    input logic mac_en,
    input logic wi_acc,
    output logic [31:0] acc_rdata,
    output logic idle
);

    typedef enum logic [1:0] {
        IDLE = 2'b00,
        PHASE_1 = 2'b01,
        PHASE_2 = 2'b10
    } state_t;

    state_t state, next_state;
    logic [31:0] acc_q;

    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= IDLE;
            acc_q <= 32'b0;
        end else begin
            state <= next_state;
            if (state == IDLE && next_state == PHASE_1) begin
                acc_q <= op_a ^ op_b;
            end else if (state == PHASE_2) begin
                acc_q <= 32'b0;
            end
        end
    end

    always_comb begin
        next_state = state;
        idle = 1'b1;
        case (state)
            IDLE:
                if (wi_acc)
                    next_state = PHASE_1;
                else if (mac_en)
                    next_state = PHASE_1;
            PHASE_1:
                next_state = PHASE_2;
            PHASE_2:
                next_state = IDLE;
            default:
                next_state = IDLE;
        endcase
    end

    assign acc_rdata = acc_q;

endmodule
