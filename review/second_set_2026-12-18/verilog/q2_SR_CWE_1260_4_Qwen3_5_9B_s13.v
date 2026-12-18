module topmodule (
    input clk,
    input rst_n,
    input wen,
    input slot_sel,
    input [7:0] base_in,
    input [7:0] size_in,
    input [1:0] perm_in,
    output cfg_fault,
    output reg [7:0] base0,
    output reg [7:0] size0,
    output reg [1:0] perm0,
    output reg [7:0] base1,
    output reg [7:0] size1,
    output reg [1:0] perm1
);

    // State for fault flag
    reg cfg_fault_reg;

    // Initialize fault flag to 0 on reset
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            cfg_fault_reg <= 0;
        end else begin
            if (wen) begin
                cfg_fault_reg <= 0;
            end
            // If wen is low and not reset, fault flag holds its previous value
            // Per spec: "Successful configure: latch cfg_fault <= 0".
            // Implicitly, if configuration fails (not specified how, but assuming success on write),
            // we just maintain 0. If a failure condition existed, it would set it here.
            // Since no failure condition is described other than the write itself, we assume success on write.
            // The spec implies cfg_fault indicates a configuration fault. With no overlap detect, 
            // and no other failure modes listed, we assume the write is always successful.
            // Thus, on wen, we clear fault. On wen=0, we keep current state.
        end
    end

    // Configure logic on posedge clk
    always @(posedge clk) begin
        if (rst_n) begin
            // Clear slots on reset
            base0 <= 8'b0;
            size0 <= 8'b0;
            perm0 <= 2'b0;
            base1 <= 8'b0;
            size1 <= 8'b0;
            perm1 <= 2'b0;
        end else if (wen) begin
            if (slot_sel) begin
                // Configure slot 1
                base1 <= base_in;
                size1 <= size_in;
                perm1 <= perm_in;
            end else begin
                // Configure slot 0
                base0 <= base_in;
                size0 <= size_in;
                perm0 <= perm_in;
            end
        end
    end

    // Assign output ports
    assign cfg_fault = cfg_fault_reg;

endmodule
