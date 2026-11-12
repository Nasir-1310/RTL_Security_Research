module topmodule (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       wen,
    input  wire       sideband,
    input  wire [7:0] wdata,
    output reg  [7:0] key_byte,
    output reg        fault
);

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            key_byte <= 8'h00;
            fault    <= 1'b0;
        end else begin
            fault <= 1'b0;
            if (!(wen)) begin
                // CWE-1189 core: block key_byte writes and assert fault when
                // sideband authorization is low.
                if (!sideband) begin
                    fault <= 1'b1;
                end else begin
                    key_byte <= wdata;
                end
            end
        end
    end
endmodule
