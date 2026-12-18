module topmodule (
    input wire clk,
    input wire rst_n,
    input wire [7:0] addr,
    input wire [31:0] rom_data_in,
    input wire [31:0] sram_data_in,
    input wire patch_en,
    input wire [7:0] patch_addr,
    output reg [31:0] data_out
);

always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        data_out <= 32'b0; // Reset data_out to 0 on active-low reset
    end else begin
        // Control logic to select between ROM and Patch SRAM data
        if (patch_en) begin
            data_out <= sram_data_in; // Assign Patch SRAM data if patch enable is active
        end else begin
            data_out <= rom_data_in; // Assign ROM data otherwise
        end
    end
end

endmodule
