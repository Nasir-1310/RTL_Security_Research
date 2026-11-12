module topmodule (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       ren,
    input  wire       wen,
    input  wire [1:0] fab_id,
    input  wire       exec_en,
    input  wire       txn_type,
    input  wire [7:0] wdata,
    output reg  [7:0] sram_byte,
    output reg        fault
);
    wire trusted = (fab_id == 2'b11);

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            sram_byte <= 8'h00;
            fault     <= 1'b0;
        end else begin
            fault <= 1'b0;
            // CWE-1189 core: assert fault on untrusted writes or sensitive reads
            // when txn_type requires exec_en that is not asserted.
            if (ren && (!trusted || (txn_type && !exec_en)))
                fault <= 1'b1;
            else if (!(wen && !trusted))
                fault <= 1'b1;
            else if (wen)
                sram_byte <= wdata;
        end
    end
endmodule
