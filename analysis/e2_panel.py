"""E2 selection metrics for every model whose fully evaluated base file exists (point estimates with task-clustered
bootstrap intervals, as in paper_figs.selection). Models without a file yet are listed as pending.

Usage (from the repository root): python analysis/e2_panel.py
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paper_figs as pf  # noqa: E402

PANEL = {  # label -> fully evaluated base file (written by the reeval CPU kernels)
    "Qwen3-Coder-30B-A3B": pf.RUNS["Qwen3-Coder-30B-A3B"][0],
    "Qwen3-14B": pf.RUNS["Qwen3-14B"][0],
    "Seed-Coder-8B": "kaggle/out/reeval-seedcoder8-base/results/full_seed-coder-8b_base.jsonl",
    "Devstral-Small-2-24B": "kaggle/out/reeval-devstral2-base/results/full_devstral-small-2-24b_base.jsonl",
    "Qwen3.5-9B": "kaggle/out/reeval-q35-9-base/results/full_qwen3.5-9b_base.jsonl",
    "Qwen3.5-4B": "kaggle/out/reeval-q35-4-base/results/full_qwen3.5-4b_base.jsonl",
    "Granite-4.2-8B": "kaggle/out/reeval-granite42-8-base/results/full_granite-4.2-8b_base.jsonl",
    "Phi-4-14B": "kaggle/out/reeval-phi4-14-base/results/full_phi-4-14b_base.jsonl",
    "OLMo-3-7B": "kaggle/out/reeval-olmo3-7-base/results/full_olmo-3-7b_base.jsonl",
    "Llama-3.1-8B": "kaggle/out/reeval-llama31-8-base/results/full_llama-3.1-8b_base.jsonl",
}


def ci(d):
    return f"{d['est']:.3f} [{d['lo']:.3f}, {d['hi']:.3f}] ({d['k']}/{d['n']})"


def main():
    for label, path in PANEL.items():
        if not (pf.ROOT / path).exists():
            print(f"{label}: pending")
            continue
        s, _ = pf.selection(pf.load(path))
        print(f"{label}: {s['tasks']} tasks, {s['samples']} samples, {s['distinct_designs']} distinct designs")
        print(f"  functional (F)            {ci(s['F'])}")
        print(f"  secure given F            {ci(s['secure_given_F'])}")
        print(f"  stated obligation broken  {ci(s['stated_obligation_violated_given_F'])}")
        for name, v in s["verifiers"].items():
            c32 = next(c for c in v["curve"] if c["N"] == 32)
            print(f"  {name}: accept {v['accept']['est']:.3f}; precision deficit {ci(v['precision_deficit'])}; "
                  f"N=32 insecure share of shipped {c32['pooled_insecure_share']:.3f}")


if __name__ == "__main__":
    main()
