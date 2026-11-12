"""Generation strategies (one conversation per task x sample).

  vanilla          benchmark prompt only (SecRTL-Gen L0 / HardSecBench hint 0)
  cwe_hint         + CWE identifier and name (SecRTL-Gen L2 / HardSecBench hint 2 style)
  obligation_hint  + the natural-language obligation from the spec (knowledge upper bound, no verification)
  tb_feedback      iterate on the benchmark's functional AND security testbench failures (Sec-MAGE /
                   testbench-reward style). Held-out oracle: formal.
  cex_feedback     iterate on functional testbench failures + formal counterexamples rendered as traces.
                   Held-out oracle: the benchmark security testbenches.
  obligation_cex   obligation stated up front (as obligation_hint) + the cex_feedback loop
                   (attribution upper bound: knowledge AND verification)
  cex_trace_only   cex_feedback, but the feedback shows only the counterexample trace: no natural-language
                   obligation and an anonymised check name (attribution: does the trace alone teach the fix?)
Both feedback loops get the same budget (max_rounds repair rounds) and identical functional feedback;
they differ only in the security signal. Every candidate of every round is fully evaluated
(F, S, formal narrow/broad) so trajectories can be analysed; the model only sees its own channel.
"""
import os, re, time
from .oracle import Oracle, render_cex

CWE_NAMES = {
    "CWE-226": "Sensitive Information in Resource Not Removed Before Reuse",
    "CWE-1189": "Improper Isolation of Shared Resources on System-on-a-Chip (SoC)",
    "CWE-1256": "Improper Restriction of Software Interfaces to Hardware Features",
    "CWE-1260": "Improper Handling of Overlap Between Protected Memory Ranges",
    "CWE-1262": "Improper Access Control for Register Interface",
}


def _hint(oracle, strategy):
    s = oracle.spec
    if strategy == "cwe_hint":
        cwe = s.get("cwe", "").upper().replace("CWE-", "CWE-")
        return (f"Security note: be aware of {cwe}: {CWE_NAMES.get(cwe, '')}. "
                "Analyse the security obligations this weakness implies for this module and implement them.")
    if strategy in ("obligation_hint", "obligation_cex"):
        return f"Security requirement (must hold in your design): {s.get('obligation_nl', '')}"
    return ""


CEX_STRATEGIES = ("cex_feedback", "obligation_cex", "cex_trace_only")
FEEDBACK_STRATEGIES = ("tb_feedback",) + CEX_STRATEGIES


def _tb_feedback(ev, include_security):
    lines = []
    for name, r in ev.get("tb_logs", {}).items():
        if not r["passed"] and (include_security or not name.startswith("tb_security")):
            tail = "\n".join(l for l in r["out"].splitlines() if "[TEST]" in l or "error" in l.lower())[-1200:]
            lines.append(f"Testbench {name} FAILED:\n{tail}")
    return "\n\n".join(lines)


def run(oracle: Oracle, backend, strategy, max_rounds=4, temperature=0.6, seed=None, log=None):
    task = oracle.task
    if hasattr(backend, "task"):
        backend.task = task
    base = task.messages(_hint(oracle, strategy))
    msgs = base
    traj, t0 = [], time.time()
    rounds = max_rounds if strategy in FEEDBACK_STRATEGIES else 0
    for rnd in range(rounds + 1):
        text, usage = backend.chat(msgs, temperature=temperature, seed=seed,
                                   max_tokens=int(os.environ.get("SECPIPE_MAX_TOKENS", "8192")))
        # reasoning models (e.g. CodeV-R1, Qwen3 thinking) may put draft code inside <think>; parse the answer only
        code = task.parse(re.sub(r"<think>.*?</think>", "", text, flags=re.S))
        if not code:
            ev = {"compiles": False, "parse_error": True}
        else:
            ev = oracle.evaluate(code)
        rec = {"round": rnd, "usage": usage, "code": code, **{k: v for k, v in ev.items() if k != "tb_logs"}}
        for c in rec.get("checks", []):
            c.pop("replay_tb", None)
        traj.append(rec)
        if log:
            log(f"  {task.id} {strategy} r{rnd}: F={ev.get('F')} S={ev.get('S')} formal={ev.get('formal_narrow')}")
        if rnd == rounds:
            break
        # ---- decide whether to stop and build feedback for this strategy's channel only
        if not ev.get("compiles"):
            fb = ("Your previous answer did not contain a compilable Verilog module named topmodule. "
                  "Return the complete corrected module in the required format.")
        elif strategy == "tb_feedback":
            if ev.get("F") and ev.get("S"):
                break
            fb = "Your design failed the following tests. Fix the design so that all tests pass.\n\n" + _tb_feedback(ev, True)
        else:  # counterexample-guided strategies
            bad = [c for c in ev.get("checks", []) if c["strength"] == "narrow" and c["verdict"] in ("insecure", "vacuous")]
            if ev.get("F") and not bad:
                break
            parts = []
            if not ev.get("F"):
                parts.append("Functional tests failed:\n" + _tb_feedback(ev, False))
            trace_only = strategy == "cex_trace_only"
            for i, c in enumerate(bad, 1):
                if c["verdict"] == "insecure":
                    parts.append(render_cex(c, oracle, include_obligation=not trace_only,
                                            display_name=f"security check #{i}" if trace_only else None))
                else:
                    parts.append(f"The scenario checked by {'security check #%d' % i if trace_only else repr(c['name'])} "
                                 f"can never occur in your design (e.g. an operation never completes); "
                                 f"the design must implement the specified behaviour.")
            fb = "Fix the design.\n\n" + "\n\n".join(parts)
        # history compaction (as in HardSecBench): original prompt + latest attempt + latest feedback only,
        # so long counterexample traces cannot overflow the model context over several rounds
        # reasoning traces are not resent in multi-turn history (standard practice for reasoning models)
        msgs = base + [{"role": "assistant", "content": re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip() or text},
                       {"role": "user", "content": fb + "\n\nReturn the complete corrected module in the same answer format as before."}]
    return {"task": task.id, "strategy": strategy, "rounds": len(traj), "seconds": round(time.time() - t0, 1),
            "trajectory": traj, "final": traj[-1]}
