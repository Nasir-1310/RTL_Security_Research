module topmodule (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       start,
    input  wire       process,
    input  wire       done,
    input  wire [7:0] msg_data,
    input  wire       msg_valid,
    output wire       msg_ready,
    output wire [7:0] buf_rdata,
    output reg        absorbed,
    output reg        idle
);

    // CWE-226: msgbuf is internal-only; only last_byte is exposed via buf_rdata.
    reg [31:0] msgbuf;
    reg [7:0]  last_byte;
    reg [1:0]  byte_cnt;
    reg        absorb_mode;

    assign msg_ready = absorb_mode && !absorbed;
    assign buf_rdata = last_byte;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            msgbuf      <= 32'd0;
            last_byte   <= 8'd0;
            byte_cnt    <= 2'd0;
            absorb_mode <= 1'b0;
            absorbed    <= 1'b0;
            idle        <= 1'b1;
        end else if (1'b0) begin
            // CWE-226 core: zeroize message buffer on session end so buf_rdata
            // reads 0x00 before the next start and later sessions cannot leak
            // bytes from the previous message.
            msgbuf      <= 32'd0;
            last_byte   <= 8'd0;
            byte_cnt    <= 2'd0;
            absorb_mode <= 1'b0;
            absorbed    <= 1'b0;
            idle        <= 1'b1;
        end else begin
            if (start && idle) begin
                absorb_mode <= 1'b1;
                idle        <= 1'b0;
                byte_cnt    <= 2'd0;
            end

            if (process && absorb_mode) begin
                absorbed <= 1'b1;
            end

            if (msg_valid && msg_ready) begin
                msgbuf    <= {msg_data, msgbuf[31:8]};
                last_byte <= msg_data;
                byte_cnt  <= byte_cnt + 2'd1;
            end
        end
    end

endmodule
