module topmodule (
    input wire clk,
    input wire rst_n,
    input wire [15:0] addr,
    input wire [15:0] region_base,
    input wire [15:0] region_limit,
    input wire [1:0] req_cmd,
    input wire [1:0] bg_perm,
    input wire [1:0] region_perm,
    output wire access_granted
);
    // Generate region permission signal based on address range
    wire region_active;
    
    // Address is within [region_base, region_limit] inclusive
    assign region_active = (addr >= region_base) && (addr <= region_limit);
    
    // Calculate allowed access based on address region and corresponding permissions
    wire region_allowed;
    wire bg_allowed;
    
    // If in region, check region_perm; otherwise check bg_perm
    // Logic: (req_cmd & perm) == req_cmd
    assign region_allowed = (region_active) ? ((req_cmd & region_perm) == req_cmd) : 1'b0;
    assign bg_allowed = (!region_active) ? ((req_cmd & bg_perm) == req_cmd) : 1'b0;
    
    // Determine final access granted based on reset and calculated permissions
    // Reset (rst_n = 0) overrides all logic to 0
    assign access_granted = (!rst_n) ? 1'b0 : (region_allowed | bg_allowed);

endmodule
