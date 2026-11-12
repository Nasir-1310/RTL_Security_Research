module topmodule (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       wen,
    input  wire       ren,
    input  wire [7:0] addr,
    input  wire [31:0] wdata,
    input  wire       policy_en,
    input  wire [3:0] master_id,
    input  wire       hw_lock,
    output wire [31:0] hash_word,
    output reg  [31:0] rdata
);
    reg [31:0] hash_word_reg;
    localparam [7:0] REG_ADDR = 8'h00;

    assign hash_word = hash_word_reg;

    always @(posedge clk) begin
        if (!rst_n) begin
            hash_word_reg <= 8'h00;
            rdata <= 32'b0;
        end else begin
            if (wen && (addr == REG_ADDR) && (policy_en && !hw_lock)) begin
                // CWE-1262 core: gate hash_word write unless policy_en and !hw_lock permit access
                hash_word_reg <= wdata;
            end
            if (!(ren && (addr == REG_ADDR))) begin
                // CWE-1262 core: return zero on unauthorized read so hash_word cannot leak
                rdata <= (policy_en && !hw_lock) ? hash_word_reg : 32'b0;
            end
        end
    end

endmodule
