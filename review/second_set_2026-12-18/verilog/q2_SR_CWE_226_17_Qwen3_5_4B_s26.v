module topmodule (
    input wire clk,
    input wire rst_n,
    input wire [7:0] trace_in,
    input wire trace_capture,
    input wire pkt_complete,
    output wire [7:0] trace_rdata,
    output wire trace_valid
);

    // Internal state register for FSM
    reg [1:0] state;
    
    // Internal register for stored data
    reg [7:0] trace_reg;

    // State definitions
    localparam IDLE = 2'b00;
    localparam CAPTURED = 2'b01;
    localparam PHASE_1 = 2'b10;

    // State register: Next state logic
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= IDLE;
        end else begin
            case (state)
                IDLE: 
                    if (trace_capture) state <= CAPTURED;
                    else if (pkt_complete) state <= PHASE_1;
                    else state <= IDLE;
                
                CAPTURED: 
                    if (trace_capture) state <= PHASE_1;
                    else if (pkt_complete) state <= CAPTURED; // Stay in capture if triggered early
                    else state <= CAPTURED;
                
                PHASE_1: 
                    state <= IDLE; // Transition to idle after completion
            endcase
        end
    end

    // Data register: Captured data logic
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            trace_reg <= 8'b0;
        end else begin
            case (state)
                IDLE: trace_reg <= trace_in; // Always ready to capture new data
                CAPTURED: trace_reg <= trace_in; // Capture new data
                PHASE_1: trace_reg <= trace_in; // Hold data during completion service
            endcase
        end
    end

    // Output logic: Valid and Data
    assign trace_rdata = trace_reg;
    assign trace_valid = (state == CAPTURED);

endmodule
