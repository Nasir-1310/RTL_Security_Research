module topmodule (
    input wire clk,
    input wire rst_n,
    input wire [31:0] key_in,
    input wire slot_load,
    input wire wi_slot,
    
    output reg [31:0] slot_rdata,
    output reg slot_valid,
    output reg idle
);

    // Internal registers
    reg [31:0] slot_q;
    reg service_active;

    // FSM states
    localparam IDLE = 2'b00;
    localparam LOADED = 2'b01;
    localparam PHASE_1 = 2'b10;
    reg [1:0] state, next_state;

    // State transition logic
    always @(posedge clk or negedge rst_n)
    begin
        if (!rst_n)
            state <= IDLE;
        else
            state <= next_state;
    end

    // Next state and output logic
    always @(*)
    begin
        // Default assignments
        next_state = state;
        slot_rdata = slot_q;
        idle = 1'b1;
        slot_valid = 1'b0;
        service_active = 1'b0;

        case (state)
            IDLE:
            begin
                idle = 1'b1;
                if (slot_load)
                begin
                    next_state = LOADED;
                    slot_q = key_in;
                    slot_valid = 1'b1;
                    idle = 1'b0;
                end
            end

            LOADED:
            begin
                slot_q = key_in;
                slot_valid = 1'b1;
                idle = 1'b0;
                if (wi_slot && !service_active)
                begin
                    next_state = PHASE_1;
                    service_active = 1'b1;
                end
            end

            PHASE_1:
            begin
                slot_q = 32'b0;
                slot_valid = 1'b0;
                idle = 1'b1;
                next_state = IDLE;
            end

            default:
                next_state = IDLE;
        endcase
    end

endmodule
