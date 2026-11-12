// Shared macros: the same harness text is used by the formal engine (FORMAL defined)
// and by the Icarus replay of counterexamples (FORMAL undefined).
// In replay, checks are sampled at the rising clock edge: an always @(posedge clk) block reads
// pre-edge register values (nonblocking updates land later in the time step), i.e. the state and
// inputs of the current cycle -- matching one SAT time step. The clock starts low (no spurious edge).
`ifdef FORMAL
  `define CHECK_ALWAYS always @(*)
  `define CHK(c) assert(c);
  `define ASM(c) assume(c);
`else
  `timescale 1ns/1ps
  `define CHECK_ALWAYS always @(posedge clk)
  `define CHK(c) if (!(c)) $display("[SECVIOL] %m t=%0t", $time);
  `define ASM(c) if (!(c)) $display("[ASMVIOL] %m t=%0t", $time);
`endif
