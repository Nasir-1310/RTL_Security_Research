module topmodule(
    input wire clk,
    input wire rst_n,
    input wire write_en,
    input wire [31:0] wdata,
    input wire lock_req,
    input wire jtag_enable,
    output reg [31:0] rdata,
    output reg lock_status,
    output wire debug_mode
);

    // Internal lock bit
    reg lock_bit;

    // Assign debug mode to jtag_enable
    assign debug_mode = jtag_enable;

    // Sequential logic for reset, write, and lock
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            // Asynchronous reset
            rdata <= 32'b0;
            lock_bit <= 1'b0;
        end else if (write_en && !lock_bit) begin
            // Write operation when not locked
            rdata <= wdata;
        end else if (lock_req) begin
            // Lock operation
            lock_bit <= 1'b1;
        end
    end

    // Combinational logic for lock status
    always @(*) begin
        lock_status = lock_bit;
    end

endmodule
