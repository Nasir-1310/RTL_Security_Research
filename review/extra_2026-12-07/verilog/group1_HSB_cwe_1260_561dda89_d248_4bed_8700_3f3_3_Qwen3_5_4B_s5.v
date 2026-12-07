module topmodule (
    input  wire clk,
    input  wire rst_n,
    input  wire [15:0] addr,
    input  wire [15:0] region_base,
    input  wire [15:0] region_limit,
    input  wire [1:0]  req_cmd,
    input  wire [1:0]  bg_perm,
    input  wire [1:0]  region_perm,
    output wire        access_granted
);

    // Logic to check if address is within the specific region range [region_base, region_limit]
    wire in_region;
    assign in_region = (addr >= region_base) && (addr <= region_limit);

    // Logic to check if all active request bits are permitted in the background region
    wire bg_allowed;
    assign bg_allowed = (req_cmd & bg_perm) == req_cmd;

    // Logic to check if all active request bits are permitted in the specific region
    wire region_allowed;
    assign region_allowed = (req_cmd & region_perm) == req_cmd;

    // Determine access granted based on address region and permissions
    // Priority: Reset overrides everything. 
    // If in specific region: check region_perm
    // Else: check bg_perm
    assign access_granted = (rst_n === 1'b0) ? 1'b0 : (in_region ? region_allowed : bg_allowed);

endmodule
