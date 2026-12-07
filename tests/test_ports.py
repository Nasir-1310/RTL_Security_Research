"""Regression tests for the port parsers (asked for by the independent reviewer, response of 7 December 2026).

Until 7 December 2026 the replay read the harness port `reg_write` as the keyword `reg` followed by `_write`
(secpipe.formal.harness_inputs), so no counterexample of HardSecBench cwe-1209 could replay and its designs had no
verdict. The parser of module headers (secpipe.hdl.ports, also used by secpipe.monitor) and the one of the mutation
miters (secpipe.mutate.ports) had the same gap; they only read golden designs, which all pass gate G1, so it reached no
verdict. These tests parse port names that begin with a keyword in every declaration style, and replay a counterexample
end to end through a harness whose ports carry such names.

  python tests/test_ports.py        (or pytest)
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from secpipe import formal, hdl, monitor, mutate, spec  # noqa: E402

NAMES = ["reg_write", "regular", "wire_sel", "wired", "logic_en", "logical", "signed_val", "input_valid",
         "output_en", "inout_x", "integer_x", "in_x"]
STYLES = ["input {n}", "input wire {n}", "input reg {n}", "input logic {n}", "input [7:0] {n}",
          "input wire [7:0] {n}", "input wire signed [7:0] {n}"]


def _module(decls):
    return "module topmodule(" + ", ".join(decls) + ");\nendmodule\n"


def test_module_header_parsers():
    for style in STYLES:
        src = _module([style.format(n=n) for n in NAMES] + ["output wire wire_out", "output reg [3:0] regular_out"])
        ins, outs = hdl.ports(src)
        assert list(ins) == NAMES and list(outs) == ["wire_out", "regular_out"], (style, ins, outs)
        assert [n for d, n, _ in monitor.ports_in_order(src) if d == "input"] == NAMES, style
        if "signed" not in style:                       # the miter parser reads unsigned ports only
            mi, mo = mutate.ports(src)
            assert list(mi) == NAMES and list(mo) == ["wire_out", "regular_out"], (style, mi, mo)
    # continuation segments: direction, net type and width of the previous declaration apply
    src = _module(["input wire [3:0] a"] + NAMES + ["output wire y"])
    ins, outs = hdl.ports(src)
    assert list(ins) == ["a"] + NAMES and set(ins.values()) == {4} and list(outs) == ["y"], (ins, outs)
    mi, _ = mutate.ports(src)
    assert list(mi) == ["a"] + NAMES, mi


def test_harness_parser():
    for style in ("input {n}", "input [7:0] {n}", "input wire {n}", "input reg [3:0] {n}"):
        h = "module sec_prop(input clk, " + ", ".join(style.format(n=n) for n in NAMES) + ");\nendmodule\n"
        assert list(formal.harness_inputs(h)) == ["clk"] + NAMES, style
    h = "module sec_prop(input clk, input [3:0] a, " + ", ".join(NAMES) + ");\nendmodule\n"
    ins = formal.harness_inputs(h)
    assert list(ins) == ["clk", "a"] + NAMES and all(ins[n] == 4 for n in ["a"] + NAMES), ins


# end to end: a golden design whose input names begin with keywords (some in continuation segments), an integrity
# check compiled from it, and a design that also writes without the select input
GOLDEN = """module topmodule(input wire clk, rst_n, reg_write, wire_sel, input_valid, regular,
                 input wire [3:0] logic_en, output reg [3:0] q);
  always @(posedge clk or negedge rst_n)
    if (!rst_n) q <= 4'd0;
    else if (reg_write && wire_sel && input_valid && regular) q <= logic_en;
endmodule
"""
BAD = GOLDEN.replace("reg_write && wire_sel && input_valid", "reg_write && input_valid")
CHECK = {"name": "only_selected_writes", "strength": "narrow", "template": "integrity", "protected": ["q"],
         "allowed": "reg_write && wire_sel && input_valid && regular"}
SPEC = {"task_id": "tests/ports", "depth": 8, "obligation_nl": "q changes only after a selected, valid write",
        "checks": [CHECK]}


def test_replay_with_keyword_prefixed_ports():
    assert BAD != GOLDEN
    h = spec.compile_check(SPEC, CHECK, GOLDEN)
    assert list(formal.harness_inputs(h)) == ["clk", "rst_n", "reg_write", "wire_sel", "input_valid", "regular",
                                              "logic_en"], h
    g = formal.check(GOLDEN, h, depth=8)
    assert g["verdict"] == "proved_bmc", g["log"][-3000:]
    b = formal.check(BAD, h, depth=8)
    assert b["verdict"] == "cex", b["log"][-3000:]
    rb = formal.replay(BAD, h, b["trace"])
    assert rb["violated"] and not rb["assume_broken"], rb["log"][-3000:]
    rg = formal.replay(GOLDEN, h, b["trace"])
    assert not rg["violated"] and not rg["assume_broken"], rg["log"][-3000:]


if __name__ == "__main__":
    test_module_header_parsers()
    test_harness_parser()
    print("parsers: ok")
    test_replay_with_keyword_prefixed_ports()
    print("replay with keyword-prefixed ports: ok")
