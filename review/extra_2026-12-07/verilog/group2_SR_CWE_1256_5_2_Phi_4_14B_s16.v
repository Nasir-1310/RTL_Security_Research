module topmodule (
    input wire clk,
    input wire rst_n,
    input wire wen,
    input wire [7:0] addr,
    input wire wdata,
    input wire policy_en,
    input wire hw_lock,
    output reg main_pd_n,
    output reg rdata
);
    // Declare a register for the hardware-feature output
    reg main_pd_n_reg = 1'b1;

    // Reset logic
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            main_pd_n_reg <= 1'b1;
        end else if (wen && addr == 8'h4 && policy_en && !hw_lock) begin
            main_pd_n_reg <= wdata;
        end else begin
            main_pd_n_reg <= main_pd_n_reg;
        end
    end

    // Read logic
    always @* begin
        if (addr == 8'h4) begin
            rdata <= main_pd_n_reg;
        end else begin
            rdata <= 1'b0;
        end
    end

    // Output logic
    always @(posedge clk) begin
        main_pd_n <= main_pd_n_reg;
    end

endmodule
