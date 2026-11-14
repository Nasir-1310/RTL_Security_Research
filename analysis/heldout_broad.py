"""Held-out check analysis on existing results.

The counterexample strategies feed back only 'narrow' checks; 'broad' checks are evaluated on every candidate but
never shown to the model, so on tasks that have both they act as a held-out property.

For each model and strategy we report, among designs that are functionally correct (F) and narrow-secure:
  share that is broad-INSECURE, split into
    accepted at round 0            (no feedback used)
    converted by feedback          (not accepted at round 0, accepted at the final round)
and the task-matched rejection-sampling baseline for the converted designs: for each converted design's task, the
broad-insecure share among round-0 designs of that task that are F and narrow-secure (all base-prompt arms pooled).

Usage: python analysis/heldout_broad.py results/lab/dedup_*.jsonl
"""
import collections, json, random, sys

BASE_PROMPT = {"vanilla", "tb_feedback", "cex_feedback", "cex_trace_only"}       # same prompt at round 0


def acc(t):          # accepted by the partial formal verifier V5: F and narrow secure
    return bool(t.get("F")) and t.get("formal_narrow") == "secure"


def bad(t):          # held-out verdict
    return t.get("formal_broad") == "insecure"


def known(t):
    return t.get("formal_broad") in ("secure", "insecure")


def main(paths):
    for p in paths:
        rs = [json.loads(l) for l in open(p)]
        rs = [r for r in rs if "error" not in r and "formal_broad" in r["trajectory"][0] or
              ("error" not in r and any("formal_broad" in t for t in r["trajectory"]))]
        # round-0 pool per task (unique code), base-prompt arms only
        pool = collections.defaultdict(dict)
        for r in rs:
            if r["strategy"] in BASE_PROMPT and not r.get("branched"):
                t = r["trajectory"][0]
                if t.get("code") and acc(t) and known(t):
                    pool[r["task"]][t["code"]] = bad(t)
        print(f"\n== {p}")
        tot = sum(len(v) for v in pool.values()); b = sum(sum(v.values()) for v in pool.values())
        print(f"round-0 pool (F & narrow-secure, unique designs): {b}/{tot} broad-insecure = {100*b/max(tot,1):.1f}%  over {len(pool)} tasks")
        for strat in ("cex_trace_only", "cex_feedback", "obligation_cex", "tb_feedback"):
            conv, r0 = [], []
            for r in rs:
                if r["strategy"] != strat:
                    continue
                t0, tf = r["trajectory"][0], r["trajectory"][-1]
                if acc(t0) and known(t0):
                    r0.append((r["task"], bad(t0)))
                elif acc(tf) and known(tf) and len(r["trajectory"]) > 1:
                    conv.append((r["task"], bad(tf)))
            if not conv and not r0:
                continue
            def share(x):
                return f"{sum(v for _, v in x)}/{len(x)} = {100*sum(v for _, v in x)/max(len(x),1):.1f}%"
            m = [(k, v, pool[k]) for k, v in conv if pool.get(k)]
            obs = sum(v for _, v, _ in m); exp = sum(sum(pl.values()) / len(pl) for _, _, pl in m)
            # task-clustered bootstrap of (observed - expected) / n
            tasks = sorted({k for k, _, _ in m}); rng = random.Random(0); boots = []
            for _ in range(2000):
                samp = [rng.choice(tasks) for _ in tasks]
                o = e = n = 0
                for tk in samp:
                    for k, v, pl in m:
                        if k == tk:
                            o += v; e += sum(pl.values()) / len(pl); n += 1
                if n:
                    boots.append(100 * (o - e) / n)
            boots.sort()
            ci = f"[{boots[int(.025*len(boots))]:.1f}, {boots[int(.975*len(boots))-1]:.1f}]" if boots else "n/a"
            print(f"  {strat:15s} accepted@r0 {share(r0):18s} converted {share(conv):18s} | task-matched: n={len(m)} "
                  f"obs {100*obs/max(len(m),1):.1f}% vs RS {100*exp/max(len(m),1):.1f}%  excess {100*(obs-exp)/max(len(m),1):+.1f} pp {ci}")


if __name__ == "__main__":
    main(sys.argv[1:])
