module topmodule (
    input wire clk,
    input wire rst_n,
    input wire [7:0] trace_in,
    input wire trace_capture,
    input wire pkt_complete,
    output reg [7:0] trace_rdata,
    output reg trace_valid
);

    // FSM states
    localparam IDLE = 2'b00;
    localparam CAPTURED = 2'b01;
    localparam PHASE_1 = 2'b10;

    reg [1:0] state, next_state;
    reg service_active;

    // State transition logic
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= IDLE;
        end else begin
            state <= next_state;
        end
    end

    // Next state logic and output logic
    always @(*) begin
        next_state = state;
        trace_valid = 1'b0;
        service_active = 1'b0;

        case (state)
            IDLE:
                begin
                    if (trace_capture) begin
                        next_state = CAPTURED;
                    end
                end

            CAPTURED:
                begin
                    trace_rdata = trace_in;
                    trace_valid = 1'b1;
                    service_active = 1'b1;
                    if (pkt_complete) begin
                        next_state = PHASE_1;
                    end
                end

            PHASE_1:
                begin
                    next_state = IDLE;
                end

            default:
                begin
                    next_state = IDLE;
                end
        endcase
    end

endmodule
