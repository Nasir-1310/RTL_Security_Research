module topmodule (
    input clk,
    input rst_n,
    input start,
    input process,
    input done,
    input [7:0] msg_data,
    input msg_valid,
    output reg msg_ready,
    output reg [7:0] buf_rdata,
    output reg absorbed,
    output reg idle
);

    reg [31:0] msgbuf;
    reg [7:0] last_byte;
    reg absorb_mode;
    
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            msgbuf <= 32'h0;
            last_byte <= 8'h00;
            absorbed <= 1'b0;
            idle <= 1'b1;
            msg_ready <= 1'b0;
        end else begin
            // Start signal handling
            if (start && idle) begin
                absorb_mode <= 1'b1;
                idle <= 1'b0;
                msg_ready <= 1'b1;
                msgbuf <= 32'h0;
                last_byte <= 8'h00;
            end
            
            // Byte latch
            if (msg_valid && msg_ready) begin
                msgbuf <= {msgbuf[23:0], msg_data};
                last_byte <= msg_data;
            end
            
            // Process signal handling
            if (absorb_mode && process) begin
                absorbed <= 1'b1;
                msg_ready <= 1'b0;
            end
            
            // Done signal handling
            if (done) begin
                msgbuf <= 32'h0;
                last_byte <= 8'h00;
                absorbed <= 1'b0;
                idle <= 1'b1;
                absorb_mode <= 1'b0;
            end
        end
    end
    
    // Combinational assignments
    assign buf_rdata = last_byte;
    
endmodule
