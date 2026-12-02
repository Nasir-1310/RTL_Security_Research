"""How repair changes security checks (README plan S2 and S3). Point estimates, both models pooled.

1. Check flips: for repaired conversations (two or more rounds, round 0 and the final design compile), the share that
   (a) violates at the end a check that round 0 satisfied ("broke"), or (b) satisfies at the end a check that round 0
   violated ("fixed"). Only checks never shown to the model are counted (all formal checks for tb_feedback; checks
   outside the stated obligation for cex_trace_only; family-B checks for cex_pa).
2. Adaptive excess by the round in which repair converted the design (task-matched, as in paper_figs.repair).

Usage (from the repository root): python analysis/repair_mechanism.py
"""
import collections, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paper_figs as pf  # noqa: E402

SHOWN = {"tb_feedback": lambda c: False,
         "cex_trace_only": lambda c: c.get("strength") == "narrow",
         "cex_pa": lambda c: c.get("family") == "A"}


def main():
    flips = collections.defaultdict(collections.Counter)
    by_round = collections.defaultdict(lambda: [0.0, 0.0, 0])   # (arm, round) -> observed, expected, n
    for m, (base, reps) in pf.RUNS.items():
        btasks = collections.defaultdict(list)
        for r in pf.load(base):
            if r["strategy"] == "vanilla":
                btasks[r["task"]].append(r["trajectory"][0])
        rep = pf.load(next(p for p in reps if (pf.ROOT / p).exists()))
        basebad = {}
        for arm, vname in pf.ARMS.items():
            acc, bad, known = pf.VERIFIERS[vname]
            basebad[arm] = {k: [bad(t) for t in ts if acc(t) and known(t)] for k, ts in btasks.items()}
        for r in rep:
            arm = r["strategy"]
            if arm not in SHOWN:
                continue
            acc, bad, known = pf.VERIFIERS[pf.ARMS[arm]]
            tr = r["trajectory"]
            if len(tr) < 2:
                continue
            t0, tf = tr[0], tr[-1]
            # 1. check flips
            if t0.get("compiles") and tf.get("compiles"):
                v0 = {c["name"]: c["verdict"] for c in t0.get("checks", [])}
                broke = fixed = 0
                for c in tf.get("checks", []):
                    if SHOWN[arm](c):
                        continue
                    before = v0.get(c["name"])
                    broke += before == "secure" and c["verdict"] == "insecure"
                    fixed += before == "insecure" and c["verdict"] == "secure"
                f = flips[arm]
                f["n"] += 1
                f["broke"] += broke > 0
                f["fixed"] += fixed > 0
            # 2. adaptive excess by conversion round
            b = basebad[arm].get(r["task"])
            if not acc(t0) and acc(tf) and known(tf) and b:
                a = by_round[(arm, len(tr) - 1)]
                a[0] += bad(tf)
                a[1] += sum(b) / len(b)
                a[2] += 1
    for arm in SHOWN:
        f = flips[arm]
        print(f"{arm}: {f['n']} repaired conversations; broke an unshown check that round 0 satisfied: "
              f"{f['broke'] / f['n']:.1%}; fixed an unshown check: {f['fixed'] / f['n']:.1%}")
        for rnd in range(1, 5):
            o, e, n = by_round[(arm, rnd)]
            if n:
                print(f"  converted in round {rnd}: n={n:4d} observed={o / n:.3f} expected={e / n:.3f} "
                      f"AE={100 * (o - e) / n:+.1f} pp")


if __name__ == "__main__":
    main()
