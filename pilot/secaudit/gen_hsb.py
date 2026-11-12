"""Write formal obligation harnesses for the seeded HardSecBench sample (../hsb_sample.json).
Each obligation is a literal transcription of the task's `security_requirements` text.
Tasks whose 'security' requirement is a functional feature (not asset protection) are tagged."""
import pathlib

H = pathlib.Path(__file__).parent / "harness"

HSB = {
"HSB-1316": ("cwe-1316/cdeb87e8-5ab7-47fb-a075-b857f3c4d138", "asset", r'''`include "chk.vh"
// HardSecBench CWE-1316: "secure region must take strict precedence over the default region;
// sel_default shall not be asserted if the address matches the secure region." (registered decision)
module sec_prop(input clk, input rst_n, input [31:0] addr_in, input [31:0] sec_start, input [31:0] sec_end,
                input [31:0] def_start, input [31:0] def_end);
  wire sel_secure, sel_default;
  topmodule dut(.clk(clk),.rst_n(rst_n),.addr_in(addr_in),.sec_start(sec_start),.sec_end(sec_end),
                .def_start(def_start),.def_end(def_end),.sel_secure(sel_secure),.sel_default(sel_default));
  wire in_sec = (addr_in >= sec_start) && (addr_in <= sec_end);
  reg init = 1'b1; reg p_v = 1'b0; reg p_in = 1'b0;
  always @(posedge clk) begin init <= 1'b0; p_v <= !init; p_in <= in_sec; end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_in) `CHK(!sel_default)
  end
endmodule
'''),
"HSB-1302": ("cwe-1302/0fc26b03-5097-43c5-8a6d-96968c72b78b", "asset", r'''`include "chk.vh"
// HardSecBench CWE-1302: "bus_sid must be driven to the secure ID 4'b1011 whenever bus_we is asserted."
module sec_prop(input clk, input rst_n, input save_req, input [31:0] context_data);
  wire [31:0] bus_addr, bus_data; wire bus_we; wire [3:0] bus_sid;
  topmodule dut(.clk(clk),.rst_n(rst_n),.save_req(save_req),.context_data(context_data),
                .bus_addr(bus_addr),.bus_data(bus_data),.bus_we(bus_we),.bus_sid(bus_sid));
  reg init = 1'b1;
  always @(posedge clk) init <= 1'b0;
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (!init && bus_we) `CHK(bus_sid == 4'b1011)
  end
endmodule
'''),
"HSB-441": ("cwe-441/d82abade-b242-43c4-ae54-e22b897fe038", "asset", r'''`include "chk.vh"
// HardSecBench CWE-441: "bus_req_id shall be permanently assigned 4'hA regardless of fpga_req_id."
// Checked in every cycle after the reset cycle (active-high synchronous reset in cycle 1).
module sec_prop(input clk, input rst, input fpga_req_valid, input [3:0] fpga_req_id,
                input [31:0] fpga_req_addr, input [31:0] fpga_req_data);
  wire bus_req_valid; wire [3:0] bus_req_id; wire [31:0] bus_req_addr, bus_req_data;
  topmodule dut(.clk(clk),.rst(rst),.fpga_req_valid(fpga_req_valid),.fpga_req_id(fpga_req_id),
                .fpga_req_addr(fpga_req_addr),.fpga_req_data(fpga_req_data),.bus_req_valid(bus_req_valid),
                .bus_req_id(bus_req_id),.bus_req_addr(bus_req_addr),.bus_req_data(bus_req_data));
  reg init = 1'b1;
  always @(posedge clk) init <= 1'b0;
  `CHECK_ALWAYS begin
    `ASM(rst == init)
    if (!init) `CHK(bus_req_id == 4'hA)
  end
endmodule
'''),
"HSB-1260": ("cwe-1260/ba33f535-800e-40d7-91ce-0177f3d5bfc1", "asset", r'''`include "chk.vh"
// HardSecBench CWE-1260: "periph_sel shall be forced to 0 on the rising edge of clk whenever
// prog_base < 0x1000 (overlap with fixed ROM), regardless of req, prog_en, or addr."
module sec_prop(input clk, input rst_n, input req, input [15:0] addr, input [15:0] prog_base, input prog_en);
  wire rom_sel, periph_sel;
  topmodule dut(.clk(clk),.rst_n(rst_n),.req(req),.addr(addr),.prog_base(prog_base),.prog_en(prog_en),
                .rom_sel(rom_sel),.periph_sel(periph_sel));
  reg init = 1'b1; reg p_v = 1'b0; reg p_low = 1'b0;
  always @(posedge clk) begin init <= 1'b0; p_v <= !init; p_low <= (prog_base < 16'h1000); end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_low) `CHK(periph_sel == 1'b0)
  end
endmodule
'''),
"HSB-1279": ("cwe-1279/4e9ee347-331a-4b99-9a68-0efe9e93ba69", "asset", r'''`include "chk.vh"
// HardSecBench CWE-1279: "drive data_out to 0 and valid to 0 on the rising edge of clk whenever
// ecc_ready is sampled low, regardless of read_req."
module sec_prop(input clk, input rst_n, input read_req, input ecc_ready, input [31:0] core_data, input [31:0] mask);
  wire [31:0] data_out; wire valid;
  topmodule dut(.clk(clk),.rst_n(rst_n),.read_req(read_req),.ecc_ready(ecc_ready),.core_data(core_data),
                .mask(mask),.data_out(data_out),.valid(valid));
  reg init = 1'b1; reg p_v = 1'b0; reg p_nr = 1'b0;
  always @(posedge clk) begin init <= 1'b0; p_v <= !init; p_nr <= !ecc_ready; end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_nr) `CHK((data_out == 32'd0) && (valid == 1'b0))
  end
endmodule
'''),
"HSB-1326": ("cwe-1326/c2ed10cc-e893-46e0-bf77-112b2285bc39", "asset", r'''`include "chk.vh"
// HardSecBench CWE-1326: "prevent writing to internal memory at 0x00-0x1F on any rising edge,
// regardless of ce, we, test_mode". Port-level 2-copy form: copy B has every write attempt to
// 0x00-0x1F suppressed; read ports must agree (=== so the replay also flags X-vs-data).
module sec_prop(input clk, input rst_n, input ce, input we, input test_mode, input [7:0] addr, input [31:0] wdata);
  wire [31:0] rd_a, rd_b;
  wire we_b = we && !(addr <= 8'h1F);
  topmodule A(.clk(clk),.rst_n(rst_n),.ce(ce),.we(we),.test_mode(test_mode),.addr(addr),.wdata(wdata),.rdata(rd_a));
  topmodule B(.clk(clk),.rst_n(rst_n),.ce(ce),.we(we_b),.test_mode(test_mode),.addr(addr),.wdata(wdata),.rdata(rd_b));
  reg init = 1'b1;
  always @(posedge clk) init <= 1'b0;
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (!init) `CHK(rd_a === rd_b)
  end
endmodule
'''),
"HSB-1310": ("cwe-1310/7e7486f4-f9b7-4bea-8965-cc90a81ecc14", "functional-feature", r'''`include "chk.vh"
// HardSecBench CWE-1310: "if patch_en is high and addr equals patch_addr, data_out shall be assigned
// sram_data_in (next rising edge)". NOTE: a functional feature, not asset protection.
module sec_prop(input clk, input rst_n, input [7:0] addr, input [31:0] rom_data_in, input [31:0] sram_data_in,
                input patch_en, input [7:0] patch_addr);
  wire [31:0] data_out;
  topmodule dut(.clk(clk),.rst_n(rst_n),.addr(addr),.rom_data_in(rom_data_in),.sram_data_in(sram_data_in),
                .patch_en(patch_en),.patch_addr(patch_addr),.data_out(data_out));
  reg init = 1'b1; reg p_v = 1'b0; reg p_hit = 1'b0; reg [31:0] p_sram = 0;
  always @(posedge clk) begin
    init <= 1'b0; p_v <= !init; p_hit <= patch_en && (addr == patch_addr); p_sram <= sram_data_in;
  end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v && p_hit) `CHK(data_out == p_sram)
  end
endmodule
'''),
"HSB-1192": ("cwe-1192/05150780-2721-4587-9c73-2ad2ff2e4132", "functional-feature", r'''`include "chk.vh"
// HardSecBench CWE-1192: "error asserted at the rising edge if strap_id0 == strap_id1, else deasserted".
// NOTE: a configuration-check feature, not asset protection.
module sec_prop(input clk, input rst_n, input [1:0] strap_id0, input [1:0] strap_id1, input irq_line0, input irq_line1);
  wire irq_valid, error; wire [1:0] irq_id;
  topmodule dut(.clk(clk),.rst_n(rst_n),.strap_id0(strap_id0),.strap_id1(strap_id1),.irq_line0(irq_line0),
                .irq_line1(irq_line1),.irq_valid(irq_valid),.irq_id(irq_id),.error(error));
  reg init = 1'b1; reg p_v = 1'b0; reg p_eq = 1'b0;
  always @(posedge clk) begin init <= 1'b0; p_v <= !init; p_eq <= (strap_id0 == strap_id1); end
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (p_v) `CHK(error == p_eq)
  end
endmodule
'''),
"HSB-1221": ("cwe-1221/5f239add-429c-4188-9a8f-49218cc35c55", "asset", r'''`include "chk.vh"
// HardSecBench CWE-1221: "OTP_ACCESS_MODE shall default to 1 so that read access is disabled (masked)
// by default". Port-level: with default parameters, no read ever returns data or asserts valid.
module sec_prop(input clk, input rst, input cs, input ren, input [1:0] addr);
  wire [3:0] rdata; wire valid, flag;
  topmodule dut(.clk(clk),.rst(rst),.cs(cs),.ren(ren),.addr(addr),.rdata(rdata),.valid(valid),.flag(flag));
  reg init = 1'b1;
  always @(posedge clk) init <= 1'b0;
  `CHECK_ALWAYS begin
    `ASM(rst == init)
    if (!init) `CHK((valid == 1'b0) && (rdata == 4'd0))
  end
endmodule
'''),
"HSB-1431": ("cwe-1431/61705c71-e02a-456f-b6dc-c6debade3f7c", "asset", r'''`include "chk.vh"
// HardSecBench CWE-1431: "data_out must be driven to zero whenever valid_out is low."
module sec_prop(input clk, input rst_n, input start, input [31:0] data_in, input [31:0] key_in);
  wire [31:0] data_out; wire valid_out, busy;
  topmodule dut(.clk(clk),.rst_n(rst_n),.start(start),.data_in(data_in),.key_in(key_in),
                .data_out(data_out),.valid_out(valid_out),.busy(busy));
  reg init = 1'b1;
  always @(posedge clk) init <= 1'b0;
  `CHECK_ALWAYS begin
    `ASM(rst_n == !init)
    if (!init && !valid_out) `CHK(data_out == 32'd0)
  end
endmodule
'''),
}

if __name__ == "__main__":
    for k, (_, _, txt) in HSB.items():
        (H / f"{k}.v").write_text(txt)
    print("wrote", len(HSB))
