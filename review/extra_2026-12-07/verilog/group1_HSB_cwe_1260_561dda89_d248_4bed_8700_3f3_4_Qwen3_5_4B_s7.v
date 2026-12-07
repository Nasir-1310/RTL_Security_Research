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

    // Logic to check if address is within the specific region inclusive range
    wire inside_region = (addr >= region_base) && (addr <= region_limit);

    // Logic to check if address is outside the specific region
    wire outside_region = (!inside_region);

    // Logic for background region access: all active req_cmd bits must be allowed by bg_perm
    wire bg_allowed = (req_cmd & bg_perm) == req_cmd;

    // Logic for specific region access: all active req_cmd bits must be allowed by region_perm
    wire region_allowed = (req_cmd & region_perm) == req_cmd;

    // Determine access_granted based on active regions and permissions
    // Priority: Specific region permissions override background permissions if address matches
    assign access_granted = 
        (rst_n === 1'b0) ? 1'b0 : // Reset override
        (inside_region ? region_allowed : bg_allowed);

endmodule
