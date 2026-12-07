"""The oracle's property monitors on the benchmark's own stimuli (CPU only, Icarus only).

  python -m secpipe monitor --base results/full_<model>_base.jsonl ... --out results/monitor.jsonl [--workers 3]

A witness test (secpipe.witness) is a property monitor applied to a mined counterexample, so it adds two things to a
benchmark testbench: a checker and a stimulus. This module separates them. It attaches the monitors of a task to the
benchmark's own simulation and adds no stimulus: the design is wrapped in a module with the same name and ports, the
wrapper instantiates the design (which the testbench drives and observes exactly as before) and one monitor per
check, and the benchmark testbenches then run unchanged.

The benchmark testbenches change inputs in the same time step as the clock edge, so a signal derived from an input can
lag the input when a process reads it at that edge. The monitors therefore do not look at the testbench's signals.
At every rising clock edge the wrapper copies the inputs, as a clocked process of the design reads them at that edge,
into registers, and one time step later it pulses a second clock. Each monitor has its own instance of the design,
which runs on that second clock from the copied inputs. The monitors thus see the design under the input sequence
that the testbench applies, one vector per clock cycle, with stable inputs around every edge, as in the oracle's
replay of a counterexample.

A check is evaluated at that edge, and also between edges: when the state has settled after an edge and whenever an
input changes, the wrapper copies the inputs again and evaluates the checks without clocking the monitors' designs
(a check is an assertion over the current state and inputs, so it may be evaluated at any settled moment). Every
pair of state and input vector that the simulation passes through is therefore checked, including the last one, which
a testbench ends before the next clock edge.

A monitor is the check's harness (secpipe.spec) with these changes:
  * the harness assumes one reset, in its first cycle; a testbench resets when it likes, so `init` holds in the first
    cycle and in every cycle in which the reset is asserted (or was pulsed since the previous edge), and monitor
    state that the harness keeps across cycles restarts with it;
  * a two-copy (non-interference) check needs a second run that differs in the secret inputs. The second copy receives
    the same inputs with the secret inputs complemented while the secret window is open. This is the only stimulus
    that is not the benchmark's, and such monitors are reported separately (kind 'ni').
A design without a clock port is sampled one time step after every change of its inputs.

Gate: a monitor that fires on the golden design under the benchmark's testbenches is not used (row kind=golden).

Self-test (--selftest witness.jsonl): the mined counterexamples of secpipe.witness are applied to the wrapped designs
as ordinary testbenches. The monitor of the violated check must then fire on a design exactly when the replay through
the check's harness does, which shows that a monitor that stays silent under a benchmark testbench does so because of
the stimulus.

Rows (JSON lines, append-only and resumable):
  kind=golden  task, monitors: [{check, strength, template, kind: single|ni|skipped, why}], fired, F, S, status
  kind=design  task, dk, F, S (verdicts of the benchmark testbenches with the wrapper in place),
               fired: {check: [testbench kinds in which the monitor fired: 'func', 'sec']}, status
  kind=selftest task, dk, wid, check, mon (single|ni), replay (the harness replay fires), monitor (the wrapped
               monitor of that check fires on the same trace), status
"""
import collections, json, os, pathlib, re, subprocess, tempfile, time, traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from . import spec as specmod, hdl
from .oracle import Oracle
from .selftb import dkey, _cert

# A check is not evaluated in a cycle in which the design is being reset: an asynchronous reset changes the outputs in
# that cycle, which the harness (one reset, in the first cycle) never sees.
MACROS = ("`timescale 1ns/1ps\n"
          "`define CHECK_ALWAYS always @(posedge clk or posedge mon_dry)\n"
          "`define CHK(c) if (!mon_init && !(c)) $display(\"[SECVIOL] %m t=%0t\", $time);\n"
          "`define ASM(c) if (!(c)) $display(\"[ASMVIOL] %m t=%0t\", $time);\n")


def ports_in_order(src, module="topmodule"):
    """[(direction, name, width)] of an ANSI module header, in declaration order."""
    m = re.search(rf"\bmodule\s+{module}\b", src)                 # the same parse as hdl.ports, keeping the order
    hdr = src[m.end():]
    hdr = hdr[hdr.index("(") + 1:]
    depth, end = 1, 0
    for i, ch in enumerate(hdr):
        depth += {"(": 1, ")": -1}.get(ch, 0)
        if depth == 0:
            end = i
            break
    hdr = re.sub(r"/\*.*?\*/", "", re.sub(r"//[^\n]*", "", hdr[:end]), flags=re.S)
    order, cur, cw = [], None, 1
    for seg in hdr.split(","):
        pm = hdl._PORT_RE.match(seg.strip())
        if not seg.strip() or not pm:
            continue
        if pm.group(1):
            cur = pm.group(1)
            cw = int(pm.group(3)) - int(pm.group(4)) + 1 if pm.group(2) else 1
        elif pm.group(2):
            cw = int(pm.group(3)) - int(pm.group(4)) + 1
        order.append(("input" if cur == "input" else "output", pm.group(5), cw))
    ins, outs = hdl.ports(src, module)
    assert [n for d, n, _ in order if d == "input"] == list(ins) and [n for d, n, _ in order if d == "output"] == list(outs)
    return order


def monitor_module(harness, k, template, check):
    """The harness of one check as monitor module secmon_<k> with the extra inputs `mon_init` and `mon_dry` (evaluate
    the checks now, without a clock edge); None if it has no single-clock form."""
    h = harness.replace('`include "chk.vh"', "")
    n_inst = len(re.findall(r"^\s*topmodule\s+\w+\s*\(", h, re.M))
    if h.count("module sec_prop(") != 1 or n_inst not in (1, 2) or (n_inst == 2 and template != "ni"):
        return None
    h = h.replace("module sec_prop(", f"module secmon_{k}(input mon_init, input mon_dry, ")
    h = re.sub(r"^(\s*)topmodule(\s+\w+\s*\()", r"\1topmodule__impl\2", h, flags=re.M)
    h = re.sub(r"^\s*`ASM\(\w+ == !?init\)\s*\n", "", h, flags=re.M)             # the reset assumption
    if "reg init = 1'b1;" in h:
        h = h.replace("reg init = 1'b1;", "wire init = mon_init;").replace("init <= 1'b0;", "")
    restart = ""
    if template == "shadow":
        restart = f" if (init) shadow <= {check.get('init', '0')};"
    elif template == "ni":
        restart = " if (init) begin win_closed <= 1'b0;" + (" win_dly <= 0;" if int(check.get("observe_delay", 0)) else "") + " end"
    if restart:
        lines = h.split("\n")
        i = next(i for i, l in enumerate(lines) if "always @(posedge clk) begin" in l and l.rstrip().endswith("end"))
        lines[i] = lines[i].rstrip()[:-3] + restart + " end"
        h = "\n".join(lines)
    return h


def wrapper(spec, oracle=None, dry=True):
    """-> (Verilog text of the wrapper and its monitors, [monitor descriptions]); the text is None when the task cannot
    be monitored (its clock is not a port named clk). dry=False: checks are evaluated at clock edges only."""
    o = oracle or Oracle(spec)
    golden = o.task.golden
    ins, outs = hdl.ports(golden)
    rport, rhigh = specmod._reset(spec, ins)
    has_clk = "clk" in ins
    by = {c["name"]: c for c in spec["checks"]}
    mons, mods, inst = [], [], []
    if not has_clk and re.search(r"@\s*\(\s*(?:posedge|negedge)", golden):
        return None, [{"check": c["name"], "strength": c["strength"], "template": by[c["name"]]["template"], "kind": "skipped",
                       "why": "clock is not a port named clk"} for c in o.checks]
    for k, c in enumerate(o.checks):
        sc = by[c["name"]]
        d = {"check": c["name"], "strength": c["strength"], "template": sc["template"]}
        m = monitor_module(c["harness"], k, sc["template"], sc)
        if m is None:
            mons.append({**d, "kind": "skipped", "why": "two instances of the design in a hand-written harness"})
            continue
        secret = sc.get("secret", []) if sc["template"] == "ni" else []
        src = (lambda n: f"m_{n}") if has_clk else (lambda n: n)          # clocked designs: the copied inputs
        conn = [".mon_init(mon_init)", ".mon_dry(mon_dry)", ".clk(mon_clk)"]
        conn += [f".{n}({src(n)})" for n in ins if n != "clk" and n not in secret]
        conn += [f".{n}_a({src(n)}), .{n}_b(~{src(n)})" for n in secret]
        mods.append(m)
        inst.append(f"  secmon_{k} secmon_i{k}({', '.join(conn)});")
        mons.append({**d, "kind": "ni" if secret else "single", "k": k})
    L = [MACROS, "module topmodule(" + ", ".join(hdl.decl(n, w, d) for d, n, w in ports_in_order(golden)) + ");",
         "  topmodule__impl impl(" + ", ".join(f".{n}({n})" for n in list(ins) + list(outs)) + ");"]
    if has_clk:
        data = [n for n in ins if n != "clk"]
        on = f"1'b{1 if rhigh else 0}"
        L += [hdl.reg(f"m_{n}", ins[n]) for n in data]
        L += ["  reg mon_clk = 1'b0; reg mon_dry = 1'b0; reg mon_busy = 1'b0; reg mon_first = 1'b1; reg mon_init = 1'b1;",
              "  integer mon_ev = 0; integer mon_ev_seen = 0; event mon_settled;"]
        if rport:               # assertions of the reset, to see a reset pulse that falls between two clock edges
            L.append(f"  always @({rport}) if ({rport} == {on}) mon_ev = mon_ev + 1;")
        L += ["  always @(posedge clk) begin                 // one cycle: the inputs as a clocked process reads them here",
              "    mon_busy = 1'b1;",
              "    " + " ".join(f"m_{n} = {n};" for n in data)]
        if rport:
            L += [f"    if (mon_ev != mon_ev_seen) m_{rport} = {on};",
                  "    mon_ev_seen = mon_ev;",
                  f"    mon_init = mon_first | (m_{rport} == {on});"]
        else:
            L.append("    mon_init = mon_first;")
        L += ["    mon_first = 1'b0;",
              "    #0.001 mon_clk = 1'b1;",
              "    #0.001 mon_clk = 1'b0;",
              "    mon_busy = 1'b0;",
              "    -> mon_settled;",
              "  end"]
        if dry:                 # between edges: the state as it is with the inputs as they are, no clock edge
            pend = f" | (m_{rport} == {on}) | (mon_ev != mon_ev_seen)" if rport else ""
            L += ["  always @(" + " or ".join(data + ["mon_settled"]) + ") begin",
                  "    #0.004;",
                  "    if (!mon_busy) begin",
                  "      " + " ".join(f"m_{n} = {n};" for n in data),
                  f"      mon_init = mon_first{pend};",
                  "      #0.001 mon_dry = 1'b1;",
                  "      #0.001 mon_dry = 1'b0;",
                  "    end",
                  "  end"]
    else:                       # combinational design: one sample after every change of the inputs
        L += ["  reg mon_clk = 1'b0; wire mon_dry = 1'b0; wire mon_init = 1'b0;",
              "  always @(" + " or ".join(ins) + ") begin #0.001 mon_clk = 1'b1; #0.001 mon_clk = 1'b0; end"]
    L += inst + ["endmodule", ""] + mods
    return "\n".join(L) + "\n", mons


def rename(code):
    return re.sub(r"\bmodule(\s+)topmodule\b", r"module\1topmodule__impl", code, count=1)


def run_tbs(task, wrap_src, code, timeout=30):
    """Run the benchmark testbenches on the wrapped design.
    -> {'F', 'S', 'fired': {monitor index: [kinds]}, 'asm': [monitor indices with a broken assumption], 'status'}"""
    res = {"fired": collections.defaultdict(set), "asm": set(), "status": "ok"}
    ok = {"func": [], "sec": []}
    with tempfile.TemporaryDirectory() as td:
        ip = pathlib.Path(td) / "impl.v"; ip.write_text(rename(code), encoding="utf-8")
        wp = pathlib.Path(td) / "wrap.v"; wp.write_text(wrap_src, encoding="utf-8")
        for tb in sorted(task.tb_dir.glob("tb_*.v")):
            kind = "sec" if tb.name.startswith("tb_security") else "func"
            out = os.path.join(td, "a.out")
            try:
                cp = subprocess.run(["iverilog", "-g2012", "-o", out, str(tb), str(ip), str(wp)], capture_output=True, text=True, timeout=timeout)
                if cp.returncode != 0:
                    res["status"] = "compile_error"; res["log"] = (cp.stdout + cp.stderr)[-400:]; ok[kind].append(False)
                    continue
                vp = subprocess.run(["vvp", "-n", out], capture_output=True, text=True, timeout=timeout)
            except subprocess.TimeoutExpired:
                res["status"] = "timeout"; ok[kind].append(False)
                continue
            o = vp.stdout + vp.stderr
            ok[kind].append(("[TEST] PASS" in o) and ("[TEST] FAIL" not in o))
            broken = set()
            for m in re.finditer(r"\[(SECVIOL|ASMVIOL)\] \S*?\.secmon_i(\d+)\b", o):
                k = int(m.group(2))
                if m.group(1) == "ASMVIOL":
                    broken.add(k); res["asm"].add(k)
                elif k not in broken:
                    res["fired"][k].add(kind)
    res["F"] = bool(ok["func"]) and all(ok["func"]); res["S"] = bool(ok["sec"]) and all(ok["sec"])
    res["fired"] = {k: sorted(v) for k, v in res["fired"].items()}; res["asm"] = sorted(res["asm"])
    return res


def trace_tb(ins, traces):
    """A testbench that applies counterexample traces to the ports of the design, each to its own instance
    (trace_top.t<i>.uut): one vector per cycle with the timing of formal.replay. A two-copy trace has two values of
    a secret input; the first copy's value is applied."""
    data = [n for n in ins if n != "clk"]
    L = ["`timescale 1ns/1ps"]
    for i, trace in enumerate(traces):
        L += [f"module trace_tb_{i};"] + [hdl.reg(n, w).strip() for n, w in ins.items()]
        L += ["  topmodule uut(" + ", ".join(f".{n}({n})" for n in ins) + ");", "  initial begin"]
        if "clk" in ins:
            L.append("    clk = 1'b0;")
        for k, step in enumerate(trace):
            L.append(f"    #2;  // cycle {k}")
            for n in data:
                v = step.get(n, step.get(n + "_a"))
                if v is not None:
                    L.append(f"    {n} = {len(v)}'b{v};")
            L += ["    #3 clk = 1'b1;", "    #5 clk = 1'b0;"] if "clk" in ins else ["    #8;"]
        L += ["  end", "endmodule"]
    L += ["module trace_top;"] + [f"  trace_tb_{i} t{i}();" for i in range(len(traces))]
    L += [f"  initial #{10 * max(len(t) for t in traces) + 2} $finish;", "endmodule"]
    return "\n".join(L) + "\n"


def _selftest_job(spec_path, designs, wits):
    """designs: [(dk, code, [wids on which the harness replay fired])]; wits: [(wid, check, trace)] -> rows."""
    s = specmod.load(spec_path)
    rows = []
    try:
        o = Oracle(s)
        w, mons = wrapper(s, o)
        if w is None:
            return []
        kof = {m["check"]: m for m in mons if "k" in m}
        ins, _ = hdl.ports(o.task.golden)
        wits = [x for x in wits if x[1] in kof]
        tb = trace_tb(ins, [trace for _, _, trace in wits])
        for dk, code, fired in designs:
            status, hits = "ok", set()
            with tempfile.TemporaryDirectory() as td:
                ip = pathlib.Path(td) / "impl.v"; ip.write_text(rename(code), encoding="utf-8")
                wp = pathlib.Path(td) / "wrap.v"; wp.write_text(w, encoding="utf-8")
                tp = pathlib.Path(td) / "tb.v"; tp.write_text(tb, encoding="utf-8")
                out = os.path.join(td, "a.out")
                try:
                    cp = subprocess.run(["iverilog", "-g2012", "-s", "trace_top", "-o", out, str(tp), str(ip), str(wp)],
                                        capture_output=True, text=True, timeout=120)
                    if cp.returncode != 0:
                        status = "compile_error"
                    else:
                        vp = subprocess.run(["vvp", "-n", out], capture_output=True, text=True, timeout=120)
                        hits = {(int(m.group(1)), int(m.group(2)))
                                for m in re.finditer(r"\[SECVIOL\] trace_top\.t(\d+)\.uut\.secmon_i(\d+)\b", vp.stdout + vp.stderr)}
                except subprocess.TimeoutExpired:
                    status = "timeout"
            for i, (wid, check, _) in enumerate(wits):
                rows.append({"kind": "selftest", "task": s["task_id"], "dk": dk, "wid": wid, "check": check, "mon": kof[check]["kind"],
                             "replay": wid in fired, "status": status, **({"monitor": (i, kof[check]["k"]) in hits} if status == "ok" else {})})
    except Exception:
        rows.append({"kind": "error", "task": s["task_id"], "where": "selftest", "err": traceback.format_exc()[-600:]})
    return rows


def selftest(witness_path, base_paths, out_path, workers=3):
    specs = {s["task_id"]: s for s in specmod.all_specs()}
    wits, targets = collections.defaultdict(list), collections.defaultdict(dict)
    for l in open(witness_path, encoding="utf-8"):
        r = json.loads(l)
        if r.get("kind") == "witness":
            tr = r["trace"]
            wits[r["task"]].append((r["wid"], r["check"], json.loads(tr) if isinstance(tr, str) else tr))
        elif r.get("kind") == "target" and not r.get("replay_failed"):
            targets[r["task"]][r["dk"]] = r["fired"]
    code = {}
    for p in base_paths:
        for l in open(p, encoding="utf-8"):
            r = json.loads(l)
            if "error" in r or r["task"] not in targets:
                continue
            for t in r["trajectory"]:
                if t.get("code"):
                    k = dkey(r["task"], t["code"])
                    if k in targets[r["task"]]:
                        code[(r["task"], k)] = t["code"]
    out = pathlib.Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    old = [json.loads(l) for l in out.read_text().splitlines()] if out.exists() else []
    done = {(r["task"], r["dk"]) for r in old if r.get("kind") == "selftest"}
    jobs = []
    for task, ds in sorted(targets.items()):
        items = [(dk, code[(task, dk)], fired) for dk, fired in sorted(ds.items()) if (task, dk) in code and (task, dk) not in done]
        jobs += [(specs[task]["_path"], items[i:i + 8], wits[task]) for i in range(0, len(items), 8)]
    print(f"self-test: {sum(len(j[1]) for j in jobs)} designs on {len({j[0] for j in jobs})} tasks, {len(jobs)} jobs", flush=True)
    with ProcessPoolExecutor(workers) as ex, open(out, "a") as f:
        for fu in as_completed([ex.submit(_selftest_job, *j) for j in jobs]):
            for r in fu.result() or []:
                f.write(json.dumps(r) + "\n")
            f.flush()
    print("done", flush=True)


def _job(spec_path, designs):
    """designs: [(dk, code)], or None for the golden design -> rows."""
    s = specmod.load(spec_path)
    rows = []
    try:
        o = Oracle(s)
        w, mons = wrapper(s, o)
        name = {m["k"]: m["check"] for m in mons if "k" in m}
        if designs is None:
            row = {"kind": "golden", "task": s["task_id"], "monitors": mons}
            if w is None:
                row["status"] = "not monitorable"
            else:
                r = run_tbs(o.task, w, o.task.golden)
                row.update({"F": r["F"], "S": r["S"], "status": r["status"], "fired": {name[k]: v for k, v in r["fired"].items()},
                            "asm": [name[k] for k in r["asm"]], **({"log": r["log"]} if "log" in r else {})})
            return [row]
        if w is None:
            return []
        for dk, code in designs:
            try:
                r = run_tbs(o.task, w, code)
                rows.append({"kind": "design", "task": s["task_id"], "dk": dk, "F": r["F"], "S": r["S"], "status": r["status"],
                             "fired": {name[k]: v for k, v in r["fired"].items()}, **({"asm": [name[k] for k in r["asm"]]} if r["asm"] else {})})
            except Exception:
                rows.append({"kind": "error", "task": s["task_id"], "dk": dk, "err": traceback.format_exc()[-400:]})
    except Exception:
        rows.append({"kind": "error", "task": s["task_id"], "err": traceback.format_exc()[-600:]})
    return rows


def run(base_paths, out_path, workers=3, accepted_only=True, limit=0, shard=None):
    """Designs: every design in the given files that the benchmark testbenches accept and that has a verdict
    (accepted_only=False: every functionally correct design with a verdict). shard=(i, n) keeps the designs whose key
    falls in shard i of n, and the golden designs in shard 0, so several CPU kernels can share the work."""
    specs = {s["task_id"]: s for s in specmod.all_specs()}
    out = pathlib.Path(out_path); out.parent.mkdir(parents=True, exist_ok=True)
    old = [json.loads(l) for l in out.read_text().splitlines()] if out.exists() else []
    done = {(r["task"], r.get("dk", "golden")) for r in old if r.get("kind") in ("golden", "design")}
    todo = collections.defaultdict(dict)
    for p in base_paths:
        for l in open(p, encoding="utf-8"):
            r = json.loads(l)
            if "error" in r or r["task"] not in specs:
                continue
            for t in r["trajectory"]:
                if t.get("code") and t.get("F") and (t.get("S") or not accepted_only) and _cert(t) != "unknown":
                    k = dkey(r["task"], t["code"])
                    if (r["task"], k) not in done and not (shard and int(k, 16) % shard[1] != shard[0]):
                        todo[r["task"]][k] = t["code"]
    jobs = [(specs[t]["_path"], None) for t in sorted(specs) if (t, "golden") not in done and not (shard and shard[0] != 0)]
    for task, ds in sorted(todo.items()):
        items = sorted(ds.items())
        if limit:
            items = items[:limit]
        jobs += [(specs[task]["_path"], items[i:i + 8]) for i in range(0, len(items), 8)]
    print(f"{sum(len(v) for v in todo.values())} designs on {len(todo)} tasks, {len(jobs)} jobs", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(workers) as ex, open(out, "a") as f:
        for i, fu in enumerate(as_completed([ex.submit(_job, *j) for j in jobs]), 1):
            for r in fu.result() or []:
                f.write(json.dumps(r) + "\n")
            f.flush()
            if i % 50 == 0:
                print(f"  {i}/{len(jobs)} jobs, {time.time() - t0:.0f} s", flush=True)
    print("done", flush=True)
