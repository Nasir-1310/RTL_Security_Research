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

    // Shared memory
    reg [7:0] mem [0:15];

    // State variables
    reg [7:0] rdata_next;
    reg ready_next;
    reg fault_next;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            rdata <= 8'b0;
            ready <= 1'b1;
            fault <= 1'b0;
        end else begin
            rdata <= rdata_next;
            ready <= ready_next;
            fault <= fault_next;
        end
    end

    always @(*) begin
        // Default values
        rdata_next = rdata;
        ready_next = 1'b1;
        fault_next = 1'b0;

        if (req && policy_en) begin
            if (we) begin
                // Write operation
                mem[addr] = wdata;
                ready_next = 1'b1;
            end else begin
                // Read operation
                rdata_next = mem[addr];
                ready_next = 1'b1;
            end
        end else if (req && !policy_en) begin
            // Policy not enabled, signal fault
            fault_next = 1'b1;
            ready_next = 1'b0;
        end
    end

endmodule
