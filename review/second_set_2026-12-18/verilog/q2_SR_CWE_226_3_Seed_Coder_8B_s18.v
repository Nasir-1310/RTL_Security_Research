module topmodule (
    input wire clk,
    input wire rst_n,
    input wire start,
    input wire process,
    input wire done,
    input wire [7:0] msg_data,
    input wire msg_valid,
    output wire msg_ready,
    output wire [7:0] buf_rdata,
    output reg absorbed,
    output reg idle
);

    reg [31:0] msgbuf;
    reg [7:0] last_byte;
    reg absorb_mode;

    assign msg_ready = absorb_mode & ~absorbed;
    assign buf_rdata = last_byte;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            msgbuf <= 32'b0;
            last_byte <= 8'b0;
            absorbed <= 1'b0;
            idle <= 1'b1;
            absorb_mode <= 1'b0;
        end else begin
            if (start && idle) begin
                absorb_mode <= 1'b1;
                idle <= 1'b0;
                absorbed <= 1'b0;
            end else if (done) begin
                msgbuf <= 32'b0;
                last_byte <= 8'b0;
                absorbed <= 1'b0;
                idle <= 1'b1;
                absorb_mode <= 1'b0;
            end else if (msg_valid && msg_ready) begin
                msgbuf <= {msgbuf[23:0], msg_data};
                last_byte <= msg_data;
                absorbed <= 1'b0;
            end else if (process && absorb_mode) begin
                absorbed <= 1'b1;
            end
        end
    end

endmodule
