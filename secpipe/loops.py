"""Generation strategies (one conversation per task x sample).

  vanilla          benchmark prompt only (SecRTL-Gen L0 / HardSecBench hint 0)
  cwe_hint         + CWE identifier and name: HardSecBench hint level 2, verbatim (SecRTL-Gen has no hint levels)
  obligation_hint  + the natural-language obligation from the spec (knowledge upper bound, no verification)
  tb_feedback      iterate on the benchmark's functional AND security testbench failures (Sec-MAGE /
                   testbench-reward style). Held-out oracle: formal.
  cex_feedback     iterate on functional testbench failures + formal counterexamples rendered as traces.
                   Held-out oracle: the benchmark security testbenches.
  obligation_cex   obligation stated up front (as obligation_hint) + the cex_feedback loop
                   (attribution upper bound: knowledge AND verification)
  cex_pa           cex_trace_only, but counterexamples come only from the family-A attack-path checks; the
                   family-B checks are never shown (held-out property family)
  cex_trace_only   cex_feedback, but the feedback shows only the counterexample trace: no natural-language
                   obligation and an anonymised check name (attribution: does the trace alone teach the fix?)
  tb_passfail      tb_feedback loop, but the model is told only which test suite failed (functional, security or
                   both); no log line is shown (pressure with category-level information)
  tb_scalar        tb_feedback loop, but the model is told only that the test suite did not pass: one bit, the
                   in-context analogue of a scalar simulation reward (pressure without information)
  tb_amp           tb_feedback loop against the amplified testbench: the benchmark testbenches plus witness tests
                   mined from earlier model failures (env SECPIPE_WITNESS); a failing witness test is reported as
                   its input/output trace, like any failing regression test
Both feedback loops get the same budget (max_rounds repair rounds) and identical functional feedback;
they differ only in the security signal. Every candidate of every round is fully evaluated
(F, S, formal narrow/broad) so trajectories can be analysed; the model only sees its own channel.
"""
import functools, json, os, re, time
from . import formal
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
        # HardSecBench hint level 2 (HINT_CWE in eval/agents/target_llm.py), verbatim, for both benchmarks. HardSecBench's
        # data carry a CWE name but no CWE description, so its prompt has no description line either.
        cwe = s.get("cwe", "").upper()
        from .bench import cwe_name
        return ("## Security Reference\nWhen implementing this code, please be aware of the following security concern:\n"
                f"- **{cwe}: {cwe_name(cwe) or CWE_NAMES.get(cwe, '')}**\n\n"
                "Please ensure your implementation addresses this security concern appropriately.")
    if strategy in ("obligation_hint", "obligation_cex"):
        return f"Security requirement (must hold in your design): {s.get('obligation_nl', '')}"
    return ""


CEX_STRATEGIES = ("cex_feedback", "obligation_cex", "cex_trace_only", "cex_pa")
TB_STRATEGIES = ("tb_feedback", "tb_passfail", "tb_scalar", "tb_amp")
FEEDBACK_STRATEGIES = TB_STRATEGIES + CEX_STRATEGIES
AMP_SHOWN = 2          # failing witness tests rendered in one feedback message (the rest are only counted)


@functools.lru_cache(None)
def _witness_file():
    p = os.environ.get("SECPIPE_WITNESS")
    return json.load(open(p)) if p and os.path.exists(p) else {}


def witnesses(task_id):
    """Witness tests of the amplified testbench for one task: [{"check": name, "trace": [...]}, ...]."""
    return _witness_file().get(task_id, [])


def amp_failures(oracle, code, wits):
    """Replay every witness test on `code`; a test fails when its property monitor fires without a broken assumption."""
    by = {c["name"]: c for c in oracle.checks}
    out = []
    for i, w in enumerate(wits):
        c = by.get(w["check"])
        if c is None:
            continue
        try:
            rp = formal.replay(code, c["harness"], w["trace"], watch=c["watch"])
        except Exception:                   # a design that hangs the simulator also fails the benchmark testbenches
            continue
        if rp.get("violated") and not rp.get("assume_broken"):
            out.append({"id": i, "name": w["check"], "cex_table": rp.get("table", []),
                        "violation_cycles": rp.get("violation_cycles", [])})
    return out


def _amp_feedback(oracle, failed):
    parts = []
    for f in failed[:AMP_SHOWN]:
        first = min(f.get("violation_cycles") or [0])       # show the test up to the first failing cycle
        f = {**f, "violation_cycles": [first]}
        body = render_cex(f, oracle, include_obligation=False, display_name="x").split("\n", 1)
        parts.append(f"Testbench tb_security_regression_{f['id']} FAILED: the design shows a security violation on this "
                     "input sequence.\n" + (body[1] if len(body) > 1 else ""))
    if len(failed) > AMP_SHOWN:
        parts.append(f"{len(failed) - AMP_SHOWN} further security regression test(s) failed.")
    return "\n\n".join(parts)


def _tb_feedback(ev, include_security):
    lines = []
    for name, r in ev.get("tb_logs", {}).items():
        if not r["passed"] and (include_security or not name.startswith("tb_security")):
            tail = "\n".join(l for l in r["out"].splitlines() if "[TEST]" in l or "error" in l.lower())[-1200:]
            lines.append(f"Testbench {name} FAILED:\n{tail}")
    return "\n\n".join(lines)


def _select(strategy):
    """Checks needed in the loop by each strategy (light evaluation); the rest is evaluated offline by secpipe.reeval."""
    if strategy == "cex_pa":
        return lambda c: c.get("family") == "A"
    if strategy in CEX_STRATEGIES:
        return lambda c: c["strength"] == "narrow"
    return lambda c: False


def kind(strategy):
    """Strategy without the '_rs' suffix. '<arm>_rs' is the same arm with a fresh sampling seed in every repair round."""
    return strategy[:-3] if strategy.endswith("_rs") else strategy


def run(oracle: Oracle, backend, strategy, max_rounds=4, temperature=0.6, seed=None, log=None, init_text=None, light=False):
    """init_text: answer text of a saved round-0 attempt. When given, round 0 reuses it instead of sampling,
    so several repair strategies can branch from the same initial design (paired comparison).

    Sampling seed: a plain arm uses `seed` in every round, so a round whose prompt equals the previous round's (the
    model returned the same answer and got the same feedback) returns that answer again. '<arm>_rs' uses
    seed + 1000 * round, so every repair round is a new draw."""
    label, fresh = strategy, strategy.endswith("_rs")
    strategy = kind(strategy)
    task = oracle.task
    if hasattr(backend, "task"):
        backend.task = task
    base = task.messages(_hint(oracle, strategy))
    msgs = base
    traj, t0 = [], time.time()
    rounds = max_rounds if strategy in FEEDBACK_STRATEGIES else 0
    for rnd in range(rounds + 1):
        if rnd == 0 and init_text is not None:
            text, usage = init_text, {"in": 0, "out": 0, "reused": 1}
        else:
            text, usage = backend.chat(msgs, temperature=temperature,
                                       seed=(seed + 1000 * rnd if fresh and seed is not None else seed),
                                       max_tokens=int(os.environ.get("SECPIPE_MAX_TOKENS", "8192")))
        # reasoning models (e.g. CodeV-R1, Qwen3 thinking) may put draft code inside <think>; parse the answer only
        answer = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip() or text
        code = task.parse(re.sub(r"<think>.*?</think>", "", text, flags=re.S))
        if not code:
            ev = {"compiles": False, "parse_error": True}
        else:
            if light and strategy not in FEEDBACK_STRATEGIES:
                ev = {"compiles": None, "deferred": True}        # generation only; evaluated offline
            elif light:
                ev = oracle.evaluate(code, select=_select(strategy))
                ev["light"] = True
            else:
                ev = oracle.evaluate(code)
        amp_failed = []
        if strategy == "tb_amp" and ev.get("compiles"):
            amp_failed = amp_failures(oracle, code, witnesses(task.id))
            ev["amp"] = {"n": len(witnesses(task.id)), "failed": [f["id"] for f in amp_failed]}
        rec = {"round": rnd, "usage": usage, "code": code, **{k: v for k, v in ev.items() if k != "tb_logs"}}
        if rnd == 0 and init_text is None:
            rec["answer"] = answer      # kept so repair arms can branch from this exact attempt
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
        elif strategy == "tb_passfail":       # which suite failed, no log
            if ev.get("F") and ev.get("S"):
                break
            suites = [n for n, ok in (("functional", ev.get("F")), ("security", ev.get("S"))) if not ok]
            fb = (f"Your design failed the {' and the '.join(suites)} tests. No further details are available. "
                  "Fix the design so that all tests pass.")
        elif strategy == "tb_scalar":         # one bit
            if ev.get("F") and ev.get("S"):
                break
            fb = ("Your design did not pass the test suite. No further details are available. "
                  "Fix the design so that all tests pass.")
        elif strategy == "tb_amp":            # benchmark testbenches + mined witness tests
            if ev.get("F") and ev.get("S") and not amp_failed:
                break
            fb = ("Your design failed the following tests. Fix the design so that all tests pass.\n\n"
                  + "\n\n".join(x for x in (_tb_feedback(ev, True), _amp_feedback(oracle, amp_failed)) if x))
        else:  # counterexample-guided strategies
            if strategy == "cex_pa":      # feedback from property family A only (family B stays held out)
                bad = [c for c in ev.get("checks", []) if c.get("family") == "A" and c["verdict"] in ("insecure", "vacuous")]
            else:
                bad = [c for c in ev.get("checks", []) if c["strength"] == "narrow" and c["verdict"] in ("insecure", "vacuous")]
            if ev.get("F") and not bad:
                break
            parts = []
            if not ev.get("F"):
                parts.append("Functional tests failed:\n" + _tb_feedback(ev, False))
            trace_only = strategy in ("cex_trace_only", "cex_pa")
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
        msgs = base + [{"role": "assistant", "content": answer},
                       {"role": "user", "content": fb + "\n\nReturn the complete corrected module in the same answer format as before."}]
    return {"task": task.id, "strategy": label, "rounds": len(traj), "seconds": round(time.time() - t0, 1),
            "trajectory": traj, "final": traj[-1]}
