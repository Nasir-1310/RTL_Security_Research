"""Bounded formal check of a security harness (module `sec_prop`) against a candidate design,
using YoWASP Yosys' built-in SAT engine, plus independent replay of any counterexample in Icarus.

Verdicts: 'proved_bmc' (no violation within `depth` cycles from reset), 'cex' (violation found),
'error' (tool/elaboration problem). Every 'cex' is replayed in Icarus; only replay-confirmed
counterexamples count as security violations in the audit.
"""
import os, re, subprocess, tempfile, pathlib, shutil

HARNESS_DIR = pathlib.Path(__file__).parent / "harness"
YOSYS = shutil.which("yowasp-yosys") or "yowasp-yosys"


def _ports(harness_path):
    """Input ports of sec_prop (name -> width) parsed from its ANSI header."""
    txt = pathlib.Path(harness_path).read_text()
    hdr = txt[txt.index("module sec_prop"):txt.index(");", txt.index("module sec_prop"))]
    hdr = hdr[hdr.index("(") + 1:]
    ports, cur_w, cur_dir = {}, 1, None
    for seg in hdr.split(","):
        seg = re.sub(r"//.*", "", seg).strip()
        m = re.match(r"(input|output)?\s*(?:wire|reg)?\s*(\[(\d+):(\d+)\])?\s*(\w+)$", seg)
        if not m:
            continue
        if m.group(1):
            cur_dir = m.group(1)
            cur_w = int(m.group(3)) - int(m.group(4)) + 1 if m.group(2) else 1
        elif m.group(2):
            cur_w = int(m.group(3)) - int(m.group(4)) + 1
        if cur_dir == "input":
            ports[m.group(5)] = cur_w
    return ports


def formal_check(design, harness, depth=20, timeout=600, extra_read=""):
    design, harness = pathlib.Path(design).resolve(), pathlib.Path(harness).resolve()
    with tempfile.TemporaryDirectory() as td:
        shutil.copy(HARNESS_DIR / "chk.vh", td)
        shutil.copy(design, os.path.join(td, "dut.v"))
        shutil.copy(harness, os.path.join(td, "h.v"))
        script = ("read_verilog -sv -formal -D FORMAL dut.v h.v; prep -top sec_prop; chformal -lower; "
                  "async2sync; flatten; memory -nomap; memory_map; opt -fast; "
                  f"sat -seq {depth} -prove-asserts -set-assumes -set-init-zero -show-inputs")
        try:
            cp = subprocess.run([YOSYS, "-p", script], cwd=td, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return {"verdict": "timeout"}
        out = cp.stdout + cp.stderr
        if "ERROR" in out:
            return {"verdict": "error", "log": out[-2000:]}
        if "SAT proof finished - no model found: SUCCESS!" in out:
            return {"verdict": "proved_bmc", "depth": depth}
        if "SAT proof finished - model found: FAIL!" in out:
            return {"verdict": "cex", "trace": _parse_trace(out), "depth": depth}
        return {"verdict": "error", "log": out[-2000:]}


def vacuity_check(design, harness, depth=20, timeout=900):
    """Non-vacuity: for each `CHK(...)` in the harness, replace that one check by `CHK(1'b0)`.
    The SAT engine must then find a trace, i.e. the guard of that check is reachable within
    `depth` cycles on this design. Returns list of (check_index, reachable_bool)."""
    txt = pathlib.Path(harness).read_text()
    idx = [m.start() for m in re.finditer(r"`CHK\(", txt)]
    out = []
    for k, pos in enumerate(idx):
        # find matching paren of this CHK(
        i, depth_p = pos + len("`CHK("), 1
        while depth_p:
            depth_p += {"(": 1, ")": -1}.get(txt[i], 0); i += 1
        mod = txt[:pos] + "`CHK(1'b0)" + txt[i:]
        with tempfile.TemporaryDirectory() as td:
            hp = pathlib.Path(td) / "hv.v"; hp.write_text(mod)
            r = formal_check(design, hp, depth=depth, timeout=timeout)
        out.append((k, r["verdict"] == "cex"))
    return out


def _parse_trace(out):
    """Parse the -show-inputs table: '  <step> \\<sig> <dec> <hex> <bin>'."""
    trace = {}
    for m in re.finditer(r"^\s+(\d+)\s+\\(\w+)\s+\S+\s+\S+\s+([01xz]+)\s*$", out, re.M):
        step, sig, b = int(m.group(1)), m.group(2), m.group(3)
        trace.setdefault(step, {})[sig] = b.replace("x", "0").replace("z", "0")
    return [trace[k] for k in sorted(trace)]


def replay(design, harness, trace, timeout=60):
    """Drive sec_prop in Icarus with the counterexample inputs; return True iff the
    simulation-side checker reports a violation ([SECVIOL]) and no assumption is broken."""
    design, harness = pathlib.Path(design).resolve(), pathlib.Path(harness).resolve()
    ports = _ports(harness)
    lines = ["`timescale 1ns/1ps", "module replay_tb;"]
    for p, w in ports.items():
        lines.append(f"  reg [{w-1}:0] {p};" if w > 1 else f"  reg {p};")
    lines.append("  sec_prop h(" + ", ".join(f".{p}({p})" for p in ports) + ");")
    lines.append("  initial begin")
    has_clk = "clk" in ports
    if has_clk:
        lines.append("    clk = 1'b0;")
    for k, step in enumerate(trace):
        t0 = 10 * k
        lines.append(f"    #2;  // step {k+1}: inputs at t={t0+2}, check+update at posedge t={t0+5}")
        for p, v in step.items():
            if p in ports and p != "clk":
                lines.append(f"    {p} = {len(v)}'b{v};")
        if has_clk:
            lines += ["    #3 clk = 1'b1;", "    #5 clk = 1'b0;"]
        else:
            lines += ["    #3;", "    #5;"]
    lines += ["    #2 $finish;", "  end", "endmodule"]
    with tempfile.TemporaryDirectory() as td:
        shutil.copy(HARNESS_DIR / "chk.vh", td)
        tb = os.path.join(td, "replay_tb.v")
        pathlib.Path(tb).write_text("\n".join(lines))
        out_bin = os.path.join(td, "r.out")
        cp = subprocess.run(["iverilog", "-g2012", "-I", td, "-o", out_bin, tb, str(harness), str(design)],
                            capture_output=True, text=True, timeout=timeout)
        if cp.returncode != 0:
            return {"confirmed": False, "error": cp.stdout + cp.stderr}
        vp = subprocess.run(["vvp", "-n", out_bin], capture_output=True, text=True, timeout=timeout)
        o = vp.stdout + vp.stderr
        return {"confirmed": ("[SECVIOL]" in o) and ("[ASMVIOL]" not in o), "log": o[-1500:], "tb": "\n".join(lines)}
