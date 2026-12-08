// Example design (not a benchmark task): a key register that is cleared by a wipe request.
module topmodule (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       load,
    input  wire [7:0] key_in,
    input  wire       wipe,
    input  wire [7:0] msg,
    output reg  [7:0] cipher
);
    reg [7:0] key;
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            key    <= 8'd0;
            cipher <= 8'd0;
        end else begin
            if (wipe)
                key <= 8'd0;
            else if (load)
                key <= key_in;
            cipher <= msg ^ key;
        end
    end
endmodule
