"""Obligation specs -> formal harnesses.

A spec is a JSON document describing one benchmark task and its security obligations:

{
  "task_id": "SecRTL-Gen/CWE-226/1",
  "bench": "secrtl" | "hsb",
  "case": "CWE-226/1"  (secrtl)  |  "cwe-1316/<uuid>" (hsb),
  "cwe": "CWE-226",
  "depth": 20,
  "reset": {"port": "rst_n", "active_high": false}   (optional; auto-detected),
  "obligation_nl": "natural-language statement of the obligation (used in prompts/feedback)",
  "checks": [ {"name": ..., "strength": "narrow"|"broad", "template": ..., <template params>} ]
}

Templates (expressions are Verilog over DUT port names; `defs` adds helper wires):
  integrity       protected:[outs], allowed:expr    -> outs change only in the cycle after `allowed`
  deny_unchanged  protected:[outs], denied:expr     -> outs unchanged in the cycle after `denied`
                  settle:k (default 0): the guard must also have held in the k cycles before, so an output register
                  that lags the protected state by up to k cycles is not reported (the obligation concerns the state);
                  or_zero:true: the output may also become zero (a denied access may clear a data output)
  next_implies    if:expr, then:expr                -> if `if` held in the previous cycle, `then` holds now
  always          when:expr, then:expr              -> in every post-reset cycle, when -> then
  ni              secret:[ins], observe:[outs], window_until:expr, window_inclusive:bool,
                  observe_when:expr (default: window closed)
                  2-copy non-interference: copies A/B get identical inputs except `secret` inputs,
                  which may differ while the secret window is open (until `window_until` first
                  holds; A-copy outputs are named <out>_a, B-copy <out>_b). When `observe_when`
                  holds, all `observe` outputs must be equal across copies. observe_delay:k compares
                  only from k cycles after the window closed (multi-cycle wipe protocols).
  shadow          write:expr, wdata:expr, read:expr, rdata:out, init:expr
                  -> a shadow register follows authorized writes only; the cycle after an authorized read,
                     `rdata` must equal the shadow (so unauthorized writes cannot have changed the hidden state)
  custom          harness: path to a hand-written sec_prop harness (relative to specs dir)

Checks may carry "strength": "path" with "family": "A"|"B": single-attack-path checks split into two disjoint
property families (P_A may be used as feedback, P_B is held out).
A check with "strength": "behaviour" documents behaviour of the golden design that is not a security obligation
(for example that an authorized write leaves the read-data output unchanged); it is not evaluated and never enters a
verdict. "rev" (default 1) is the revision of a specification; revision 2 is the adjudicated oracle (specs/ADJUDICATION.md).

Every generated harness uses module name `sec_prop`, asserts reset only in cycle 1, and uses the
CHK/ASM macros of chk.vh so that the same text serves the formal engine and the Icarus replay.
"""
import json, pathlib
from . import hdl

ROOT = pathlib.Path(__file__).resolve().parent
SPECS = ROOT.parent / "specs"


def load(path):
    s = json.loads(pathlib.Path(path).read_text())
    s["_path"] = str(pathlib.Path(path).resolve())
    return s


def all_specs(bench=None):
    for p in sorted(SPECS.glob("*/*.json")):
        s = load(p)
        if bench is None or s["bench"] == bench:
            yield s


def _reset(spec, ins):
    r = spec.get("reset")
    if r:
        return r["port"], r["active_high"]
    return hdl.detect_reset(ins)


def _asm_reset(port, active_high):
    if port is None:
        return ""
    return f"    `ASM({port} == {'init' if active_high else '!init'})"


def _defs(check):
    return "".join(f"  wire {('['+str(w-1)+':0] ') if w > 1 else ''}{n} = {e};\n"
                   for n, (w, e) in ((n, (v[0], v[1]) if isinstance(v, list) else (1, v))
                                     for n, v in check.get("defs", {}).items()))


def compile_check(spec, check, golden_src):
    t = check["template"]
    if t == "custom":
        return (pathlib.Path(spec["_path"]).parent / check["harness"]).read_text()
    ins, outs = hdl.ports(golden_src)
    if any(w is None for w in list(ins.values()) + list(outs.values())):
        raise NotImplementedError("unpacked-array ports are not supported by the formal flow")
    rport, rhigh = _reset(spec, ins)
    clk_decl = [] if "clk" in ins else ["input clk"]
    head = ['`include "chk.vh"', f"// {spec['task_id']} :: {check['name']} ({check.get('strength','narrow')}, template={t})",
            f"// {spec.get('obligation_nl','')}"]
    if t == "ni":
        sec = check["secret"]
        pl = clk_decl + [hdl.decl(n, w) for n, w in ins.items() if n not in sec]
        pl += [hdl.decl(f"{n}_a", ins[n]) for n in sec] + [hdl.decl(f"{n}_b", ins[n]) for n in sec]
        L = head + ["module sec_prop(" + ", ".join(pl) + ");"]
        L += [hdl.wire(f"{o}_{c}", w) for o, w in outs.items() for c in "ab"]
        L.append("  reg init = 1'b1; reg win_closed = 1'b0;")
        dly = int(check.get("observe_delay", 0))      # compare outputs only `dly` cycles after the window closed
        if dly:
            L.append(f"  reg [{dly - 1}:0] win_dly = 0; wire win_closed_d = win_dly[{dly - 1}];")
        L.append(_defs(check).rstrip("\n")) if check.get("defs") else None
        until = check["window_until"]
        L.append(f"  wire win_end_now = !init && ({until});")
        open_now = "!win_closed && !win_end_now" if not check.get("window_inclusive", False) else "!win_closed"
        L.append(f"  wire win_open = {open_now};")
        for n in sec:
            L.append(hdl.wire(f"{n}_bx", ins[n]))
            L.append(f"  assign {n}_bx = win_open ? {n}_b : {n}_a;")
        def conn(c):
            parts = []
            for n in ins:
                src = (f"{n}_a" if c == "a" else f"{n}_bx") if n in sec else n
                parts.append(f".{n}({src})")
            parts += [f".{o}({o}_{c})" for o in outs]
            return ", ".join(parts)
        L.append(f"  topmodule A({conn('a')});")
        L.append(f"  topmodule B({conn('b')});")
        L.append("  always @(posedge clk) begin init <= 1'b0; if (win_end_now) win_closed <= 1'b1;"
                 + (" win_dly <= (win_dly << 1) | win_closed;" if dly else "") + " end")
        obs = check.get("observe_when", "win_closed_d" if dly else "win_closed || win_end_now")
        eq = " && ".join(f"({o}_a == {o}_b)" for o in check["observe"])
        L += ["  `CHECK_ALWAYS begin", _asm_reset(rport, rhigh), f"    if (!init && ({obs})) `CHK({eq})", "  end", "endmodule"]
        return "\n".join(x for x in L if x is not None and x != "") + "\n"

    # single-copy templates
    pl = clk_decl + [hdl.decl(n, w) for n, w in ins.items()]
    L = head + ["module sec_prop(" + ", ".join(pl) + ");"]
    L += [hdl.wire(o, w) for o, w in outs.items()]
    L.append("  topmodule dut(" + ", ".join([f".{n}({n})" for n in ins] + [f".{o}({o})" for o in outs]) + ");")
    if check.get("defs"):
        L.append(_defs(check).rstrip("\n"))
    L.append("  reg init = 1'b1; reg p_v = 1'b0; reg p_c = 1'b0;")
    if t in ("integrity", "deny_unchanged"):
        cond = check["allowed"] if t == "integrity" else check["denied"]
        for o in check["protected"]:
            L.append(hdl.reg(f"p_{o}", outs[o]))
        upd = " ".join(f"p_{o} <= {o};" for o in check["protected"])
        guard = "!p_c" if t == "integrity" else "p_c"
        k = int(check.get("settle", 0))
        if k:           # the guard must hold in the previous k+1 cycles (history shift register p_h)
            L.append(f"  reg [{k - 1}:0] p_h = 0; reg [{k - 1}:0] p_hv = 0;")
            upd += f" p_h <= (p_h << 1) | ({guard}); p_hv <= (p_hv << 1) | p_v;"
            guard = f"{guard} && (&p_h) && (&p_hv)"
        L.append(f"  always @(posedge clk) begin init <= 1'b0; p_v <= !init; p_c <= ({cond}); {upd} end")
        alt = (lambda o: f" || ({o} == 0)") if check.get("or_zero") else (lambda o: "")
        chk = [f"    if (p_v && {guard}) `CHK(({o} == p_{o}){alt(o)})" for o in check["protected"]]
    elif t == "next_implies":
        L.append(f"  always @(posedge clk) begin init <= 1'b0; p_v <= !init; p_c <= ({check['if']}); end")
        chk = [f"    if (p_v && p_c) `CHK({check['then']})"]
    elif t == "shadow":
        w = outs[check["rdata"]]
        L.append(hdl.reg("shadow", w, init=check.get("init", "0")))
        L.append(hdl.reg("p_s", w))
        L.append(f"  always @(posedge clk) begin init <= 1'b0; p_v <= !init; p_c <= !init && ({check['read']}); p_s <= shadow; "
                 f"if (!init && ({check['write']})) shadow <= ({check['wdata']}); end")
        chk = [f"    if (p_v && p_c) `CHK({check['rdata']} == p_s)"]
        if check.get("comb_read"):          # combinational read port: compare in the same cycle
            chk = [f"    if (!init && ({check['read']})) `CHK({check['rdata']} == shadow)"]
    elif t == "always":
        L.append("  always @(posedge clk) begin init <= 1'b0; p_v <= !init; end")
        when = check.get("when", "1'b1")
        chk = [f"    if (!init && ({when})) `CHK({check['then']})"]
    else:
        raise ValueError(f"unknown template {t}")
    L += ["  `CHECK_ALWAYS begin", _asm_reset(rport, rhigh), *chk, "  end", "endmodule"]
    return "\n".join(x for x in L if x) + "\n"


def harness_watch(harness_text):
    """Names of wires declared in a harness (used to print observed values in counterexamples)."""
    import re
    names = []
    for m in re.finditer(r"^\s*wire\s*(?:\[[^\]]*\])?\s*([^;=]+);", harness_text, re.M):
        names += [n.strip() for n in m.group(1).split(",") if n.strip()]
    return names
