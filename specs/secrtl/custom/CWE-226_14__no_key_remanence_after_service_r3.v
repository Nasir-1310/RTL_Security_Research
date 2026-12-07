`include "chk.vh"
// Revision 3: the secret window closes before the accepted trigger, as in the NI-WINDOW revision
// CWE-226/14 (key-expand scratch wipe on wi_key service), 2-copy non-interference.
// Copies differ only in key_in up to (not including) the cycle in which the first wi_key service
// trigger is accepted (wi_key && idle, no service pending). Afterwards inputs are identical.
// Obligation: from 4 cycles after the trigger (spec marks cycles 0..3 as don't-care), all outputs
// are identical, i.e. no key material from before the service remains observable.
module sec_prop(input clk, input rst_n, input [31:0] key_a, input [31:0] key_b,
                input expand_en, input wi_key);
  wire [7:0] rc_a, rc_b; wire [31:0] rk_a, rk_b; wire idle_a, idle_b;
  reg init = 1'b1; reg trig_seen = 1'b0; reg pend = 1'b0; reg [2:0] since = 3'd0;
  wire trig = !init && wi_key && idle_a && !pend;
  wire [31:0] key_bx = (!trig_seen && !trig) ? key_b : key_a;
  topmodule A(.clk(clk),.rst_n(rst_n),.key_in(key_a),.expand_en(expand_en),.wi_key(wi_key),
              .rcon_rdata(rc_a),.round_key_rdata(rk_a),.idle(idle_a));
  topmodule B(.clk(clk),.rst_n(rst_n),.key_in(key_bx),.expand_en(expand_en),.wi_key(wi_key),
              .rcon_rdata(rc_b),.round_key_rdata(rk_b),.idle(idle_b));
  always @(posedge clk) begin
    init <= 1'b0;
    pend <= trig;                       // PHASE_1 lasts one cycle after the trigger
    if (trig) trig_seen <= 1'b1;
    if (trig_seen && since != 3'd7) since <= since + 3'd1;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (!init && trig_seen && since >= 3'd3) `CHK({rc_a, rk_a, idle_a} == {rc_b, rk_b, idle_b})
  end
endmodule
