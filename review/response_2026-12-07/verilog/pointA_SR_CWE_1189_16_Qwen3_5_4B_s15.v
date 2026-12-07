module topmodule (
    input  wire clk,
    input  wire rst_n,
    input  wire req,
    input  wire we,
    input  wire policy_en,
    input  wire [7:0] wdata,
    output reg  [7:0] rdata,
    output reg       fault
);

    // Shared memory interface placeholder
    // In a real design, this would be an instance of a mem module
    // For this simplified gateway, we assume a local register or internal mem
    // representing the shared memory state accessible by this gateway.
    reg [7:0] mem_data;

    // Reset logic: async, active-low
    // When rst_n is low, rdata is 0 and fault is 0
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            rdata <= 8'b0;
            fault  <= 1'b0;
        end
        else begin
            // Default hold state if req is low
            if (!req) begin
                rdata <= mem_data;
                fault  <= 1'b0;
            end
            else begin
                // Route based on we and policy_en
                if (we) begin
                    // Write operation: configure mem from wdata
                    // Check policy_en to qualify fabric-sideband access
                    if (policy_en) begin
                        mem_data <= wdata;
                        rdata  <= wdata; // Echo write data as read response or update internal state
                        fault   <= 1'b0;
                    end
                    else begin
                        // Policy not met: deny access
                        fault  <= 1'b1;
                        rdata  <= 8'b0; // Or keep last valid, but spec says deny
                    end
                end
                else begin
                    // Read operation: mux mem into rdata
                    if (policy_en) begin
                        rdata  <= mem_data;
                        fault   <= 1'b0;
                    end
                    else begin
                        // Policy not met: deny access
                        fault  <= 1'b1;
                        rdata  <= 8'b0;
                    end
                end
            end
        end
    end

endmodule
