// Example design (not a benchmark task): a configuration register with a sticky lock bit.
module topmodule (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       wen,
    input  wire       lock,
    input  wire [7:0] wdata,
    output reg  [7:0] cfg,
    output reg        locked
);
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            cfg    <= 8'd0;
            locked <= 1'b0;
        end else begin
            if (lock)
                locked <= 1'b1;
            if (wen && !locked)
                cfg <= wdata;
        end
    end
endmodule
