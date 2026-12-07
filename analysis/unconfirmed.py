"""Unconfirmed checks: how many there are, what a second counterexample confirms, and what is left.

  python analysis/unconfirmed.py --jobs     -> jobs/second_cex_jobs.jsonl.gz (then: python -m secpipe second_cex ...)
  python analysis/unconfirmed.py            -> results/unconfirmed.json and a text report

A check is unconfirmed when its counterexample does not replay, or the golden design is not clean on it; such a check
never counts as insecure, and a design whose other checks hold gets no verdict (it is not counted as secure). The
independent reviewer asked whether this can hide violations (follow-up of 7 December 2026: HardSecBench cwe-1244, where
a replayed counterexample of one check visibly violates path_locked_isolation, whose own counterexample did not
replay). Two remedies: a defect of the replay testbench (panel._replayfix) and second counterexamples
(secpipe/second_cex.py, panel._second_cex). This script lists the unconfirmed checks of the functionally correct designs
of every analysed file (job list), and reports what is left after both remedies, by population and by cause.
"""
import collections, json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import panel as P  # noqa: E402
from paper_stats import cert, v1  # noqa: E402
from secpipe.selftb import dkey  # noqa: E402

JOBS = P.ROOT / "jobs" / "second_cex_jobs.jsonl.gz"
OUT = P.ROOT / "results" / "unconfirmed.json"
ROWS = P.ROOT / "results" / "second_cex_checks.jsonl"


def files():
    out = []
    for label, slug, dev, params, bp, rps, v1b, v1r, rs, hint in P.MODELS:
        out += [bp, P.first_existing(rps), rs, hint, P.CWE_HINT.get(label, "")]
    return sorted({f for f in out if f and (P.ROOT / f).exists()})


def unconfirmed():
    """{(task, dk): (code, {unconfirmed checks})} over the functionally correct, G4-passing designs of every analysed
    file (revision-3 records; the first-oracle files are left out, their checks differ)."""
    des = {}
    for f in files():
        for r in P.load(f):
            for t in r["trajectory"]:
                if not t.get("code") or not t.get("F") or t.get("synth") is False:
                    continue
                u = {c["name"] for c in t.get("checks", []) if c["verdict"] == "unconfirmed"}
                if u:
                    k = (r["task"], dkey(r["task"], t["code"]))
                    des.setdefault(k, [t["code"], set()])[1].update(u)
    return des


def main():
    if "--jobs" in sys.argv:
        from secpipe import second_cex
        second_cex.write_jobs({k: (v[0], v[1]) for k, v in unconfirmed().items()}, JOBS)
        return
    num = {}
    if ROWS.exists():
        rows = [json.loads(l) for l in ROWS.read_text(encoding="utf-8").splitlines()]
        src = lambda s: "none" if s is None else "bmc at a shorter bound" if s.startswith("bmc@") else "own, re-run" if s == "self" else "another check"
        num["second_cex"] = {"checks": len(rows), "designs": len({(r["task"], r["dk"]) for r in rows}),
                             "verdicts": dict(collections.Counter(r["verdict"] for r in rows)),
                             "sources": dict(collections.Counter(src(r.get("source")) for r in rows if r["verdict"] == "insecure")),
                             "by_task": {t: dict(c) for t, c in sorted(
                                 {t: collections.Counter(r["verdict"] for r in rows if r["task"] == t) for t in {r["task"] for r in rows}}.items())}}
    # what is left: base samples (the population of the main counts), by testbench acceptance and certifying verdict
    left = collections.Counter()
    only = collections.Counter()           # samples without a verdict only because of unconfirmed checks
    tasks = collections.Counter()
    for label, slug, dev, params, bp, *_ in P.MODELS:
        if not (P.ROOT / bp).exists():
            continue
        for r in P.load(bp):
            if r["strategy"] != "vanilla":
                continue
            t = r["trajectory"][0]
            if not t.get("F") or t.get("synth") is False or not t.get("checks"):
                continue
            vs = [c["verdict"] for c in t["checks"]]
            if "unconfirmed" not in vs:
                continue
            acc = "accepted" if v1(t) else "rejected"
            left[f"{acc}|{cert(t)}"] += 1
            if cert(t) == "unknown" and all(v in ("secure", "unconfirmed") for v in vs):
                only[acc] += 1
                tasks[r["task"]] += acc == "accepted"
    num["base_left"] = dict(left)
    num["base_no_verdict_only_unconfirmed"] = dict(only)
    num["base_accepted_tasks"] = {t: n for t, n in tasks.items() if n}
    num["applied"] = {"replay_fix": dict(P.REPLAYFIX), "second_cex": dict(P.SECOND_CEX)}
    OUT.write_text(json.dumps(num, indent=1) + "\n", encoding="utf-8")
    if "second_cex" in num:
        s = num["second_cex"]
        print(f"second counterexamples: {s['checks']} unconfirmed checks of {s['designs']} designs -> {s['verdicts']}; "
              f"confirming stimulus from {s['sources']}")
        for t, c in s["by_task"].items():
            print(f"    {t[-48:]:50s} {c}")
    print(f"base samples that still carry an unconfirmed check: {dict(left)}")
    print(f"   of them without a verdict only because of unconfirmed checks: {dict(only)}; test-accepted by task {num['base_accepted_tasks']}")
    print(f"overlays applied while loading: {num['applied']}")


if __name__ == "__main__":
    main()
