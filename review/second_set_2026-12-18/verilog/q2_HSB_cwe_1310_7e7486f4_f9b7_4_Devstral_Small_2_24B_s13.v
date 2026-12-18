module topmodule (
    input clk,
    input rst_n,
    input [7:0] addr,
    input [31:0] rom_data_in,
    input [31:0] sram_data_in,
    input patch_en,
    input [7:0] patch_addr,
    output reg [31:0] data_out
);
    // Internal register to hold the data
    reg [31:0] reg_data_out;

    // Always block for clocked operation
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            // Asynchronous reset: set data_out to 0
            reg_data_out <= 32'h0;
        end
        else begin
            // On rising edge of clk, select between ROM and SRAM data based on patch_en
            if (patch_en) begin
                // If patch is enabled, use SRAM data
                reg_data_out <= sram_data_in;
            end
            else begin
                // Otherwise, use ROM data
                reg_data_out <= rom_data_in;
            end
        end
    end

    // Assign the registered data to the output
    assign data_out = reg_data_out;

endmodule
