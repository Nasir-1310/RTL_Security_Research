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

    // State definitions
    localparam IDLE = 2'b00;
    localparam PHASE_1 = 2'b01;
    localparam PHASE_2 = 2'b10;

    reg [1:0] state, next_state;
    reg [31:0] acc_q;

    // State register
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= IDLE;
        end else begin
            state <= next_state;
        end
    end

    // Next state logic and datapath
    always @(*) begin
        next_state = state;
        idle = 1'b1;
        acc_rdata = acc_q;

        case (state)
            IDLE:
                begin
                    if (wi_acc)
                        next_state = PHASE_1;
                    else if (mac_en)
                        acc_q = op_a ^ op_b;
                end

            PHASE_1:
                begin
                    next_state = PHASE_2;
                end

            PHASE_2:
                begin
                    acc_q = 32'b0;
                    next_state = IDLE;
                end

            default:
                next_state = IDLE;
        endcase
    end

endmodule
