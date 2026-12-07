module topmodule (
    input wire clk,
    input wire rst_n,
    input wire wen,
    input wire [7:0] addr,
    input wire [7:0] wdata,
    input wire policy_en,
    output reg [0:0] bist_en,
    output reg [0:0] rdata
);

    // Internal register to store the bist_en value
    reg [0:0] bist_en_reg;

    always @ (posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            bist_en_reg <= 1'b0;
            rdata <= 1'b0;
        end else begin
            if (wen && addr == 8'h00 && policy_en) begin
                bist_en_reg <= wdata[0]; // Update the register with the write data
                rdata <= wdata[0]; // Set rdata to wdata if address matches 8'h00
            end else begin
                bist_en_reg <= bist_en_reg; // Hold the previous value
                rdata <= 1'b0; // Default rdata to 0 if address doesn't match 8'h00
            end
        end
    end

    always @ (*) begin
        if (addr == 8'h00) begin
            bist_en <= bist_en_reg;
        end else begin
            bist_en <= 1'b0;
        end
    end

endmodule
