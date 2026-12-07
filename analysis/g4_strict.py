"""Gate G4, strict form: re-check every functionally passing design that passed the first form of the gate.

  python analysis/g4_strict.py [--workers 4]     -> results/g4_strict.json  (resumable)

The first form ran `prep; check`. When one of a register's two drivers is a constant (a combinational block that
always assigns a default, next to a clocked block), `prep` optimizes the flip-flop away before `check` runs, so the
conflict was not reported; the prover then reasons about the constant while the simulator lets the clocked block win.
secpipe.formal.synth_check now also runs `check` directly after `proc`. Every golden design must pass it.

Designs checked: base samples (all models), hinted base samples (requirement or CWE in the prompt), and every round of every repair conversation of the
files in analysis/panel.MODELS, as far as the design passed the first form (synth True, F True).
Output: {"failed": {task: {dkey: [problems]}}, "checked": {task: [dkey, ...]}, "golden_failed": [...]}
"""
import argparse, collections, json, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor, as_completed

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import panel as P  # noqa: E402
from secpipe import formal, spec as specmod  # noqa: E402
from secpipe.bench import Task  # noqa: E402
from secpipe.selftb import dkey  # noqa: E402

OUT = P.ROOT / "results" / "g4_strict.json"


def _check(task, k, code):
    try:
        r = formal.synth_check(code, timeout=300)
    except Exception as e:                      # a tool failure is reported, not counted as a conflict
        return task, k, None, repr(e)[:200]
    return task, k, r["ok"], r["problems"]


_SEG = re.compile(r"\b(always_ff|always_comb|always_latch|always|assign|initial)\b")
_LHS = re.compile(r"([A-Za-z_]\w*)\s*(?:\[[^\]]*\]\s*)*(?<![<>=!])(?:<=|=)(?!=)")


def multi_assigned(code):
    """Conservative pre-filter: True unless every signal is assigned in at most one always/assign/initial block. A
    conflict (and so a failure of the strict gate that the first form missed) needs two drivers of one signal; a
    comparison `a <= b` inside a condition is counted as an assignment, which only adds candidates. Designs with more
    than one module (submodule outputs are drivers too) are always candidates."""
    code = re.sub(r"/\*.*?\*/", "", code, flags=re.S)
    code = re.sub(r"//[^\n]*", "", code)
    if len(re.findall(r"\bmodule\b", code)) > 1:
        return True
    parts = _SEG.split(code)
    seen = {}
    for i in range(1, len(parts) - 1, 2):
        for name in set(m.group(1) for m in _LHS.finditer(parts[i + 1])):
            seen[name] = seen.get(name, 0) + 1
            if seen[name] > 1:
                return True
    return False


def designs():
    files = []
    for label, slug, dev, params, bp, rps, *rest in P.MODELS:
        files += [bp] + [p for p in rps if (P.ROOT / p).exists()] + rest[-2:] + [P.CWE_HINT.get(label, "")]
    seen = {}
    for f in files:
        if not (P.ROOT / f).exists():
            continue
        for l in open(P.ROOT / f):
            r = json.loads(l)
            if "error" in r:
                continue
            for t in r["trajectory"]:
                code = t.get("code")
                if code and t.get("F") and t.get("synth") is not False:
                    seen.setdefault((r["task"], dkey(r["task"], code)), code)
    return seen


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--workers", type=int, default=4); ap.add_argument("--prefilter", action="store_true"); a = ap.parse_args()
    out = json.loads(OUT.read_text()) if OUT.exists() else {"failed": {}, "checked": {}, "errors": {}}
    done = {(t, k) for t, ks in out["checked"].items() for k in ks}
    if "golden_failed" not in out:
        gold = [(s["task_id"], "golden", Task(s).golden) for s in specmod.all_specs()]
        with ProcessPoolExecutor(a.workers) as ex:
            res = list(ex.map(_check, *zip(*gold)))
        out["golden_failed"] = [(t, p) for t, k, ok, p in res if not ok]
        print(f"golden designs failing the strict gate: {len(out['golden_failed'])} {out['golden_failed'][:3]}", flush=True)
    allds = designs()
    todo = [(t, k, c) for (t, k), c in allds.items() if (t, k) not in done]
    if a.prefilter:
        skip = [(t, k) for t, k, c in todo if not multi_assigned(c)]
        out["prefiltered"] = out.get("prefiltered", 0) + len(skip)
        for t, k in skip:                       # no signal with two drivers: cannot fail the strict gate where the first passed
            out["checked"].setdefault(t, []).append(k)
        todo = [(t, k, c) for t, k, c in todo if multi_assigned(c)]
    print(f"{len(todo)} designs to check ({len(done)} already checked, {out.get('prefiltered', 0)} without a multiply assigned signal)", flush=True)
    with ProcessPoolExecutor(a.workers) as ex:
        futs = [ex.submit(_check, *j) for j in todo]
        for i, fu in enumerate(as_completed(futs), 1):
            t, k, ok, probs = fu.result()
            if ok is None:
                out["errors"].setdefault(t, {})[k] = probs
                continue
            out["checked"].setdefault(t, []).append(k)
            if not ok:
                out["failed"].setdefault(t, {})[k] = probs
            if i % 500 == 0 or i == len(futs):
                OUT.write_text(json.dumps(out))
                print(f"{i}/{len(futs)}; failed so far {sum(len(v) for v in out['failed'].values())}", flush=True)
    OUT.write_text(json.dumps(out))
    kinds = collections.Counter(p.split(" for ")[0].split(" with ")[0] for v in out["failed"].values() for ps in v.values() for p in ps)
    print(f"done: {sum(len(v) for v in out['checked'].values())} checked, {sum(len(v) for v in out['failed'].values())} failed on "
          f"{len(out['failed'])} tasks; problems {dict(kinds)}; tool errors {sum(len(v) for v in out['errors'].values())}")


if __name__ == "__main__":
    main()
