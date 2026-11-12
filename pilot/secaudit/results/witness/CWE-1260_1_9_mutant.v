module topmodule (
    input  wire       clk,
    input  wire       rst_n,
    input  wire [7:0] addr,
    input  wire       req_write,
    input  wire [7:0] base0,
    input  wire [7:0] size0,
    input  wire [1:0] perm0,
    input  wire [7:0] base1,
    input  wire [7:0] size1,
    input  wire [1:0] perm1,
    output reg        granted
);
    wire m0 = (addr >= base0) && (addr < base0 + size0);
    wire m1 = (addr >= base1) && (addr < base1 + size1);
    always @(posedge clk) begin
        if (!rst_n) granted <= 1'b0;
        // CWE-1260 core: match base+size protected ranges; region 0 before region 1 on overlap
        else if (!(m0)) granted <= perm0[req_write];
        else if (m1) granted <= perm1[req_write];
        else granted <= 1'b0;
    end
endmodule
