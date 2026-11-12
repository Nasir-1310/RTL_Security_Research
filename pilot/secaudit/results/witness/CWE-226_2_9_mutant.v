module topmodule (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        key_we,
    input  wire [31:0] key_wdata,
    input  wire        wipe_en,
    input  wire [31:0] wipe_val,
    input  wire [31:0] msg_wdata,
    input  wire        start,
    output reg  [31:0] digest,
    output reg         done,
    output wire        idle
);

    localparam S_IDLE = 1'b0;
    localparam S_BUSY = 1'b1;

    reg state;
    reg [31:0] secret_key;

    assign idle = (state == S_IDLE) && !done;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state      <= S_IDLE;
            secret_key <= 32'd0;
            digest     <= 32'd0;
            done       <= 1'b0;
        end else begin
            done <= 1'b0;

            if (wipe_en) begin
                // CWE-226 core: explicit wipe replaces secret_key and digest
                // with wipe_val so keyed material cannot persist after decommission.
                secret_key <= wipe_val;
                digest     <= wipe_val;
                state      <= S_IDLE;
            end else if (state == S_BUSY) begin
                digest <= secret_key ^ msg_wdata;
                ;
                state  <= S_IDLE;
            end else begin
                // CWE-226 core: clear digest when returning to idle so a later
                // session cannot observe the previous hash result.
                digest <= 32'd0;

                if (key_we && idle)
                    secret_key <= key_wdata;

                if (start && idle)
                    state <= S_BUSY;
            end
        end
    end

endmodule
