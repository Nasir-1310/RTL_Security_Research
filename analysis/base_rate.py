"""Base-rate decomposition of the benchmark testbenches' precision on natural base samples (README plan S1).

For functionally correct round-0 designs with a certified verdict:
  b   = share that is insecure (base rate of insecurity in model output)
  FAR = share of insecure designs that the security testbench accepts (natural false acceptance)
  FRR = share of secure designs that the security testbench rejects (natural false rejection)
  precision deficit = b*FAR / (b*FAR + (1-b)*(1-FRR))   (identity on pooled counts)
It also prints the natural FAR a testbench would need for a target precision deficit at the observed b and FRR.

Usage (from the repository root): python analysis/base_rate.py
"""
import collections, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paper_figs as pf  # noqa: E402
from paper_stats import cert  # noqa: E402


def counts(base_path):
    c = collections.Counter()
    for r in pf.load(base_path):
        if r["strategy"] != "vanilla":
            continue
        t = r["trajectory"][0]
        if not t.get("compiles") or not t.get("F"):
            continue
        v = cert(t)
        if v == "unknown":
            c["unknown"] += 1
            continue
        ins = v == "insecure"
        c["ins" if ins else "sec"] += 1
        if t.get("S"):
            c["acc_ins" if ins else "acc_sec"] += 1
    return c


def describe(label, c):
    b = c["ins"] / (c["ins"] + c["sec"])
    far = c["acc_ins"] / c["ins"]
    frr = 1 - c["acc_sec"] / c["sec"]
    d = b * far / (b * far + (1 - b) * (1 - frr))
    print(f"{label}: insecure={c['ins']} secure={c['sec']} unknown={c['unknown']} b={b:.3f} "
          f"FAR={far:.3f} ({c['acc_ins']}/{c['ins']}) FRR={frr:.3f} ({c['sec'] - c['acc_sec']}/{c['sec']}) "
          f"precision deficit={d:.3f}")
    return b, far, frr


def main():
    total = collections.Counter()
    for m, (base, _) in pf.RUNS.items():
        c = counts(base)
        describe(m, c)
        total.update(c)
    b, far, frr = describe("pooled", total)
    for target in (0.10, 0.05, 0.01):
        need = target * (1 - b) * (1 - frr) / ((1 - target) * b)
        print(f"  natural FAR needed for a precision deficit of {target:.0%}: {need:.4f}")


if __name__ == "__main__":
    main()
