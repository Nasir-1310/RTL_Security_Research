"""Split-half stability of the repair results: adaptive excess from branches 0-7 (batch 1) and 8-15 (batch 2) separately.

  python analysis/split_half.py > results/repair_splithalf.txt
"""
import collections, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import paper_figs as pf  # noqa: E402

for half, keep in (("batch1", lambda s: s < 8), ("batch2", lambda s: s >= 8)):
    pers = {}
    for m, (bp, rps) in pf.RUNS.items():
        _, tasks = pf.selection(pf.load(bp))
        rep = [r for r in pf.load(rps[0]) if keep(r["sample"])]
        print(half, m, len(rep), "conversations")
        pf.repair(rep, tasks, pers)
    for arm, per in pers.items():
        d = pf.pooled_ae(per)
        print(f"  {half} pooled {arm}: AE {100*d['adaptive_excess']:+.1f} [{100*d['ae_lo']:+.1f}, {100*d['ae_hi']:+.1f}] n={d['matched_n']}")
