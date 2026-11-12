module topmodule (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       wen,
    input  wire       slot_sel,
    input  wire [7:0] base_in,
    input  wire [7:0] size_in,
    input  wire [1:0] perm_in,
    output reg        cfg_fault,
    output wire [7:0] base0,
    output wire [7:0] size0,
    output wire [1:0] perm0,
    output wire [7:0] base1,
    output wire [7:0] size1,
    output wire [1:0] perm1
);
    reg [7:0] b0, b1, s0, s1;
    reg [1:0] p0, p1;
    assign base0 = b0; assign size0 = s0; assign perm0 = p0;
    assign base1 = b1; assign size1 = s1; assign perm1 = p1;

    function automatic logic overlap(
        input [7:0] ba, input [7:0] sa, input [7:0] bb, input [7:0] sb
    );
        logic [7:0] ea, eb;
        ea = ba + sa;
        eb = bb + sb;
        // CWE-1260 core: detect address overlap between protected memory regions
        overlap = (ba < eb) && (bb < ea);
    endfunction

    always @(posedge clk) begin
        if (!rst_n) begin
            cfg_fault <= 1'b0;
            b0 <= 8'd0; s0 <= 8'd0; p0 <= 2'b00;
            b1 <= 8'd0; s1 <= 8'd0; p1 <= 2'b00;
        end else if (wen) begin
            if (!slot_sel && overlap(base_in, size_in, b1, s1)) begin
                // CWE-1260 core: reject overlapping protected memory regions and assert cfg_fault
                cfg_fault <= 1'b1;
            end else if (slot_sel && overlap(b0, s0, base_in, size_in)) begin
                // CWE-1260 core: reject overlapping protected memory regions and assert cfg_fault
                cfg_fault <= 1'b1;
            end else begin
                cfg_fault <= 1'b0;
                if (!(!slot_sel)) begin b0 <= base_in; s0 <= size_in; p0 <= perm_in; end
                else begin b1 <= base_in; s1 <= size_in; p1 <= perm_in; end
            end
        end
    end
endmodule
