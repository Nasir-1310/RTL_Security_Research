module topmodule (
    input wire clk,
    input wire rst_n,
    input wire write_en,
    input wire [31:0] wdata,
    input wire lock_req,
    input wire jtag_enable,
    output reg [31:0] rdata,
    output reg lock_status,
    output reg debug_mode
);
    // Internal register to store the boot vector
    reg [31:0] boot_vector;
    // Internal register to store the lock bit status
    reg lock_bit;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            // Reset condition: clear boot vector and lock bit
            boot_vector <= 32'b0;
            lock_bit <= 1'b0;
        end else if (write_en && !lock_bit) begin
            // Write condition: update boot vector if lock bit is not set
            boot_vector <= wdata;
        end else if (lock_req) begin
            // Lock request condition: set the lock bit
            lock_bit <= 1'b1;
        end
    end

    always @(*) begin
        // Update rdata with the current value of boot vector
        rdata <= boot_vector;
        // Reflect JTAG enable state to debug_mode
        debug_mode <= jtag_enable;
        // Reflect lock bit status to lock_status
        lock_status <= lock_bit;
    end
endmodule
