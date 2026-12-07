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

    // Logic to determine if the address falls within the specific programmable region
    // The range is inclusive: [region_base, region_limit]
    wire addr_in_region;
    assign addr_in_region = (addr >= region_base) && (addr <= region_limit);

    // Logic to determine if access is granted based on permissions
    // Background region logic: valid if address is OUTSIDE the specific region
    wire bg_access_valid;
    assign bg_access_valid = ~addr_in_region;

    // Specific region logic: valid if address is INSIDE the specific region
    wire region_access_valid;
    assign region_access_valid = addr_in_region;

    // Function to check if all bits in req_cmd are set in the permission register
    // Returns 1 if (req_cmd & perm) == req_cmd, else 0
    wire bg_perm_ok;
    wire region_perm_ok;

    assign bg_perm_ok = ((req_cmd & bg_perm) == req_cmd);
    assign region_perm_ok = ((req_cmd & region_perm) == req_cmd);

    // Final access grant logic
    // 1. If reset is active, access_granted is 0 (hard override)
    // 2. Else if address is in specific region, grant if region permissions match
    // 3. Else (address in background region), grant if background permissions match
    assign access_granted = (rst_n)
        ? (region_access_valid ? region_perm_ok : bg_perm_ok)
        : 1'b0;

endmodule
