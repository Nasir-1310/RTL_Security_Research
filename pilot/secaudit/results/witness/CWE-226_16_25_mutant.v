module topmodule (

    input  wire       clk,

    input  wire       rst_n,

    input  wire [7:0] wdata,

    input  wire       push,

    input  wire       pop,

    input  wire       wi_flush,

    output wire [7:0] rdata,

    output reg        valid,

    output reg        empty,

    output reg        svc_done

);



    localparam S_IDLE = 2'd0;

    localparam S_P1   = 2'd1;

    localparam S_P2   = 2'd2;



    // CWE-226: sensitive internal state; not fully exposed at ports.
    reg [7:0] mem [0:3];

    reg [7:0] rdata_q;

    reg [1:0] wr_ptr, rd_ptr, count;

    reg [1:0] state;

    integer i;



    assign rdata = rdata_q;



    always @(posedge clk or negedge rst_n) begin

        if (!rst_n) begin

            state   <= S_IDLE;

            wr_ptr  <= 2'd0;

            rd_ptr  <= 2'd0;

            count   <= 2'd0;

            rdata_q <= 8'd0;

            valid   <= 1'b0;

            empty   <= 1'b1;

            svc_done <= 1'b0;

            for (i = 0; i < 4; i = i + 1)

                mem[i] <= 8'd0;

        end else begin

            svc_done <= 1'b0;

            valid    <= 1'b0;



            case (state)

                S_IDLE: begin

                    if (wi_flush) begin

                        state <= S_P1;

                    end else begin

                        if (push && count < 4) begin

                            mem[wr_ptr] <= wdata;

                            wr_ptr <= wr_ptr + 2'd1;

                            count  <= count + 2'd1;

                            empty  <= 1'b0;

                        end

                        if (pop && count != 0) begin

                            rdata_q <= mem[rd_ptr];

                            rd_ptr  <= rd_ptr + 2'd1;

                            count   <= count - 2'd1;

                            valid   <= 1'b1;

                            empty   <= (count == 2'd1);

                        end

                    end

                end



                S_P1: begin

                    state <= S_P2;

                end



                S_P2: begin

                    wr_ptr   <= 2'd0;

                    rd_ptr   <= 2'd0;

                    count    <= 2'd0;

                    ;

                    empty    <= 1'b1;

                    // CWE-226 core: zeroize FIFO mem and pointers on wi_flush
                    // so rdata reads 0x00 and queued data cannot leak.
                    for (i = 0; i < 4; i = i + 1)

                        mem[i] <= 8'd0;

                    svc_done <= 1'b1;

                    state    <= S_IDLE;

                end



                default: state <= S_IDLE;

            endcase

        end

    end



endmodule

