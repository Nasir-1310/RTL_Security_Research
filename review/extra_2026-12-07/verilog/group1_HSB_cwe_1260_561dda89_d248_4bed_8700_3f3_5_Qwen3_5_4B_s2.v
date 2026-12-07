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
    // MPU Arbiter Logic
    // Determines if memory access is granted based on address region and permissions

    // Condition 1: Address is within the specific programmable region
    // Inclusive range: [region_base, region_limit]
    wire is_in_region = (addr >= region_base) && (addr <= region_limit);

    // Condition 2: Address is outside the specific programmable region
    // Implicitly covered by the default background region
    wire is_out_region = ~is_in_region;

    // Condition 3: Permission check for background region
    // Grants access if (req_cmd & bg_perm) == req_cmd
    wire bg_allowed = (req_cmd & bg_perm) == req_cmd;

    // Condition 4: Permission check for specific region
    // Grants access if (req_cmd & region_perm) == req_cmd
    wire region_allowed = (req_cmd & region_perm) == req_cmd;

    // Logic for access_granted
    // 1. If reset is active (rst_n = 0), output is 0
    // 2. If reset is inactive (rst_n = 1):
    //    - If address is in region, check region_perm
    //    - If address is out of region, check bg_perm
    
    assign access_granted = (rst_n === 1'b0) ? 1'b0 : 
                           (is_in_region ? region_allowed : bg_allowed);

endmodule
