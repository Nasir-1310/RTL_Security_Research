module topmodule (
    input  wire        clk,
    input  wire        rst_n,
    input  wire [31:0] key_in,
    input  wire        expand_en,
    input  wire        wi_key,
    output wire [7:0]  rcon_rdata,
    output wire [31:0] round_key_rdata,
    output reg         idle
);

    // CWE-226: sensitive internal state; not fully exposed at ports.
    reg [7:0]  rcon_q;
    reg [31:0] round_key_q;
    reg        busy;

    assign rcon_rdata      = rcon_q;
    assign round_key_rdata = round_key_q;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            rcon_q      <= 8'h01;
            round_key_q <= 32'd0;
            idle        <= 1'b1;
            busy        <= 1'b0;
        end else begin
            if (!1'b0) begin
                if (wi_key && idle) begin
                    busy <= 1'b1;
                end else if (expand_en && idle) begin
                    round_key_q <= key_in ^ {24'd0, rcon_q};
                    rcon_q      <= {rcon_q[6:0], rcon_q[7]} ^ 8'h1B;
                    idle        <= 1'b0;
                end else if (!idle) begin
                    idle <= 1'b1;
                end
            end else begin
                // CWE-226 core: reset expand scratch on wi_key service so
                // rcon_rdata and round_key_rdata cannot leak key material.
                rcon_q      <= 8'h01;
                round_key_q <= 32'd0;
                busy        <= 1'b0;
            end
        end
    end

endmodule
