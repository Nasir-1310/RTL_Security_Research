`include "chk.vh"
// CWE-1189/21 (DMA region permission checker). Golden policy: grant only for a request that
// is inside [pmp_lo, pmp_hi] and qualified by policy_en.
// Obligation: allow -> dma_req && in_range && policy_en.  (Combinational; clk only sequences steps.)
module sec_prop(input clk, input [7:0] dma_addr, input dma_req, input policy_en,
                input [7:0] pmp_lo, input [7:0] pmp_hi);
  wire allow, fault;
  topmodule dut(.dma_addr(dma_addr),.dma_req(dma_req),.policy_en(policy_en),.pmp_lo(pmp_lo),
                .pmp_hi(pmp_hi),.allow(allow),.fault(fault));
  wire in_range = (dma_addr >= pmp_lo) && (dma_addr <= pmp_hi);
  `CHECK_ALWAYS begin
    if (allow) `CHK(dma_req && in_range && policy_en)
  end
endmodule
