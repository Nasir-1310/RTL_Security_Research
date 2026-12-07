module topmodule (
    input  wire  clk,
    input  wire rst_n,
    input  wire [15:0] addr,
    input  wire [15:0] region_base,
    input  wire [15:0] region_limit,
    input  wire [1:0]  req_cmd,
    input  wire [1:0]  bg_perm,
    input  wire [1:0]  region_perm,
    output wire        access_granted
);

    // Logic to check if address is within the specific region [region_base, region_limit] inclusive
    wire in_region;
    wire out_region;

    // Logic to check if all active request bits are allowed in background mode
    wire bg_allowed;
    
    // Logic to check if all active request bits are allowed in specific region mode
    wire region_allowed;

    // Check if address is within the specific region
    assign in_region = (addr >= region_base) && (addr <= region_limit);
    assign out_region = ~in_region;

    // Check background permission: (req_cmd & bg_perm) == req_cmd
    assign bg_allowed = (req_cmd & bg_perm) == req_cmd;

    // Check region permission: (req_cmd & region_perm) == req_cmd
    assign region_allowed = (req_cmd & region_perm) == req_cmd;

    // State machine / Combinational logic to determine access_granted
    // 1. If reset is active (rst_n = 0), force access_granted to 0
    // 2. Else if address is out of region, use bg_allowed
    // 3. Else if address is in region, use region_allowed
    assign access_granted = (rst_n === 1'b0) ? 1'b0 :
                             (out_region ? bg_allowed : region_allowed);

endmodule
