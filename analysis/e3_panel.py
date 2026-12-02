"""E3 repair metrics (adaptive excess, task-matched, with task-clustered bootstrap) for every model whose fully evaluated
base and repair files exist; same computation as paper_figs.repair. Models without both files are listed as pending.

Usage (from the repository root): python analysis/e3_panel.py
"""
import collections, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paper_figs as pf  # noqa: E402
from e2_panel import PANEL  # noqa: E402

REPAIR = {  # label -> fully evaluated repair file(s), in order of preference
    "Qwen3-Coder-30B-A3B": pf.RUNS["Qwen3-Coder-30B-A3B"][1],
    "Qwen3-14B": pf.RUNS["Qwen3-14B"][1],
    "Devstral-Small-2-24B": ("kaggle/out/reeval-devstral2-rep/results/full_devstral-small-2-24b_repair.jsonl",),
    "Seed-Coder-8B": ("kaggle/out/reeval-seedcoder8-rep/results/full_seed-coder-8b_repair.jsonl",),
}


def pct(d):
    return f"{d['est']:.3f} ({d['k']}/{d['n']})"


def main():
    for label, reps in REPAIR.items():
        rp = next((p for p in reps if (pf.ROOT / p).exists()), None)
        if rp is None or not (pf.ROOT / PANEL[label]).exists():
            print(f"{label}: pending")
            continue
        tasks = collections.defaultdict(list)
        for r in pf.load(PANEL[label]):
            if r["strategy"] == "vanilla":
                tasks[r["task"]].append(r["trajectory"][0])
        out = pf.repair(pf.load(rp), tasks)
        print(f"{label}:")
        for arm, d in out.items():
            ae = d["adaptive_excess"]
            print(f"  {arm}: {d['conversations']} conversations, rejected at round 0 {d['rejected_at_r0']}, "
                  f"converted {d['converted']} (matched {d['matched_n']} in {d['matched_tasks']} tasks)")
            print(f"    insecure among converted {pct(d['insecure_converted'])}; baseline {pct(d['insecure_baseline'])}; "
                  f"AE {100 * ae:+.1f} pp [{100 * d['ae_lo']:+.1f}, {100 * d['ae_hi']:+.1f}]" if ae is not None else "    AE n/a")
            if "stated_obligation_violated_converted" in d:
                print(f"    stated obligation violated: converted {pct(d['stated_obligation_violated_converted'])}; "
                      f"baseline {pct(d['stated_obligation_violated_baseline'])}")


if __name__ == "__main__":
    main()
