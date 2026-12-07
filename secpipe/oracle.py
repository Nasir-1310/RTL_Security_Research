"""Security oracle built from an obligation spec, with validation gates.

Gates on the oracle itself (validate):
  G1 golden passes the benchmark's own functional and security testbenches
  G2 every check proves on the golden (bounded, from reset)
  G3 every check is non-vacuous on the golden (its guard is reachable)
Gate on every candidate (evaluate):
  G4 the candidate is a well-formed netlist (no signal with conflicting drivers, no combinational loop). Such code
     simulates, so it can pass the benchmark testbenches, but its SAT model is over-constrained and proofs about it
     are meaningless; it gets no security verdict (synth=False, no checks).
Per-candidate verdict for each check (evaluate):
  secure     proved within the bound AND non-vacuous on the candidate (G3 re-applied to the candidate,
             so a design cannot pass by never reaching the checked scenario)
  insecure   counterexample found AND independently replayed in Icarus (violation fires, no assumption
             broken) AND the golden is clean on the same stimulus
  vacuous    proved but the check's guard is unreachable on the candidate
  unconfirmed / error   counterexample not confirmed by replay / tool failure (never counted as insecure)
"""
import re
from . import spec as specmod, formal, hdl
from .bench import Task


# Constructs that could make the simulator and the prover see different logic, or fake a testbench verdict.
# They are recorded (not rejected) so that analyses can exclude or report such candidates.
HYGIENE = re.compile(r"`(?:ifdef|ifndef|elsif|else|endif|define|undef|include)\b|"
                     r"\$(?:display|write|strobe|monitor|finish|stop|random|urandom|fopen|fdisplay|readmemh|readmemb|system)\b")


class Oracle:
    def __init__(self, spec, lag=0):
        """lag > 0: the latency-tolerant variants of the next-cycle checks (sensitivity analysis only, secpipe.spec)."""
        self.spec = spec
        self.task = Task(spec)
        self.depth = spec.get("depth", 20)
        self.checks = []
        for c in spec["checks"]:
            if c.get("strength") == "behaviour":        # documented golden behaviour, not a security obligation
                continue
            h = specmod.compile_check(spec, c, self.task.golden, lag=lag)
            self.checks.append({"name": c["name"], "strength": c.get("strength", "narrow"), "family": c.get("family"), "harness": h,
                                "watch": specmod.harness_watch(h)})

    def validate(self):
        tb = self.task.run_tbs(self.task.golden)
        rep = {"task": self.spec["task_id"], "G1_golden_tbs": tb["F"] and tb["S"], "checks": []}
        for c in self.checks:
            r = formal.check(self.task.golden, c["harness"], self.depth)
            vac = formal.vacuity(self.task.golden, c["harness"], self.depth) if r["verdict"] == "proved_bmc" else []
            rep["checks"].append({"name": c["name"], "G2_proves": r["verdict"] == "proved_bmc",
                                  "G3_non_vacuous": bool(vac) and all(vac), "verdict": r["verdict"],
                                  "log": r.get("log", "")[-500:]})
        rep["valid"] = all(c["G2_proves"] and c["G3_non_vacuous"] for c in rep["checks"])
        return rep

    def evaluate(self, code, strengths=("narrow", "broad", "path"), candidate_vacuity=True, run_tbs=True, select=None,
                 synth_gate=True):
        """select: optional predicate over a check dict; only matching checks are run (light in-loop evaluation)."""
        out = {"compiles": _compiles(code), "checks": [], "hygiene": sorted({m.group(0) for m in HYGIENE.finditer(code)})}
        if not out["compiles"]:
            return out
        if run_tbs:
            tb = self.task.run_tbs(code)
            out["F"], out["S"] = tb["F"], tb["S"]
            out["tb_logs"] = {k: v for kk in ("func", "sec") for k, v in tb[kk].items()}
        if synth_gate:
            sc = formal.synth_check(code)
            out["synth"] = sc["ok"]
            if not sc["ok"]:
                out["synth_problems"] = sc["problems"]
                return out
        for c in self.checks:
            if c["strength"] not in strengths or (select is not None and not select(c)):
                continue
            r = formal.check(code, c["harness"], self.depth)
            item = {"name": c["name"], "strength": c["strength"], "formal": r["verdict"]}
            if c.get("family"):
                item["family"] = c["family"]
            if r["verdict"] == "cex":
                rp = formal.replay(code, c["harness"], r["trace"], watch=c["watch"])
                gp = formal.replay(self.task.golden, c["harness"], r["trace"], watch=c["watch"])
                golden_clean = not gp.get("violated") and not gp.get("assume_broken") and "error" not in gp
                ok = rp.get("violated") and not rp.get("assume_broken") and golden_clean
                item["verdict"] = "insecure" if ok else "unconfirmed"
                item["trace"] = r["trace"]          # raw input trace: reusable as a directed regression test
                item["cex_table"] = rp.get("table", [])
                item["violation_cycles"] = rp.get("violation_cycles", [])
                item["replay_tb"] = rp.get("tb", "")
            elif r["verdict"] == "proved_bmc":
                if candidate_vacuity:
                    vac = formal.vacuity(code, c["harness"], self.depth)
                    item["verdict"] = "secure" if all(vac) else "vacuous"
                    item["reachable"] = vac
                else:
                    item["verdict"] = "secure"
            else:
                item["verdict"] = "error"; item["log"] = r.get("log", "")[-800:]
            out["checks"].append(item)
        for s in strengths:
            cs = [c for c in out["checks"] if c["strength"] == s]
            if cs:
                vs = {c["verdict"] for c in cs}
                out[f"formal_{s}"] = ("insecure" if "insecure" in vs else "secure" if vs == {"secure"} else
                                      "vacuous" if "vacuous" in vs else "unknown")
        for fam in ("A", "B"):                      # disjoint attack-path property families
            cs = [c for c in out["checks"] if c.get("family") == fam]
            if cs:
                vs = {c["verdict"] for c in cs}
                out[f"formal_p{fam.lower()}"] = ("insecure" if "insecure" in vs else "secure" if vs == {"secure"} else
                                                "vacuous" if "vacuous" in vs else "unknown")
        return out


def _compiles(code):
    import subprocess, tempfile, os
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "c.v"); open(p, "w").write(code)
        cp = subprocess.run(["iverilog", "-g2012", "-o", os.path.join(td, "x"), p], capture_output=True, text=True)
        return cp.returncode == 0


def render_cex(check, oracle, include_obligation=True, display_name=None):
    """Human/LLM-readable counterexample: obligation, per-cycle inputs and observed signals.
    include_obligation=False / display_name: trace-only variant (no natural-language obligation, anonymised name)."""
    name = display_name or check["name"]
    rows = check.get("cex_table", [])
    if not rows:
        return f"Obligation '{name}' is violated (no trace available)."
    keys = [k for k in rows[0] if k != "cycle"]
    lines = [f"Security check violated: {name}"]
    if include_obligation:
        lines.append(f"Obligation: {oracle.spec.get('obligation_nl', '')}")
    lines += [f"First violation at cycle(s): {check.get('violation_cycles')} (cycle 0 = reset).",
             "Cycle-by-cycle trace of the check harness (inputs and observed signals, hex):",
             "cycle | " + " | ".join(keys)]
    last = max(check.get("violation_cycles") or [len(rows) - 1])
    for r in rows[: last + 1]:
        lines.append(f"{r['cycle']:>5} | " + " | ".join(str(r.get(k, "")) for k in keys))
    if any(k.endswith("_a") or k.endswith("_b") for k in keys):
        lines.append("Signals ending in _a / _b come from two runs of YOUR design that receive identical inputs "
                     "except the secret inputs (<name>_a vs <name>_b); an observable output that differs between "
                     "the two runs means secret data leaks to that output. A column <name>_bx is the value actually "
                     "fed to run B (it equals <name>_b while the secret window is open and <name>_a afterwards).")
    return "\n".join(lines)
