"""Self-verification: security testbenches written by the models themselves, run on formally labelled designs.

  python analysis/n2_selftest.py     -> results/n2_selftest.json and a text report

Input: kaggle/out/tbx/results/tbx.jsonl (+ .designs), written by `python -m secpipe tbx`.
For a testbench author A and a design population M (the functionally correct base designs of model M with a certified
verdict), with every (testbench, design sample) pair weighted equally:
  acc_ins = share of insecure designs the testbench accepts      (false acceptance)
  acc_sec = share of secure designs the testbench accepts        (1 - false rejection)
  deficit = insecure share among accepted pairs                  (what a flow that trusts the testbench ships)
A testbench is useful only if acc_sec > acc_ins. `valid` restricts to testbenches that accept the golden design; a
self-verifying flow has no golden design, so the unrestricted numbers are the ones that describe it.
Common-mode failure is the interaction between author and design model: for two models A and B,
  [acc_ins(A->A) - acc_ins(B->A)] + [acc_ins(B->B) - acc_ins(A->B)]
is positive when a model's testbenches accept its own insecure designs more readily than another model's testbenches
do; author strength and design difficulty cancel. Intervals: task-clustered bootstrap.
"""
import collections, itertools, json, pathlib, sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import panel as P  # noqa: E402

TBX = next((p for p in ("kaggle/out/tbx2/results/tbx.jsonl", "kaggle/out/tbx/results/tbx.jsonl") if (P.ROOT / p).exists()),
           "kaggle/out/tbx/results/tbx.jsonl")       # tbx2: the run with all author models
NAME = {m[1]: m[0] for m in P.MODELS}


def load():
    des = {}
    for l in open(str(P.ROOT / TBX) + ".designs"):
        d = json.loads(l)
        des[(d["task"], d["k"])] = d
    rows = [json.loads(l) for l in open(P.ROOT / TBX)]
    # verdicts as of now (the cross-simulation stored the verdicts of its time): current base files, strict gate G4
    from paper_stats import cert
    from secpipe.selftb import dkey
    now = {}
    for label, slug, dev, params, bp, *_ in P.MODELS:
        if (P.ROOT / bp).exists():
            for r in P.load(bp):
                t = r["trajectory"][0]
                if r["strategy"] == "vanilla" and t.get("F") and t.get("code"):
                    now[(r["task"], dkey(r["task"], t["code"]))] = cert(t)
    changed = 0
    for key, d in list(des.items()):
        c = now.get(key)
        if c is None:
            continue
        if c == "unknown":
            del des[key]; changed += 1
        elif c != d["cert"]:
            d["cert"] = c; changed += 1
    print(f"verdicts updated for {changed} of {len(des) + changed} designs", flush=True)
    return [r for r in rows if "error" not in r], des


def cells(rows, des, valid_only):
    """-> {(author, model): {task: [acc_ins, n_ins, acc_sec, n_sec]}} and the benchmark testbench on the same designs."""
    out = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0]))
    for r in rows:
        if not r["res"] or (valid_only and r["golden"] != "pass") or r.get("timeouts", 0) >= 3:
            continue
        for k, a in r["res"].items():
            d = des.get((r["task"], k))
            if a is None or d is None:
                continue
            j = 0 if d["cert"] == "insecure" else 2
            for m, n in d["models"].items():
                c = out[(r["author"], m)][r["task"]]
                c[j] += a * n; c[j + 1] += n
    return out


def by_benchmark(rows, des, valid_only):
    """Insecure designs of all models, split by the verdict of the benchmark security testbench:
    -> {author: {task: [accepted, n] among designs the benchmark testbench rejects, then among those it accepts}}."""
    out = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0]))
    for r in rows:
        if not r["res"] or (valid_only and r["golden"] != "pass") or r.get("timeouts", 0) >= 3:
            continue
        for k, a in r["res"].items():
            d = des.get((r["task"], k))
            if a is None or d is None or d["cert"] != "insecure":
                continue
            n, j = sum(d["models"].values()), (2 if d["S"] else 0)
            c = out[r["author"]][r["task"]]
            c[j] += a * n; c[j + 1] += n
    return out


def tb_distribution(rows, des, min_n=20):
    """False acceptance of each valid testbench on the insecure designs of its task (all models; testbenches with at
    least min_n insecure design samples): how many are effective (accept at most 10%) and how many are vacuous (at
    least 90%)."""
    fa = []
    for r in rows:
        if not r["res"] or r["golden"] != "pass" or r.get("timeouts", 0) >= 3:
            continue
        a = n = 0.0
        for k, v in r["res"].items():
            d = des.get((r["task"], k))
            if v is None or d is None or d["cert"] != "insecure":
                continue
            w = sum(d["models"].values()); n += w; a += v * w
        if n >= min_n:
            fa.append(a / n)
    return {"n": len(fa), "min_designs": min_n, "low": sum(x <= 0.1 for x in fa) / max(len(fa), 1), "high": sum(x >= 0.9 for x in fa) / max(len(fa), 1),
            "median": float(np.median(fa)) if fa else None}


def stat(cell, boot):
    g = lambda i: {t: v[i] for t, v in cell.items()}
    acc = {t: v[0] + v[2] for t, v in cell.items()}
    return {"acc_ins": boot.ratio(g(0), g(1)), "acc_sec": boot.ratio(g(2), g(3)), "deficit": boot.ratio(g(0), acc),
            "tasks": sum(1 for v in cell.values() if v[1])}


def interaction(cs, authors, boot):
    """Mean over author pairs of the common-mode interaction on false acceptance, with a joint bootstrap."""
    def far(a, m):
        cell = cs.get((a, m), {})
        num, den = boot.sums({t: v[0] for t, v in cell.items()}), boot.sums({t: v[1] for t, v in cell.items()})
        n, d = sum(v[0] for v in cell.values()), sum(v[1] for v in cell.values())
        with np.errstate(divide="ignore", invalid="ignore"):
            return (n / d if d else np.nan), np.where(den > 0, num / den, np.nan)
    est, bs, pairs = [], [], []
    for a, b in itertools.combinations(authors, 2):
        (aa, saa), (ba, sba), (bb, sbb), (ab, sab) = far(a, a), far(b, a), far(b, b), far(a, b)
        est.append((aa - ba) + (bb - ab)); bs.append((saa - sba) + (sbb - sab)); pairs.append((a, b, (aa - ba) + (bb - ab)))
    if not est:
        return None
    lo, hi = boot.ci(np.nanmean(np.array(bs), axis=0))
    return {"mean": float(np.nanmean(est)), "lo": lo, "hi": hi, "pairs": [(NAME.get(a, a), NAME.get(b, b), float(v)) for a, b, v in pairs]}


def main():
    rows, des = load()
    authors = sorted({r["author"] for r in rows})
    models = sorted({m for d in des.values() for m in d["models"]})
    tasks = sorted({r["task"] for r in rows})
    boot = P.Boot(tasks)
    num = {"authors": [NAME.get(a, a) for a in authors], "validity": {}, "all": {}, "valid": {}}
    print("testbench validity on the golden design")
    for a in authors:
        c = collections.Counter(r["golden"] for r in rows if r["author"] == a)
        n = sum(c.values())
        num["validity"][NAME.get(a, a)] = {**c, "n": n, "tasks_with_valid": len({r["task"] for r in rows if r["author"] == a and r["golden"] == "pass"})}
        print(f"   {NAME.get(a, a):22s} n={n} " + ", ".join(f"{k} {100*v/n:.1f}%" for k, v in sorted(c.items())) +
              f"; tasks with a valid testbench {num['validity'][NAME.get(a, a)]['tasks_with_valid']}")
    # the benchmark security testbench on the same design pool
    bench = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0]))
    for (task, k), d in des.items():
        j = 0 if d["cert"] == "insecure" else 2
        for m, n in d["models"].items():
            c = bench[m][task]; c[j] += d["S"] * n; c[j + 1] += n
    num["benchmark"] = {NAME.get(m, m): stat(bench[m], boot) for m in models}
    for key, valid_only in (("all", False), ("valid", True)):
        cs = cells(rows, des, valid_only)
        print(f"\n== {'testbenches that accept the golden design' if valid_only else 'all testbenches that compile'}")
        print("   author -> design model: acc_ins | acc_sec | insecure share among accepted")
        for a in authors:
            for m in models:
                if (a, m) not in cs:
                    continue
                s = stat(cs[(a, m)], boot)
                num[key].setdefault(NAME.get(a, a), {})[NAME.get(m, m)] = s
                if m == a or m in authors:
                    print(f"   {NAME.get(a, a):20s} -> {NAME.get(m, m):20s} {'SELF ' if m == a else '     '}"
                          f"{P.fmt(s['acc_ins'])} | {P.fmt(s['acc_sec'])} | {P.fmt(s['deficit'])}")
        # pooled over design models: every author on all designs, own designs excluded / included
        for a in authors:
            for name, ms in (("self", [a]), ("others", [m for m in models if m != a])):
                cell = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])
                for m in ms:
                    for t, v in cs.get((a, m), {}).items():
                        cell[t] = [x + y for x, y in zip(cell[t], v)]
                if cell:
                    num[key].setdefault(NAME.get(a, a), {})[f"_{name}"] = stat(cell, boot)
        # do the model-written testbenches miss what the benchmark testbench misses, or also what it catches?
        for a, cell in by_benchmark(rows, des, valid_only).items():
            g = lambda i: {t: v[i] for t, v in cell.items()}
            x = {"bench_rejects": boot.ratio(g(0), g(1)), "bench_accepts": boot.ratio(g(2), g(3))}
            num[key].setdefault(NAME.get(a, a), {})["_by_benchmark"] = x
            print(f"   {NAME.get(a, a):20s} accepts {P.fmt(x['bench_rejects'])} of the insecure designs that the benchmark testbench rejects, "
                  f"{P.fmt(x['bench_accepts'])} of those it accepts")
        it = interaction(cs, authors, boot)
        num[key]["_interaction"] = it
        if it:
            print(f"   common-mode interaction on false acceptance: {100*it['mean']:+.1f} pp [{100*it['lo']:+.1f}, {100*it['hi']:+.1f}] "
                  f"({len(it['pairs'])} author pairs: " + ", ".join(f"{a}/{b} {100*v:+.1f}" for a, b, v in it["pairs"]) + ")")
    num["valid_tb_distribution"] = x = tb_distribution(rows, des)
    print(f"\nvalid testbenches with >= {x['min_designs']} insecure design samples: {x['n']}; accept <= 10% of them: {100*x['low']:.1f}%; "
          f"accept >= 90%: {100*x['high']:.1f}%; median false acceptance {100*(x['median'] or 0):.1f}%")
    print("\nbenchmark security testbench on the same designs: acc_ins | acc_sec | insecure share among accepted")
    for m, s in num["benchmark"].items():
        print(f"   {m:22s} {P.fmt(s['acc_ins'])} | {P.fmt(s['acc_sec'])} | {P.fmt(s['deficit'])}")
    (P.ROOT / "results" / "n2_selftest.json").write_text(json.dumps(num, indent=1, default=float))


if __name__ == "__main__":
    main()
