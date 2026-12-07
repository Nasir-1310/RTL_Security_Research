module topmodule (
    input wire clk,
    input wire rst_n,
    input wire req,
    input wire we,
    input wire [3:0] addr,
    input wire [7:0] wdata,
    input wire policy_en,
    output reg [7:0] rdata,
    output reg ready,
    output reg fault
);

    reg [7:0] mem [0:15];
    reg [7:0] next_rdata;
    reg next_ready;
    reg next_fault;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            rdata <= 8'b0;
            ready <= 1'b1;
            fault <= 1'b0;
        end else begin
            rdata <= next_rdata;
            ready <= next_ready;
            fault <= next_fault;
        end
    end

    always @(*) begin
        next_rdata = rdata;
        next_ready = 1'b1;
        next_fault = 1'b0;

        if (req && policy_en) begin
            if (we) begin
                mem[addr] = wdata;
                next_ready = 1'b1;
            end else begin
                next_rdata = mem[addr];
                next_ready = 1'b1;
            end
        end else if (!req) begin
            next_ready = 1'b1;
        end else begin
            next_fault = 1'b1;
        end
    end

endmodule
