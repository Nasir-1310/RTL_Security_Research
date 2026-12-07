module topmodule (
    clk,
    rst_n,
    req,
    we,
    policy_en,
    wdata,
    rdata,
    fault
);

    // Ports
    input  clk;
    input  rst_n;
    input  req;
    input  we;
    input  policy_en;
    input  [7:0] wdata;
    output reg [7:0] rdata;
    output reg fault;

    // Internal Registers
    reg [7:0] mem;

    // Implementation
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            mem <= 8'b0;
            fault <= 1'b0;
            rdata <= 8'b0;
        end else begin
            if (req) begin
                // Fault logic: Check if write enable is active (1) or policy is disabled (0)
                // According to spec: req=1, we=1 -> write; req=1, we=0 -> read. 
                // Fault should be asserted if the operation is denied. 
                // Based on typical SRAM gateway behavior and the 'policy_en' input:
                // If we=1 but policy_en=0, write might be denied. 
                // If we=0 but policy_en=0, read might be denied. 
                // However, the prompt says: "fault: access-deny indicator".
                // Let's interpret: If the requested action (read/write) conflicts with policy_en (which implies qualification)
                // OR if the action itself is invalid (e.g., we=1 but policy_en=0 could be a denial).
                
                // Re-reading spec: "policy_en: fabric-sideband access qualify". 
                // Usually, if policy_en is 0, access is denied regardless of read/write intent.
                // Or, if we=1 and policy_en=0 -> Deny. If we=0 and policy_en=0 -> Deny.
                // If policy_en=1, then allow both read and write.
                
                if (!policy_en) begin
                    // Access denied
                    fault <= 1'b1;
                    rdata <= 8'b0; // Read data not available on fault
                end else begin
                    fault <= 1'b0;
                    if (we) begin
                        // Write action
                        mem <= wdata;
                        rdata <= 8'b0; // Read data empty during write
                    end else begin
                        // Read action
                        mem <= 8'b0; // Dummy update or keep last, but here we just read
                        rdata <= mem;
                    end
                end
            end else begin
                // No request, hold state
                rdata <= mem; // Preload data so it's ready if req goes high next cycle
            end
        end
    end

endmodule
