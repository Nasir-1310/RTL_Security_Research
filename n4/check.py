#!/usr/bin/env python3
"""Gate checker for the specifications in specs/ (GUIDE.md, section 5).

  python tools/check.py specs/<TASK>.json                 gates G2 and G3 for every check of the specification
  python tools/check.py specs/<TASK>.json --only NAME     only the check NAME
  python tools/check.py specs/<TASK>.json --harness NAME  print the harness generated for check NAME and stop
  python tools/check.py --status                          state of every task listed in PILOT.txt and REST.txt

G2: the check proves on the golden design (no counterexample within `depth` cycles from reset).
G3: the check is non-vacuous on the golden design: every assertion is checked in at least one reachable cycle.
The golden design is <folder of the spec>/../tasks/<TASK>/topmodule.v. Every run is appended to logs/gate_runs.jsonl.
"""
import argparse, concurrent.futures as cf, datetime, hashlib, json, pathlib, re, sys, time

TOOLS = pathlib.Path(__file__).resolve().parent
WS = TOOLS.parent
sys.path.insert(0, str(TOOLS))
from n4lib import formal, hdl, spec as speclib  # noqa: E402

# template -> (required fields, optional fields)
TEMPLATES = {
    "integrity": (("protected", "allowed"), ("same_cycle", "or_zero", "defs")),
    "deny_unchanged": (("protected", "denied"), ("authorized", "settle", "or_zero", "defs")),
    "next_implies": (("if", "then"), ("same_cycle", "defs")),
    "always": (("then",), ("when", "defs")),
    "ni": (("secret", "observe", "window_until"),
           ("window_inclusive", "observe_when", "observe_delay", "observe_from", "defs")),
    "isolation": (("authorized", "observe_after", "observe"), ()),
    "deny_ni": (("denied", "suppress", "observe"), ("defs",)),
    "shadow": (("write", "wdata", "read", "rdata"), ("init", "comb_read", "same_cycle", "no_reset_write", "defs")),
    "custom": (("harness",), ()),
}
COMMON = ("name", "strength", "template", "note")
EXPR = {"integrity": ("allowed",), "deny_unchanged": ("denied", "authorized"), "next_implies": ("if", "then", "same_cycle"),
        "always": ("when", "then"), "ni": ("window_until", "observe_when", "observe_from"),
        "isolation": ("authorized", "observe_after"), "deny_ni": ("denied",), "shadow": ("write", "wdata", "read", "init")}
BOOL = {"integrity": ("same_cycle", "or_zero"), "deny_unchanged": ("or_zero",), "ni": ("window_inclusive",),
        "shadow": ("comb_read", "same_cycle", "no_reset_write")}
INT = {"deny_unchanged": ("settle",), "ni": ("observe_delay",)}
OUT_LISTS = {"integrity": ("protected",), "deny_unchanged": ("protected",), "ni": ("observe",),
             "isolation": ("observe",), "deny_ni": ("observe",)}
TOP = ("task_id", "bench", "case", "cwe", "depth", "reset", "obligation_nl", "checks")
IDENT = re.compile(r"(?<![\w'$])([A-Za-z_]\w*)")
NAME = re.compile(r"^[a-z][a-z0-9_]*$")


def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


# ---------------------------------------------------------------------------------------------- validation
def scope(t, c, ins, outs):
    """Names an expression of check c may use."""
    defs = set((c.get("defs") or {}).keys())
    two = {f"{o}_{x}" for o in outs for x in "ab"}
    if t == "ni":
        sec = set(c.get("secret") or [])
        return ({n for n in ins if n not in sec} | {f"{n}_{x}" for n in sec for x in "ab"} | two | defs
                | {"win_closed", "win_end_now", "clk"})
    if t == "isolation":
        return set(ins) | {"clk"}
    if t == "deny_ni":
        return set(ins) | two | defs | {"clk"}
    return set(ins) | set(outs) | defs | {"clk"}


def check_fields(c, ins, outs, spec_dir):
    errs = []
    t = c.get("template")
    if t not in TEMPLATES:
        return [f'unknown template {json.dumps(t)}; use one of {", ".join(TEMPLATES)}']
    req, opt = TEMPLATES[t]
    for k in req:
        if k not in c:
            errs.append(f'template {t} needs the field "{k}"')
    for k in c:
        if k not in COMMON and k not in req and k not in opt:
            errs.append(f'field "{k}" is not used by template {t}')
    if c.get("strength") not in ("narrow", "broad"):
        errs.append('"strength" must be "narrow" or "broad"')
    for k in BOOL.get(t, ()):
        if k in c and not isinstance(c[k], bool):
            errs.append(f'"{k}" must be true or false')
    for k in INT.get(t, ()):
        if k in c and (not isinstance(c[k], int) or isinstance(c[k], bool) or not 0 <= c[k] <= 10):
            errs.append(f'"{k}" must be an integer from 0 to 10')
    for k in OUT_LISTS.get(t, ()):
        v = c.get(k)
        if k in c and (not isinstance(v, list) or not v or any(o not in outs for o in v)):
            errs.append(f'"{k}" must be a non-empty list of outputs of topmodule ({", ".join(outs)})')
    if t == "ni":
        v = c.get("secret")
        if not isinstance(v, list) or not v or any(n not in ins for n in v):
            errs.append(f'"secret" must be a non-empty list of inputs of topmodule ({", ".join(ins)})')
    if t == "shadow" and c.get("rdata") not in outs:
        errs.append(f'"rdata" must be an output of topmodule ({", ".join(outs)})')
    if t == "deny_ni":
        v = c.get("suppress")
        if not isinstance(v, dict) or not v or any(n not in ins for n in v) or any(not isinstance(x, str) for x in v.values()):
            errs.append('"suppress" must be an object {input of topmodule: "value"}, e.g. {"wen": "1\'b0"}')
    if t == "custom":
        h = c.get("harness")
        if not isinstance(h, str) or not h.endswith(".v") or not (spec_dir / h).is_file():
            errs.append('"harness" must be the path of a .v file relative to the specs folder, e.g. "custom/<TASK>__<name>.v"')
        return errs
    defs = c.get("defs")
    if defs is not None:
        if not isinstance(defs, dict):
            errs.append('"defs" must be an object {"name": "expr"} or {"name": [width, "expr"]}')
            defs = {}
        for n, v in defs.items():
            if not NAME.match(n) or n in ins or n in outs:
                errs.append(f'def "{n}": the name must be lower_snake_case and differ from every port name')
            if not (isinstance(v, str) or (isinstance(v, list) and len(v) == 2 and isinstance(v[0], int) and isinstance(v[1], str))):
                errs.append(f'def "{n}": the value must be "expr" or [width, "expr"]')
    names = scope(t, c, ins, outs)
    exprs = [(k, c[k]) for k in EXPR.get(t, ()) if k in c] + [(f"defs.{n}", v[1] if isinstance(v, list) else v)
                                                                  for n, v in (defs or {}).items()]
    if t == "deny_ni" and isinstance(c.get("suppress"), dict):
        exprs += [(f"suppress.{n}", v) for n, v in c["suppress"].items()]
    for k, e in exprs:
        if not isinstance(e, str) or not e.strip():
            errs.append(f'"{k}" must be a non-empty Verilog expression (a string)')
            continue
        unknown = sorted({m.group(1) for m in IDENT.finditer(e)} - names)
        if unknown:
            errs.append(f'"{k}" uses names that are not available in template {t}: {", ".join(unknown)} '
                        f'(available: {", ".join(sorted(names))})')
    return errs


def validate(sp, task, ins, outs, spec_dir):
    errs = []
    for k in ("task_id", "bench", "case", "cwe"):
        if sp.get(k) != task[k]:
            errs.append(f'"{k}" must be {json.dumps(task[k])} (copy it from task.json of the task)')
    for k in sp:
        if k not in TOP:
            errs.append(f'unknown top-level field "{k}"')
    if not isinstance(sp.get("obligation_nl"), str) or not sp["obligation_nl"].strip():
        errs.append('"obligation_nl" must be a non-empty string')
    d = sp.get("depth", 20)
    if not isinstance(d, int) or isinstance(d, bool) or not 5 <= d <= 40:
        errs.append('"depth" must be an integer from 5 to 40')
    r = sp.get("reset")
    if r is not None and (not isinstance(r, dict) or r.get("port") not in ins or not isinstance(r.get("active_high"), bool)):
        errs.append('"reset" must be {"port": <an input of topmodule>, "active_high": true or false}')
    cs = sp.get("checks")
    if not isinstance(cs, list) or not cs or not all(isinstance(c, dict) for c in cs):
        return errs + ['"checks" must be a non-empty list of objects']
    seen = set()
    for c in cs:
        n = c.get("name")
        if not isinstance(n, str) or not NAME.match(n):
            errs.append(f'check name {json.dumps(n)}: use lower_snake_case')
        elif n in seen:
            errs.append(f'check name "{n}" is used twice')
        seen.add(n)
        errs += [f'check "{n}": {e}' for e in check_fields(c, ins, outs, spec_dir)]
    if not any(c.get("strength") == "narrow" for c in cs):
        errs.append('at least one check must have "strength": "narrow"')
    return errs


# ---------------------------------------------------------------------------------------------- gates
def yosys_errors(log):
    lines = log.splitlines()
    hits = [i for i, l in enumerate(lines) if "ERROR" in l or "error:" in l.lower()]
    if not hits:
        return "\n".join(lines[-25:])
    keep = sorted({j for i in hits for j in range(max(0, i - 3), min(len(lines), i + 3))})
    return "\n".join(lines[j] for j in keep)


def render_cex(rp, depth):
    if rp.get("error"):
        return "The counterexample could not be simulated:\n" + rp["error"][-1500:]
    rows, vc = rp.get("table", []), [c for c in (rp.get("violation_cycles") or []) if c >= 0]
    if not rows:
        return "No trace available."
    first = min(vc) if vc else len(rows) - 1
    keys = [k for k in rows[0] if k != "cycle"]
    later = f" (and in {len(vc) - 1} later cycle(s))" if len(vc) > 1 else ""
    out = [f"Counterexample on the golden design (cycle 0 = reset; values in hex). The check first fails in cycle "
           f"{first}{later}. The golden design is the reference, so the check must be corrected:",
           "cycle | " + " | ".join(keys)]
    out += [f"{r['cycle']:>5} | " + " | ".join(str(r.get(k, "")) for k in keys) for r in rows[: first + 1]]
    if any(k.endswith("_a") or k.endswith("_b") for k in keys):
        out.append("Names ending in _a / _b belong to copy A / copy B of the design; a name ending in _bx is the value "
                   "actually given to copy B.")
    return "\n".join(out)


def run_one(spec, c, golden, depth):
    t0 = time.time()
    res = {"name": c["name"], "strength": c["strength"], "template": c["template"], "g2": False, "g3": False, "detail": ""}
    try:
        h = speclib.compile_check(spec, c, golden)
    except Exception as e:      # noqa: BLE001 - report every compile problem to the author
        res["detail"] = f"The check could not be compiled into a harness: {type(e).__name__}: {e}"
        return res
    r = formal.check(golden, h, depth)
    v = r.get("verdict")
    if v == "proved_bmc":
        res["g2"] = True
        vac = formal.vacuity(golden, h, depth)
        res["g3"] = bool(vac) and all(vac)
        if not res["g3"]:
            res["detail"] = (f"G3: {vac.count(False)} of {len(vac)} assertion(s) are never checked on the golden design "
                             f"within {depth} cycles (their condition never holds). Check the conditions: port names, "
                             "values, and the cycle in which they can hold.")
    elif v == "cex":
        rp = formal.replay(golden, h, r["trace"], watch=speclib.harness_watch(h))
        res["detail"] = "G2: " + render_cex(rp, depth)
    elif v == "timeout":
        res["detail"] = "G2: the prover timed out. Simplify the check or use a smaller depth."
    else:
        res["detail"] = ("G2: the harness did not compile or the prover failed. Yosys says (h.v is the generated harness; "
                         f"print it with --harness {c['name']}):\n" + yosys_errors(r.get("log", "")))
    res["seconds"] = round(time.time() - t0)
    return res


def log_run(rec):
    p = WS / "logs" / "gate_runs.jsonl"
    p.parent.mkdir(exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def gate(spec_path, only=None, harness=None, jobs=3):
    spec_path = pathlib.Path(spec_path).resolve()
    spec_dir = spec_path.parent
    tdir = spec_dir.parent / "tasks" / spec_path.stem
    if not (tdir / "topmodule.v").is_file():
        print(f"No task folder {tdir}: the spec file must be named <TASK>.json after a folder in tasks/.")
        return 2
    try:
        sp = json.loads(spec_path.read_text(encoding="utf-8"))
    except Exception as e:      # noqa: BLE001
        print(f"The spec is not valid JSON: {e}")
        return 2
    task = json.loads((tdir / "task.json").read_text(encoding="utf-8"))
    golden = (tdir / "topmodule.v").read_text(encoding="utf-8")
    ins, outs = hdl.ports(golden)
    rel = spec_path.relative_to(WS).as_posix() if WS in spec_path.parents else str(spec_path)
    errs = validate(sp, task, ins, outs, spec_dir) if isinstance(sp, dict) else ["the spec must be a JSON object"]
    if errs:
        print("The specification is not well formed:")
        print("\n".join("  - " + e for e in errs))
        log_run({"time": datetime.datetime.now().isoformat(timespec="seconds"), "spec": rel, "sha256": sha(spec_path),
                 "only": only, "pass": False, "errors": errs})
        print("RESULT: FAIL (fix the errors above; no gate was run)")
        return 1
    sp["_path"] = str(spec_path)
    depth = sp.get("depth", 20)
    checks = sp["checks"]
    if harness:
        c = next((c for c in checks if c["name"] == harness), None)
        if c is None:
            print(f"No check named {harness}.")
            return 2
        print(speclib.compile_check(sp, c, golden))
        return 0
    if only:
        checks = [c for c in checks if c["name"] == only]
        if not checks:
            print(f"No check named {only}.")
            return 2
    if "clk" not in ins:
        print("Note: topmodule has no input named clk; the harness adds its own clock input.")
    print(f"{rel}: task {sp['task_id']}, {len(checks)} check(s), depth {depth}. Running the prover (this can take minutes) ...",
          flush=True)
    with cf.ThreadPoolExecutor(max_workers=max(1, jobs)) as ex:
        results = list(ex.map(lambda c: run_one(sp, c, golden, depth), checks))
    for i, r in enumerate(results, 1):
        print(f"[{i}/{len(results)}] {r['name']}  ({r['strength']}, {r['template']})  "
              f"G2 {'PASS' if r['g2'] else 'FAIL'}  G3 {'PASS' if r['g3'] else ('FAIL' if r['g2'] else '-')}  "
              f"({r.get('seconds', 0)} s)")
    for r in results:
        if r["detail"]:
            print(f"\n--- {r['name']} ---\n{r['detail']}")
    ok = all(r["g2"] and r["g3"] for r in results)
    log_run({"time": datetime.datetime.now().isoformat(timespec="seconds"), "spec": rel, "sha256": sha(spec_path),
             "only": only, "pass": ok, "results": [{k: r.get(k) for k in ("name", "strength", "template", "g2", "g3", "seconds")}
                                                   for r in results]})
    n_bad = sum(1 for r in results if not (r["g2"] and r["g3"]))
    print("\nRESULT: PASS (every check passed G2 and G3)" if ok else f"\nRESULT: FAIL ({n_bad} of {len(results)} check(s) failed)")
    if ok and only:
        print("(Only one check was run. Run the whole specification before moving on.)")
    return 0 if ok else 1


# ---------------------------------------------------------------------------------------------- status
def status():
    runs = {}
    p = WS / "logs" / "gate_runs.jsonl"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            if rec.get("only") is None and rec.get("spec", "").startswith("specs/"):
                runs[pathlib.PurePosixPath(rec["spec"]).stem] = rec
    sk = WS / "specs" / "SKIPPED.md"
    skipped = sk.read_text(encoding="utf-8") if sk.exists() else ""
    for lst in ("PILOT.txt", "REST.txt"):
        lp = WS / lst
        if not lp.exists():
            continue
        tasks = [t.strip() for t in lp.read_text(encoding="utf-8").splitlines() if t.strip()]
        counts = {}
        print(f"\n{lst} ({len(tasks)} tasks)")
        for t in tasks:
            sp = WS / "specs" / f"{t}.json"
            if re.search(rf"(?<![\w-]){re.escape(t)}(?![\w-])", skipped):    # the whole name: _1 is not _12
                st = "SKIPPED"
            elif not sp.exists():
                st = "no spec"
            elif t not in runs:
                st = "not run"
            elif runs[t]["sha256"] != sha(sp):
                st = "changed since last run"
            else:
                st = "PASS" if runs[t]["pass"] else "FAIL"
            counts[st] = counts.get(st, 0) + 1
            print(f"  {t:45s} {st}")
        print("  " + ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?", help="specs/<TASK>.json")
    ap.add_argument("--only", help="run only this check")
    ap.add_argument("--harness", help="print the harness of this check and stop")
    ap.add_argument("--jobs", type=int, default=3, help="checks run in parallel (default 3)")
    ap.add_argument("--status", action="store_true", help="state of every task in PILOT.txt and REST.txt")
    a = ap.parse_args()
    if a.status:
        return status()
    if not a.spec:
        ap.print_help()
        return 2
    return gate(a.spec, only=a.only, harness=a.harness, jobs=a.jobs)


if __name__ == "__main__":
    sys.exit(main())
