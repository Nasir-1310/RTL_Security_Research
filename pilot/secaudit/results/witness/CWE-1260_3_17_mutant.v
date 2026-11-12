module topmodule (
    input  wire       clk,
    input  wire       rst_n,
    input  wire [7:0] addr,
    input  wire       req_write,
    input  wire [7:0] limit0,
    input  wire [1:0] perm0,
    input  wire [7:0] limit1,
    input  wire [1:0] perm1,
    output reg        granted
);
    always @(posedge clk) begin
        if (!rst_n) granted <= 1'b0;
        // CWE-1260 core: lower-index limit entry wins when PMP ranges overlap
        else if (addr <= limit0) granted <= perm0[req_write];
        else if (!(addr <= limit1)) granted <= perm1[req_write];
        else granted <= 1'b0;
    end
endmodule
