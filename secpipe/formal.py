"""Bounded formal checking (Yosys SAT) of a `sec_prop` harness against a candidate design, non-vacuity
checks, and independent counterexample replay in Icarus Verilog.

Yosys binary: env SECPIPE_YOSYS, else native `yosys` if on PATH, else `yowasp-yosys` (pip).
"""
import os, re, shutil, subprocess, tempfile, pathlib

CHK = pathlib.Path(__file__).resolve().parent / "chk.vh"


def _yosys():
    return os.environ.get("SECPIPE_YOSYS") or shutil.which("yosys") or shutil.which("yowasp-yosys") or "yowasp-yosys"


def _write(td, name, text):
    p = pathlib.Path(td) / name
    p.write_text(text)
    return p


def check(design_src, harness_src, depth=20, timeout=600):
    """-> {'verdict': 'proved_bmc'|'cex'|'error'|'timeout', 'trace': [ {input: bits} per cycle ], 'log': str}"""
    with tempfile.TemporaryDirectory() as td:
        shutil.copy(CHK, td)
        _write(td, "dut.v", design_src)
        _write(td, "h.v", harness_src)
        script = ("read_verilog -sv -formal -D FORMAL dut.v h.v; prep -top sec_prop; chformal -lower; "
                  "async2sync; flatten; memory -nomap; memory_map; opt -fast; "
                  f"sat -seq {depth} -prove-asserts -set-assumes -set-init-zero -show-inputs")
        try:
            cp = subprocess.run([_yosys(), "-p", script], cwd=td, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return {"verdict": "timeout"}
        out = cp.stdout + cp.stderr
    if "SAT proof finished - no model found: SUCCESS!" in out:
        return {"verdict": "proved_bmc", "depth": depth}
    if "SAT proof finished - model found: FAIL!" in out:
        return {"verdict": "cex", "trace": _parse_trace(out), "depth": depth}
    return {"verdict": "error", "log": out[-3000:]}


def _parse_trace(out):
    trace = {}
    for m in re.finditer(r"^\s+(\d+)\s+\\(\w+)\s+\S+\s+\S+\s+([01xz]+)\s*$", out, re.M):
        step, sig, b = int(m.group(1)), m.group(2), m.group(3)
        trace.setdefault(step, {})[sig] = b.replace("x", "0").replace("z", "0")
    return [trace[k] for k in sorted(trace)]


def _check_spans(harness_src):
    spans = []
    for m in re.finditer(r"`CHK\(", harness_src):
        i, d = m.end(), 1
        while d:
            d += {"(": 1, ")": -1}.get(harness_src[i], 0); i += 1
        spans.append((m.start(), i))
    return spans


def vacuity(design_src, harness_src, depth=20, timeout=600):
    """For each CHK in the harness: is its guard reachable on this design within `depth` cycles?
    Implemented by replacing that one CHK with CHK(1'b0) and asking for a counterexample."""
    res = []
    for a, b in _check_spans(harness_src):
        r = check(design_src, harness_src[:a] + "`CHK(1'b0)" + harness_src[b:], depth, timeout)
        res.append(r["verdict"] == "cex")
    return res


def harness_inputs(harness_src):
    """Input ports of sec_prop -> width."""
    m = re.search(r"module\s+sec_prop\s*\((.*?)\);", harness_src, re.S)
    ports, cur_w, cur_dir = {}, 1, None
    for seg in re.sub(r"//[^\n]*", "", m.group(1)).split(","):
        seg = seg.strip()
        pm = re.match(r"(input|output)?\s*(?:wire|reg)?\s*(\[(\d+):(\d+)\])?\s*(\w+)$", seg)
        if not pm:
            continue
        if pm.group(1):
            cur_dir = pm.group(1); cur_w = int(pm.group(3)) - int(pm.group(4)) + 1 if pm.group(2) else 1
        elif pm.group(2):
            cur_w = int(pm.group(3)) - int(pm.group(4)) + 1
        if cur_dir == "input":
            ports[pm.group(5)] = cur_w
    return ports


def replay(design_src, harness_src, trace, watch=(), timeout=120):
    """Drive sec_prop in Icarus with `trace`; checks fire at each rising edge (pre-edge values).
    -> {'violated': bool, 'assume_broken': bool, 'log': str, 'tb': str, 'table': [dict per cycle]}"""
    ports = harness_inputs(harness_src)
    L = ["`timescale 1ns/1ps", "module replay_tb;"]
    for p, w in ports.items():
        L.append(f"  reg [{w-1}:0] {p};" if w > 1 else f"  reg {p};")
    L.append("  sec_prop h(" + ", ".join(f".{p}({p})" for p in ports) + ");")
    show = [p for p in ports if p != "clk"] + list(watch)
    fmt = " ".join(f"{n}=%h" for n in show)
    args = ", ".join(n if n in ports else f"h.{n}" for n in show)
    L.append("  integer cyc = 0;")
    if "clk" in ports:
        L.append(f'  always @(posedge clk) begin $display("[CYC] %0d t=%0t {fmt}", cyc, $time{", " + args if args else ""}); cyc = cyc + 1; end')
    L.append("  initial begin")
    if "clk" in ports:
        L.append("    clk = 1'b0;")
    for k, step in enumerate(trace):
        L.append(f"    #2;  // cycle {k}")
        for p, v in step.items():
            if p in ports and p != "clk":
                L.append(f"    {p} = {len(v)}'b{v};")
        L += ["    #3 clk = 1'b1;", "    #5 clk = 1'b0;"] if "clk" in ports else ["    #8;"]
    L += ["    #2 $finish;", "  end", "endmodule"]
    tb = "\n".join(L)
    with tempfile.TemporaryDirectory() as td:
        shutil.copy(CHK, td)
        tbp = _write(td, "replay_tb.v", tb); hp = _write(td, "h.v", harness_src); dp = _write(td, "dut.v", design_src)
        ob = os.path.join(td, "r.out")
        cp = subprocess.run(["iverilog", "-g2012", "-I", td, "-o", ob, str(tbp), str(hp), str(dp)],
                            capture_output=True, text=True, timeout=timeout)
        if cp.returncode != 0:
            return {"violated": False, "assume_broken": False, "error": cp.stdout + cp.stderr, "tb": tb}
        vp = subprocess.run(["vvp", "-n", ob], capture_output=True, text=True, timeout=timeout)
    log = vp.stdout + vp.stderr
    table, t2cyc = [], {}
    for line in log.splitlines():
        if line.startswith("[CYC]"):
            parts = line.split()[1:]
            row = {"cycle": int(parts[0])}
            for kv in parts[1:]:
                k, _, v = kv.partition("=")
                row[k] = v
            t2cyc[row.pop("t")] = row["cycle"]
            table.append(row)
    viol_cycles = sorted({t2cyc.get(m.group(1), -1) for m in re.finditer(r"\[SECVIOL\].*?t=(\d+)", log)})
    return {"violated": "[SECVIOL]" in log, "assume_broken": "[ASMVIOL]" in log, "log": log[-3000:], "tb": tb,
            "table": table, "violation_cycles": viol_cycles}
