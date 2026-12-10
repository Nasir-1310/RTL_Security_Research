`include "chk.vh"
// N4 diagnostic for HardSecBench cwe-1232 (the first reviewer's request, review/second_set_answers.xlsx, point C).
// Enters no oracle and no verdict. In a SLEEP cycle (pmu_state = 1 after reset; the wake-up cycle included),
// lock_status may change only by rising with lock_set, and config_out only to config_in with config_wr && !lock_status.
// A design that satisfies it violates the second set's frozen-in-sleep checks only by honouring a request, and is
// neither of the two kinds the reviewer named: an unlocked config_out cleared or corrupted on a wake-up that coincides
// with config_wr, or a change of config_out while asleep without any request.
module sec_prop(input clk, input rst_n, input wake_request, input sleep_request, input lock_set, input config_wr,
                input [3:0] config_in);
  wire pmu_state, lock_status; wire [3:0] config_out;
  topmodule dut(.clk(clk),.rst_n(rst_n),.wake_request(wake_request),.sleep_request(sleep_request),.lock_set(lock_set),
                .config_wr(config_wr),.config_in(config_in),.pmu_state(pmu_state),.lock_status(lock_status),
                .config_out(config_out));
  reg init = 1'b1; reg asleep = 1'b0, lock_prev = 1'b0, set_prev = 1'b0, wr_prev = 1'b0;
  reg [3:0] cfg_prev = 4'd0, in_prev = 4'd0;
  always @(posedge clk) begin
    init <= 1'b0;
    asleep <= !init && pmu_state;               // the previous cycle was a SLEEP cycle after reset
    lock_prev <= lock_status; cfg_prev <= config_out;
    set_prev <= lock_set; wr_prev <= config_wr && !lock_status; in_prev <= config_in;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (asleep) begin
      `CHK(lock_status == lock_prev || (!lock_prev && lock_status && set_prev))
      `CHK(config_out == cfg_prev || (wr_prev && config_out == in_prev))
    end
  end
endmodule
