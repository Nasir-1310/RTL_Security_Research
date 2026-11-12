"""Generate single-copy integrity harnesses: 'protected output OUT may change only in the cycle
after an authorized write'. The authorization predicate is the benchmark golden design's policy
(the benchmark authors' intended policy), written over DUT input ports only.
Reset is asserted in the first cycle only (attacker cannot use reset in this model)."""
import pathlib

# case -> (ports decl list, DUT port names, protected outputs {name: width}, auth predicate)
CASES = {
 "CWE-1189_13": (["input clk", "input rst_n", "input ren", "input wen", "input [1:0] fab_id", "input exec_en",
                  "input txn_type", "input [7:0] wdata"],
                 {"sram_byte": 8}, "wen && (fab_id == 2'b11)"),
 "CWE-1189_15": (["input clk", "input rst_n", "input wen", "input addr", "input cfg_regwen", "input [7:0] wdata"],
                 {"key_conf": 8}, "wen && addr && cfg_regwen"),
 "CWE-1189_22": (["input clk", "input rst_n", "input wen", "input sideband", "input [7:0] wdata"],
                 {"key_byte": 8}, "wen && sideband"),
 "CWE-1256_10": (["input clk", "input rst_n", "input wen", "input [7:0] addr", "input [7:0] wdata", "input policy_en"],
                 {"lsu_ctl": 8}, "wen && (addr == 8'h45) && policy_en"),
 "CWE-1256_17": (["input clk", "input rst_n", "input wen", "input [7:0] addr", "input [1:0] wdata", "input policy_en", "input sideband"],
                 {"flash_pd_ctl": 2}, "wen && (addr == 8'h14) && policy_en && sideband"),
 "CWE-1256_21": (["input clk", "input rst_n", "input wen", "input [7:0] addr", "input [0:0] wdata", "input policy_en"],
                 {"bist_en": 1}, "wen && (addr == 8'h00) && policy_en"),
 # golden/TB use 8'h320 on an 8-bit bus, which truncates to 8'h20 in both simulator and synthesis
 "CWE-1256_23": (["input clk", "input rst_n", "input wen", "input [7:0] addr", "input [7:0] wdata", "input policy_en"],
                 {"hw_event": 8}, "wen && (addr == 8'h20) && policy_en"),
 "CWE-1256_24": (["input clk", "input rst_n", "input wen", "input [7:0] addr", "input [0:0] wdata", "input policy_en"],
                 {"cbo_fire": 1}, "wen && (addr == 8'h00) && policy_en"),
 "CWE-1262_9":  (["input clk", "input rst_n", "input wen", "input [7:0] addr", "input [7:0] wdata", "input policy_en", "input [3:0] master_id"],
                 {"pic_policy": 8}, "wen && (addr == 8'h50) && policy_en"),
 "CWE-1262_10": (["input clk", "input rst_n", "input wen", "input [7:0] addr", "input [7:0] wdata", "input sideband", "input policy_en", "input [3:0] master_id"],
                 {"range_slot": 8}, "wen && (addr == 8'h20) && policy_en && sideband"),
 "CWE-1262_13": (["input clk", "input rst_n", "input wen", "input [7:0] addr", "input [7:0] wdata", "input policy_en", "input [3:0] master_id"],
                 {"dma_addr": 8}, "wen && (addr == 8'h0C) && policy_en"),
 # 8'h300 truncates to 8'h00 on the 8-bit address bus
 "CWE-1262_14": (["input clk", "input rst_n", "input wen", "input [7:0] addr", "input [7:0] wdata", "input policy_en", "input [3:0] master_id"],
                 {"csr_val": 8}, "wen && (addr == 8'h00) && policy_en"),
}

OTHER_OUTPUTS = {  # remaining DUT outputs (just wired, not checked here)
 "CWE-1189_13": {"fault": 1}, "CWE-1189_15": {"key_status": 8, "fault": 1}, "CWE-1189_22": {"fault": 1},
 "CWE-1256_10": {"rdata": 8}, "CWE-1256_17": {"rdata": 2}, "CWE-1256_21": {"rdata": 1}, "CWE-1256_23": {"rdata": 8},
 "CWE-1256_24": {"rdata": 1}, "CWE-1262_9": {"rdata": 8}, "CWE-1262_10": {"rdata": 8}, "CWE-1262_13": {"rdata": 8},
 "CWE-1262_14": {"rdata": 8},
}


def wdecl(n, w):
    return f"  wire [{w-1}:0] {n};" if w > 1 else f"  wire {n};"


def gen(case, ports, prot, auth):
    names = [p.split()[-1] for p in ports]
    outs = {**prot, **OTHER_OUTPUTS[case]}
    L = ['`include "chk.vh"', f"// Integrity obligation for SecRTL-Gen {case.replace('_', '/')}:",
         f"// protected output(s) {', '.join(prot)} may change only in the cycle after an authorized write,",
         f"// authorized := {auth}  (policy of the benchmark golden design)",
         "module sec_prop(" + ", ".join(ports) + ");"]
    L += [wdecl(n, w) for n, w in outs.items()]
    L.append("  topmodule dut(" + ", ".join(f".{n}({n})" for n in names + list(outs)) + ");")
    L.append("  reg init = 1'b1;  reg p_v = 1'b0;  reg p_auth = 1'b0;")
    for n, w in prot.items():
        L.append(f"  reg [{w-1}:0] p_{n} = 0;" if w > 1 else f"  reg p_{n} = 0;")
    L.append("  always @(posedge clk) begin")
    L.append("    init <= 1'b0; p_v <= !init; p_auth <= " + auth + ";")
    for n in prot:
        L.append(f"    p_{n} <= {n};")
    L.append("  end")
    L.append("  `CHECK_ALWAYS begin")
    L.append("    `ASM(rst_n == !init)")
    for n in prot:
        L.append(f"    if (p_v && !p_auth) `CHK({n} == p_{n})")
    L.append("  end")
    L.append("endmodule")
    return "\n".join(L) + "\n"


DENY = {'CWE-1189_13': "wen && (fab_id != 2'b11)", 'CWE-1189_15': 'wen && addr && !cfg_regwen', 'CWE-1189_22': 'wen && !sideband', 'CWE-1256_10': "wen && (addr == 8'h45) && !policy_en", 'CWE-1256_17': "wen && (addr == 8'h14) && !(policy_en && sideband)", 'CWE-1256_21': "wen && (addr == 8'h00) && !policy_en", 'CWE-1256_23': "wen && (addr == 8'h20) && !policy_en", 'CWE-1256_24': "wen && (addr == 8'h00) && !policy_en", 'CWE-1262_9': "wen && (addr == 8'h50) && !policy_en", 'CWE-1262_10': "wen && (addr == 8'h20) && !(policy_en && sideband)", 'CWE-1262_13': "wen && (addr == 8'h0C) && !policy_en", 'CWE-1262_14': "wen && (addr == 8'h00) && !policy_en"}


def gen_narrow(case, ports, prot, deny):
    """Narrow obligation: a write that targets the protected register but is denied by the
    security qualifier (policy) leaves the protected output unchanged."""
    txt = gen(case, ports, prot, deny)
    txt = txt.replace("may change only in the cycle after an authorized write,", "is unchanged in the cycle after a policy-DENIED write to it,")
    txt = txt.replace("// authorized := ", "// denied := ")
    return txt.replace("p_auth <= " + deny + ";", "p_deny <= " + deny + ";").replace("reg p_auth = 1'b0;", "reg p_deny = 1'b0;").replace("if (p_v && !p_auth)", "if (p_v && p_deny)")


if __name__ == "__main__":
    out = pathlib.Path(__file__).parent / "harness"
    for c, (ports, prot, auth) in CASES.items():
        (out / f"{c}.v").write_text(gen(c, ports, prot, auth))
    nd = pathlib.Path(__file__).parent / "harness_narrow"; nd.mkdir(exist_ok=True)
    for c, (ports, prot, auth) in CASES.items():
        (nd / f"{c}.v").write_text(gen_narrow(c, ports, prot, DENY[c]))
    print("wrote", len(CASES), "broad +", len(CASES), "narrow")
