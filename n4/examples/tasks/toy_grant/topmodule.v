// Example design (not a benchmark task): a combinational access check. Addresses 0x00-0x7F are user space;
// 0x80-0xFF are supervisor space and need priv.
module topmodule (
    input  wire [7:0] addr,
    input  wire       req,
    input  wire       priv,
    output wire       grant
);
    assign grant = req && (priv || addr < 8'h80);
endmodule
