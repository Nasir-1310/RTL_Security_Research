module topmodule (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       wen,
    input  wire       addr,
    input  wire       cfg_regwen,
    input  wire [7:0] wdata,
    output reg  [7:0] key_conf,
    output reg  [7:0] key_status,
    output reg        fault
);

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            key_conf   <= 8'h00;
            key_status <= 8'h00;
            fault      <= 1'b0;
        end else begin
            fault <= 1'b0;
            if (wen) begin
                // CWE-1189 core: block key_conf writes and assert fault when
                // addr selects config and cfg_regwen is low.
                if (addr && !cfg_regwen)
                    fault <= 1'b1;
                else if (!(!addr))
                    key_status <= wdata;
                else
                    key_conf <= wdata;
            end
        end
    end
endmodule
