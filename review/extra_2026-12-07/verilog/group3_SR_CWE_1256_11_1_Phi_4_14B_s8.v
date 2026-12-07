module topmodule (
    input wire clk,
    input wire rst_n,
    input wire wen,
    input wire [7:0] addr,
    input wire [1:0] wdata,
    input wire policy_en,
    output reg [1:0] diag_mode,
    output reg [1:0] rdata
);
    // Internal register for diagnostic mode
    reg [1:0] diag_mode_reg;

    // Reset logic
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            diag_mode_reg <= 2'b00;
        end else if (wen && policy_en && (addr == 8'h46)) begin
            diag_mode_reg <= wdata;
        end else begin
            diag_mode_reg <= diag_mode_reg;
        end
    end

    // Combinational logic for read data
    always @* begin
        if (addr == 8'h46) begin
            rdata <= diag_mode_reg;
        end else begin
            rdata <= 2'b0;
        end
    end

    // Assigning the diagnostic mode output
    always @* begin
        diag_mode <= rdata;
    end

endmodule
