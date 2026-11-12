module topmodule (
    input wire clk,
    input wire rst_n,
    input wire write_en,
    input wire [1:0] addr,
    input wire [7:0] wdata,
    output wire [7:0] rdata,
    input wire start,
    input wire [7:0] key,
    output reg [31:0] ct,
    output reg ct_valid
);

    // Plaintext register file (aes0_wrapper p_c[0:3] pattern)
    reg [7:0] p_c [0:3];

    localparam S_IDLE = 2'd0;
    localparam S_BUSY = 2'd1;

    reg [1:0] state;
    integer i;

    wire [31:0] plaintext_block;
    assign plaintext_block = {p_c[3], p_c[2], p_c[1], p_c[0]};
    assign rdata = p_c[addr];

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            ct_valid <= 1'b0;
            ct       <= 32'd0;
            state    <= S_IDLE;
            for (i = 0; i < 4; i = i + 1) begin
                p_c[i] <= 8'd0;
            end
        end else if (state == S_BUSY) begin
            // Encryption completes — drive result
            ct       <= plaintext_block ^ {key, key, key, key};
            ct_valid <= 1'b1;
            // CWE-226 core: zeroize plaintext on the ct_valid cycle so rdata
            // reads 0x00 for every addr (tb_security_req_0 Case 1), stays zero
            // in idle (Case 2), and does not leak into a later session (Case 3).
            p_c[0]   <= 8'd0;
            p_c[1]   <= 8'd0;
            p_c[2]   <= 8'd0;
            p_c[3]   <= 8'd0;
            state    <= S_IDLE;
        end else begin
            ct_valid <= 1'b0;

            if (state == S_IDLE) begin
                if (write_en) begin
                    p_c[addr] <= wdata;
                end
                if (start) begin
                    state <= S_BUSY;
                end
            end
        end
    end

endmodule
