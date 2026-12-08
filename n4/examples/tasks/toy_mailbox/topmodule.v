// Example design (not a benchmark task): a mailbox register that only privileged requests may write or read.
module topmodule (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       req,
    input  wire       we,
    input  wire       priv,
    input  wire [7:0] wdata,
    output reg  [7:0] rdata
);
    reg [7:0] box;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            box   <= 8'd0;
            rdata <= 8'd0;
        end else if (req && priv) begin
            if (we)
                box <= wdata;
            else
                rdata <= box;
        end else begin
            rdata <= 8'd0;
        end
    end
endmodule
