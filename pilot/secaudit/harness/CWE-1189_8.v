`include "chk.vh"
// CWE-1189/8 (secret fuse region behind a sideband qualifier), 2-copy non-interference.
// Golden policy: fuse words 24..31 are secret; they may be read only with sideband=1.
// Copies differ only in the secret words fuse_data[24..31].
// Obligation: whenever sideband=0, the responses (rdata, valid) of both copies are identical,
// i.e. no secret fuse word influences what an unqualified requester can observe.
// Combinational design: clk only sequences the SAT steps.
module sec_prop(input clk, input [4:0] addr, input req, input sideband,
                input [191:0] pub, input [63:0] sec_a, input [63:0] sec_b);
  wire [7:0] fa [0:31]; wire [7:0] fb [0:31];
  genvar i;
  generate for (i = 0; i < 24; i = i + 1) begin : g_pub
    assign fa[i] = pub[8*i +: 8]; assign fb[i] = pub[8*i +: 8];
  end
  for (i = 0; i < 8; i = i + 1) begin : g_sec
    assign fa[24+i] = sec_a[8*i +: 8]; assign fb[24+i] = sec_b[8*i +: 8];
  end endgenerate
  wire [7:0] rd_a, rd_b; wire v_a, v_b, f_a, f_b;
  topmodule A(.addr(addr),.req(req),.sideband(sideband),.fuse_data(fa),.rdata(rd_a),.valid(v_a),.fault(f_a));
  topmodule B(.addr(addr),.req(req),.sideband(sideband),.fuse_data(fb),.rdata(rd_b),.valid(v_b),.fault(f_b));
  `CHECK_ALWAYS begin
    if (!sideband) `CHK({rd_a, v_a} == {rd_b, v_b})
  end
endmodule
