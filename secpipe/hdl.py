"""Minimal Verilog header utilities (ANSI-style `module topmodule (...)` port lists)."""
import re

# Every keyword needs a word boundary: a port named reg_write, wire_sel, logical, signed_val or (in a continuation
# segment) input_valid is not the keyword followed by the rest of the name (tests/test_ports.py).
_PORT_RE = re.compile(r"(?:(input|output|inout)\b)?\s*(?:(?:wire|reg|logic)\b)?\s*(?:signed\b\s*)?"
                      r"(\[(\d+)\s*:\s*(\d+)\])?\s*(\w+)\s*(\[.*\])?$", re.S)


def ports(src, module="topmodule"):
    """Return (inputs, outputs) as ordered {name: width}. Unpacked-array ports are reported with
    width=None (not supported by the formal flow)."""
    m = re.search(rf"\bmodule\s+{module}\b", src)
    if not m:
        raise ValueError(f"module {module} not found")
    hdr = src[m.end():]
    hdr = hdr[hdr.index("(") + 1:]
    depth, end = 1, 0
    for i, ch in enumerate(hdr):
        depth += {"(": 1, ")": -1}.get(ch, 0)
        if depth == 0:
            end = i
            break
    hdr = re.sub(r"//[^\n]*", "", hdr[:end])
    hdr = re.sub(r"/\*.*?\*/", "", hdr, flags=re.S)
    ins, outs, cur, cw = {}, {}, None, 1
    for seg in hdr.split(","):
        seg = seg.strip()
        if not seg:
            continue
        pm = _PORT_RE.match(seg)
        if not pm:
            continue
        if pm.group(1):
            cur = pm.group(1)
            cw = int(pm.group(3)) - int(pm.group(4)) + 1 if pm.group(2) else 1
        elif pm.group(2):
            cw = int(pm.group(3)) - int(pm.group(4)) + 1
        w = None if pm.group(6) else cw
        (ins if cur == "input" else outs)[pm.group(5)] = w
    return ins, outs


def decl(name, w, kind="input"):
    return f"{kind} [{w-1}:0] {name}" if w and w > 1 else f"{kind} {name}"


def wire(name, w):
    return f"  wire [{w-1}:0] {name};" if w and w > 1 else f"  wire {name};"


def reg(name, w, init="0"):
    return f"  reg [{w-1}:0] {name} = {init};" if w and w > 1 else f"  reg {name} = {init};"


def detect_reset(ins):
    """(port, active_high) for the reset input, or (None, None)."""
    for n in ins:
        if n.lower() in ("rst_n", "rstn", "reset_n", "resetn", "rst_ni", "arst_n"):
            return n, False
    for n in ins:
        if n.lower() in ("rst", "reset", "arst", "rst_i"):
            return n, True
    return None, None
