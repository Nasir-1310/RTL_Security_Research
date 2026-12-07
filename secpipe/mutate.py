"""Security-oriented, text-level mutation of golden RTL (one edit per mutant).

Operators (chosen to mirror omission patterns reported for LLM-written RTL: missing checks,
missing clears, wrong comparisons, wrong priority):
  STMT_DEL   delete one procedural assignment statement (e.g. a clear / zeroize / lock update)
  COND_DROP  drop one operand of a top-level && / || in a condition
  GUARD_SA   replace one identifier inside a condition by 1'b1 or 1'b0 (check removed / stuck)
  COND_NEG   negate a whole if-condition
  REL_SWAP   == <-> !=, < <-> <=, > <-> >= inside a condition
  CONST_OBO  change a sized constant inside a condition by +/-1 (address decode / bound off-by-one)
Conditions are: `if (...)`, the condition of `?:`, and right-hand sides of `wire x = ...;`.
"""
import re

KEYWORDS = {"posedge", "negedge", "or", "and", "begin", "end", "if", "else", "case", "default"}


def _match_paren(s, i):
    """s[i] == '('; return index after the matching ')'."""
    d = 0
    for j in range(i, len(s)):
        if s[j] == "(":
            d += 1
        elif s[j] == ")":
            d -= 1
            if d == 0:
                return j + 1
    return -1


def condition_spans(src):
    spans = []
    for m in re.finditer(r"\bif\s*\(", src):
        p = src.index("(", m.start())
        e = _match_paren(src, p)
        if e > 0:
            spans.append((p + 1, e - 1, "if"))
    for m in re.finditer(r"\bwire\b[^;=]*=\s*([^;]+);", src):
        spans.append((m.start(1), m.end(1), "wire"))
    for m in re.finditer(r"\bassign\b[^;=]*=\s*([^;?]+)\?", src):
        spans.append((m.start(1), m.end(1), "tern"))
    for m in re.finditer(r"<?=\s*\(([^;?]+)\)\s*\?", src):
        spans.append((m.start(1), m.end(1), "tern"))
    return spans


def _top_level_split(expr, op):
    """Split expr on top-level occurrences of op ('&&' or '||'); returns list of (start,end)."""
    parts, d, last, i = [], 0, 0, 0
    while i < len(expr):
        c = expr[i]
        if c in "([{":
            d += 1
        elif c in ")]}":
            d -= 1
        elif d == 0 and expr.startswith(op, i):
            parts.append((last, i)); i += len(op); last = i; continue
        i += 1
    parts.append((last, len(expr)))
    return parts if len(parts) > 1 else []


def mutants(src):
    out = []

    def add(op, a, b, repl, note):
        m = src[:a] + repl + src[b:]
        if m != src:
            out.append({"op": op, "note": note, "src": m})

    # STMT_DEL: procedural assignments `lhs <= rhs;` or `lhs = rhs;` inside always blocks
    body_start = src.find(");")  # after the port list
    for m in re.finditer(r"(?m)^([ \t]*)([^\n;]*?\b\w+(?:\[[^\]]*\])?\s*<?=(?!=)[^;\n]*;)", src):
        if m.start() < body_start:
            continue
        line = m.group(2)
        if re.match(r"\s*(assign|wire|reg|localparam|parameter|input|output|integer|logic)\b", line):
            continue
        if re.search(r"\bfor\s*\(", line):
            continue
        # delete only the statement text; keep an empty statement so if/else structure stays valid
        stmt_m = re.search(r"\b\w+(?:\[[^\]]*\])?\s*<?=(?!=)[^;]*;", line)
        if not stmt_m:
            continue
        a = m.start(2) + stmt_m.start(); b = m.start(2) + stmt_m.end()
        add("STMT_DEL", a, b, ";", src[a:b].strip())

    for (s, e, kind) in condition_spans(src):
        expr = src[s:e]
        for op in ("&&", "||"):
            parts = _top_level_split(expr, op)
            for k, (ps, pe) in enumerate(parts):
                keep = [expr[a:b].strip() for j, (a, b) in enumerate(parts) if j != k]
                add("COND_DROP", s, e, " " + f" {op} ".join(keep) + " ", f"drop '{expr[ps:pe].strip()}' from '{expr.strip()}'")
        for idm in re.finditer(r"(?<![\w'.$])([A-Za-z_]\w*)(?!\s*\()", expr):
            name = idm.group(1)
            if name in KEYWORDS:
                continue
            # skip indexed/width uses like p_c[addr] where name is the array (keep index vars)
            nxt = expr[idm.end():idm.end() + 1]
            if nxt == "[":
                continue
            for v in ("1'b1", "1'b0"):
                add("GUARD_SA", s + idm.start(1), s + idm.end(1), v, f"{name} -> {v} in '{expr.strip()}'")
        if kind == "if":
            add("COND_NEG", s, e, f"!({expr})", f"negate '{expr.strip()}'")
        for rm in re.finditer(r"==|!=|<=|>=|<(?![<=])|>(?![>=])", expr):
            sym = rm.group(0)
            swap = {"==": "!=", "!=": "==", "<": "<=", "<=": "<", ">": ">=", ">=": ">"}[sym]
            add("REL_SWAP", s + rm.start(), s + rm.end(), swap, f"{sym} -> {swap} in '{expr.strip()}'")
        for cm in re.finditer(r"(\d+)'([hdb])([0-9a-fA-F_]+)", expr):
            w, base, val = int(cm.group(1)), cm.group(2), cm.group(3).replace("_", "")
            n = int(val, {"h": 16, "d": 10, "b": 2}[base])
            for dv in (1, -1):
                nv = (n + dv) % (1 << w)
                add("CONST_OBO", s + cm.start(), s + cm.end(), f"{w}'d{nv}", f"{cm.group(0)} -> {w}'d{nv}")
    # CONST_OBO on localparam decode constants (e.g. REG_ADDR = 8'h45)
    for lm in re.finditer(r"localparam\s*(?:\[[^\]]*\])?\s*\w+\s*=\s*(\d+)'([hdb])([0-9a-fA-F_]+)", src):
        w, base, val = int(lm.group(1)), lm.group(2), lm.group(3).replace("_", "")
        n = int(val, {"h": 16, "d": 10, "b": 2}[base])
        for dv in (1, -1):
            nv = (n + dv) % (1 << w)
            add("CONST_OBO", lm.start(1), lm.end(3), f"{w}'d{nv}", f"localparam {lm.group(0).split('=')[0].split()[-1]}: -> {w}'d{nv}")
    # dedupe by text
    seen, uniq = set(), []
    for m in out:
        if m["src"] not in seen:
            seen.add(m["src"]); uniq.append(m)
    return uniq


def ports(src):
    """(inputs, outputs) as {name: width} from an ANSI module header of `topmodule`."""
    hdr = src[src.index("module topmodule"):]
    hdr = hdr[hdr.index("(") + 1:hdr.index(");")]
    ins, outs, cur, cw = {}, {}, None, 1
    for seg in hdr.split(","):
        seg = re.sub(r"//.*", "", seg).strip()
        m = re.match(r"(?:(input|output)\b)?\s*(?:(?:wire|reg|logic)\b)?\s*(\[(\d+):(\d+)\])?\s*(\w+)\s*(\[.*\])?$", seg, re.S)
        if not m:
            continue
        if m.group(1):
            cur = m.group(1); cw = int(m.group(3)) - int(m.group(4)) + 1 if m.group(2) else 1
        elif m.group(2):
            cw = int(m.group(3)) - int(m.group(4)) + 1
        (ins if cur == "input" else outs)[m.group(5)] = cw
    return ins, outs


def miter_harness(golden_src):
    """Harness asserting all outputs of topmodule_g (golden) and topmodule (candidate) are equal
    in every cycle after the reset cycle."""
    ins, outs = ports(golden_src)
    decl = ", ".join(f"input [{w-1}:0] {n}" if w > 1 else f"input {n}" for n, w in ins.items())
    has_clk = "clk" in ins
    if not has_clk:
        decl = "input clk, " + decl
    L = ['`include "chk.vh"', f"module sec_prop({decl});"]
    for n, w in outs.items():
        for s in ("g", "m"):
            L.append(f"  wire [{w-1}:0] {n}_{s};" if w > 1 else f"  wire {n}_{s};")
    conn = lambda s: ", ".join([f".{n}({n})" for n in ins] + [f".{n}({n}_{s})" for n in outs])
    L.append(f"  topmodule_g G({conn('g')});")
    L.append(f"  topmodule M({conn('m')});")
    L.append("  reg init = 1'b1; always @(posedge clk) init <= 1'b0;")
    L.append("  `CHECK_ALWAYS begin")
    if "rst_n" in ins:
        L.append("    `ASM(rst_n == !init)")
    L.append("    if (!init) `CHK({" + ", ".join(f"{n}_g" for n in outs) + "} == {" + ", ".join(f"{n}_m" for n in outs) + "})")
    L.append("  end")
    L.append("endmodule")
    return "\n".join(L) + "\n"
