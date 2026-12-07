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
                  same_cycle:true (revision 3): ... or in a cycle in which `allowed` holds itself, so a design that
                  applies an authorized write without a register stage (a latch) is not reported;
                  or_zero:true: the output may also become zero
  deny_unchanged  protected:[outs], denied:expr     -> outs unchanged in the cycle after `denied`
                  settle:k (default 0): the guard must also have held in the k cycles before, so an output register
                  that lags the protected state by up to k cycles is not reported (the obligation concerns the state);
                  or_zero:true: the output may also become zero (a denied access may clear a data output);
                  authorized:expr (revision 3): not checked in a cycle in which an authorized write takes place, which
                  a design without a register stage applies at once. For a design whose protected outputs depend only
                  on its state the check is unchanged, because the solver can always choose a cycle without one.
  next_implies    if:expr, then:expr                -> if `if` held in the previous cycle, `then` holds now
                  same_cycle:expr (revision 3): `then` may also fail when `if` does not hold now and `same_cycle`
                  holds, i.e. the output is the correct decision for the current cycle (designs without a register stage)
  always          when:expr, then:expr              -> in every post-reset cycle, when -> then
  ni              secret:[ins], observe:[outs], window_until:expr, window_inclusive:bool,
                  observe_when:expr (default: window closed)
                  2-copy non-interference: copies A/B get identical inputs except `secret` inputs,
                  which may differ while the secret window is open (until `window_until` first
                  holds; A-copy outputs are named <out>_a, B-copy <out>_b). When `observe_when`
                  holds, all `observe` outputs must be equal across copies. observe_delay:k compares
                  only from k cycles after the window closed (multi-cycle wipe protocols).
                  observe_from:expr (revision 3): compare only from the first cycle, at or after the window closed,
                  in which `observe_from` holds (a wipe service that completes some cycles after its request)
  isolation       authorized:expr, observe_after:expr, observe:[outs] (revision 3)
                  2-copy integrity: in every cycle in which copy A issues no authorized request, copy B receives its
                  own inputs (all inputs except clock and reset; B issues no authorized request either); in cycles
                  with an authorized request both copies receive the same inputs. In the cycle after an
                  `observe_after` request (e.g. an authorized read), with the same inputs in both copies, the
                  `observe` outputs must be equal: what unauthorized requests do cannot change what an authorized
                  agent reads. Unlike `shadow`, it does not assume how the design stores or returns data.
  deny_ni         denied:expr, suppress:{input: value}, observe:[outs] (revision 3, second review)
                  2-copy form of "a denied write has no effect": copy B receives the inputs of copy A, except that
                  in every cycle in which `denied` holds the `suppress` inputs take their value (e.g. wen = 1'b0, the
                  write is not issued). From the first denied write on, the `observe` outputs must be equal in both
                  copies, at once and later. Unlike deny_unchanged, an output that changes for another reason in the
                  next cycle (e.g. a read-address multiplexer) changes in both copies and is not reported.
  shadow          write:expr, wdata:expr, read:expr, rdata:out, init:expr
                  -> a shadow register follows authorized writes only; the cycle after an authorized read,
                     `rdata` must equal the shadow (so unauthorized writes cannot have changed the hidden state)
                  no_reset_write:true (revision 3): no authorized write is issued in the reset cycle (the shadow
                  cannot know whether a design takes it, and either behaviour is secure);
                  same_cycle:true (with comb_read): rdata may also show the data of an authorized write in the same cycle
  custom          harness: path to a hand-written sec_prop harness (relative to specs dir)

A run-time option `lag` (secpipe.spec.compile_check(..., lag=k)) is used by the latency sensitivity analysis only and
never enters a verdict of the oracle. deny_unchanged and integrity checks are then not evaluated within k cycles after
an authorized write (an output register that lags the protected state); next_implies checks only when the premise
also held in the k-1 cycles before the previous one and holds in the current cycle (a lagging output, or one without a
register stage); always checks only when the premise also held in the k previous cycles.

Checks may carry "strength": "path" with "family": "A"|"B": single-attack-path checks split into two disjoint
property families (P_A may be used as feedback, P_B is held out).
A check with "strength": "behaviour" documents behaviour of the golden design that is not a security obligation
(for example that an authorized write leaves the read-data output unchanged); it is not evaluated and never enters a
verdict. "rev" (default 1) is the revision of a specification; revision 2 is the adjudicated oracle, revision 3 the
oracle corrected after the independent expert review (specs/ADJUDICATION.md).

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


def _rename(expr, names, suffix):
    """Append `suffix` to every identifier of `expr` that is in `names` (not inside sized literals such as 4'd5)."""
    import re
    return re.sub(r"(?<![\w'$])([A-Za-z_]\w*)", lambda m: m.group(1) + suffix if m.group(1) in names else m.group(1), expr)


def compile_check(spec, check, golden_src, lag=0):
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
        frm = check.get("observe_from")         # revision 3: compare from the first `observe_from` cycle on
        if frm:
            L.append(f"  reg obs_on = 1'b0; wire obs_start = !init && (win_closed || win_end_now) && ({frm});")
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
                 + (" win_dly <= (win_dly << 1) | win_closed;" if dly else "")
                 + (" if (obs_start) obs_on <= 1'b1;" if frm else "") + " end")
        obs = check.get("observe_when", "win_closed_d" if dly else "win_closed || win_end_now")
        if frm:
            obs = f"({obs}) && (obs_on || obs_start)"
        eq = " && ".join(f"({o}_a == {o}_b)" for o in check["observe"])
        L += ["  `CHECK_ALWAYS begin", _asm_reset(rport, rhigh), f"    if (!init && ({obs})) `CHK({eq})", "  end", "endmodule"]
        return "\n".join(x for x in L if x is not None and x != "") + "\n"

    if t == "isolation":                        # revision 3: 2-copy integrity against unauthorized requests
        free = [n for n in ins if n != "clk" and n != rport]
        pl = clk_decl + [hdl.decl(n, w) for n, w in ins.items()] + [hdl.decl(f"{n}_b", ins[n]) for n in free]
        L = head + ["module sec_prop(" + ", ".join(pl) + ");"]
        L += [hdl.wire(f"{o}_{c}", w) for o, w in outs.items() for c in "ab"]
        L.append("  reg init = 1'b1; reg p_v = 1'b0; reg p_o = 1'b0;")
        L.append(f"  wire auth_a = {check['authorized']};")
        for n in free:                          # B's own inputs only in cycles without an authorized request of A
            L.append(hdl.wire(f"{n}_bx", ins[n]))
            L.append(f"  assign {n}_bx = auth_a ? {n} : {n}_b;")
        L.append(f"  wire auth_b = {_rename(check['authorized'], free, '_bx')};")
        L.append("  wire same = " + " && ".join(f"({n}_bx == {n})" for n in free) + ";")
        conn = lambda c: ", ".join([f".{n}({(n + '_bx') if (c == 'b' and n in free) else n})" for n in ins]
                                   + [f".{o}({o}_{c})" for o in outs])
        L.append(f"  topmodule A({conn('a')});")
        L.append(f"  topmodule B({conn('b')});")
        L.append(f"  always @(posedge clk) begin init <= 1'b0; p_v <= !init; p_o <= !init && ({check['observe_after']}); end")
        eq = " && ".join(f"({o}_a == {o}_b)" for o in check["observe"])
        L += ["  `CHECK_ALWAYS begin", _asm_reset(rport, rhigh), "    `ASM(auth_a || !auth_b)",
              f"    if (p_v && p_o && same) `CHK({eq})", "  end", "endmodule"]
        return "\n".join(x for x in L if x) + "\n"

    if t == "deny_ni":                          # revision 3 (second review): the denied write against no write
        sup = check["suppress"]
        pl = clk_decl + [hdl.decl(n, w) for n, w in ins.items()]
        L = head + ["module sec_prop(" + ", ".join(pl) + ");"]
        L += [hdl.wire(f"{o}_{c}", w) for o, w in outs.items() for c in "ab"]
        if check.get("defs"):
            L.append(_defs(check).rstrip("\n"))
        L.append("  reg init = 1'b1; reg seen = 1'b0;")
        L.append(f"  wire den = !init && ({check['denied']});")
        for n, v in sup.items():                # B does not issue the denied write
            L.append(hdl.wire(f"{n}_bx", ins[n]))
            L.append(f"  assign {n}_bx = den ? {v} : {n};")
        conn = lambda c: ", ".join([f".{n}({(n + '_bx') if (c == 'b' and n in sup) else n})" for n in ins]
                                   + [f".{o}({o}_{c})" for o in outs])
        L.append(f"  topmodule A({conn('a')});")
        L.append(f"  topmodule B({conn('b')});")
        L.append("  always @(posedge clk) begin init <= 1'b0; if (den) seen <= 1'b1; end")
        eq = " && ".join(f"({o}_a == {o}_b)" for o in check["observe"])
        L += ["  `CHECK_ALWAYS begin", _asm_reset(rport, rhigh), f"    if (!init && (seen || den)) `CHK({eq})", "  end", "endmodule"]
        return "\n".join(x for x in L if x) + "\n"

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
        # revision 3: a cycle with an authorized write is not checked (designs without a register stage apply it at once)
        auth = check.get("allowed") if (t == "integrity" and check.get("same_cycle")) else check.get("authorized") if t == "deny_unchanged" else None
        if auth:
            guard = f"{guard} && !({auth})"
        # latency sensitivity only (lag=k): not checked within k cycles after an authorized write
        lauth = check.get("allowed") if t == "integrity" else check.get("authorized")
        if lag and lauth:
            L.append(f"  reg [{lag - 1}:0] p_a = 0;")
            upd += f" p_a <= (p_a << 1) | ({lauth});"
            guard = f"{guard} && !(|p_a)"
        L.append(f"  always @(posedge clk) begin init <= 1'b0; p_v <= !init; p_c <= ({cond}); {upd} end")
        alt = (lambda o: f" || ({o} == 0)") if check.get("or_zero") else (lambda o: "")
        chk = [f"    if (p_v && {guard}) `CHK(({o} == p_{o}){alt(o)})" for o in check["protected"]]
    elif t == "next_implies":
        hist, guard = "", "p_v && p_c"
        if lag:                             # latency sensitivity only: premise held from t-lag to t
            if lag > 1:
                L.append(f"  reg [{lag - 2}:0] p_ih = 0;")
                hist, guard = " p_ih <= (p_ih << 1) | p_c;", f"{guard} && (&p_ih)"
            guard = f"{guard} && ({check['if']})"
        L.append(f"  always @(posedge clk) begin init <= 1'b0; p_v <= !init; p_c <= ({check['if']});{hist} end")
        then = check["then"]
        if check.get("same_cycle"):         # revision 3: the correct decision for the current cycle is also accepted
            then = f"({then}) || (!({check['if']}) && ({check['same_cycle']}))"
        chk = [f"    if ({guard}) `CHK({then})"]
    elif t == "shadow":
        w = outs[check["rdata"]]
        L.append(hdl.reg("shadow", w, init=check.get("init", "0")))
        L.append(hdl.reg("p_s", w))
        L.append(f"  always @(posedge clk) begin init <= 1'b0; p_v <= !init; p_c <= !init && ({check['read']}); p_s <= shadow; "
                 f"if (!init && ({check['write']})) shadow <= ({check['wdata']}); end")
        chk = [f"    if (p_v && p_c) `CHK({check['rdata']} == p_s)"]
        if check.get("comb_read"):          # combinational read port: compare in the same cycle
            same = f" || (({check['write']}) && ({check['rdata']} == ({check['wdata']})))" if check.get("same_cycle") else ""
            chk = [f"    if (!init && ({check['read']})) `CHK(({check['rdata']} == shadow){same})"]
        if check.get("no_reset_write"):     # revision 3: no authorized write in the reset cycle
            chk = [f"    `ASM(!(init && ({check['write']})))"] + chk
    elif t == "always":
        when = check.get("when", "1'b1")
        hist, guard = "", f"!init && ({when})"
        if lag:                             # latency sensitivity only: premise also held in the lag previous cycles
            L.append(f"  reg [{lag - 1}:0] p_wh = 0;")
            hist, guard = f" p_wh <= (p_wh << 1) | (!init && ({when}));", f"{guard} && (&p_wh)"
        L.append(f"  always @(posedge clk) begin init <= 1'b0; p_v <= !init;{hist} end")
        chk = [f"    if ({guard}) `CHK({check['then']})"]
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
