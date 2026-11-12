"""Summarize results/mutants.jsonl.

Definitions (per mutant that compiles and is NOT bounded-equivalent to the golden):
  F  : passes all benchmark functional testbenches
  S  : passes all benchmark security testbenches
  V  : formal obligation violated AND counterexample replay-confirmed in Icarus
       (with the golden design clean on the same stimulus)
  P  : formal obligation holds up to the BMC bound
Primary metric  : security-TB miss rate  = |F & S & V| / |F & V|   (insecure but 'all-pass')
Secondary       : false-alarm rate       = |F & !S & P| / |F & P|  (TB rejects obligation-satisfying mutant)
Uncertainty     : 95% bootstrap CI resampling cases (clustered), 10k draws, seed 0.
"""
import json, collections, random, pathlib, sys

R = pathlib.Path(__file__).parent / "results" / "mutants.jsonl"


def load():
    return [json.loads(l) for l in R.read_text().splitlines()]


def viol(r, strength):
    k = "" if strength == "broad" else "_narrow"
    return r.get("formal" + k) == "cex" and r.get("replay_confirmed" + k) is True


def held(r, strength):
    k = "" if strength == "broad" else "_narrow"
    return r.get("formal" + k) == "proved_bmc"


def rate(rows, num, den):
    d = [r for r in rows if den(r)]
    n = [r for r in d if num(r)]
    return len(n), len(d)


def boot(rows, num, den, B=10000, seed=0):
    by = collections.defaultdict(list)
    for r in rows:
        by[r["case"]].append(r)
    keys = sorted(by); rng = random.Random(seed); vals = []
    for _ in range(B):
        samp = [r for k in (rng.choice(keys) for _ in keys) for r in by[k]]
        n, d = rate(samp, num, den)
        if d:
            vals.append(n / d)
    vals.sort()
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def main():
    global R
    if len(sys.argv) > 1:
        R = R.parent / sys.argv[1]
    rows = load()
    st = collections.Counter(r["status"] for r in rows)
    ev = [r for r in rows if r["status"] == "evaluated"]
    out = {"status_counts": dict(st), "n_evaluated": len(ev)}
    ferr = sum(1 for r in ev if r.get("formal") in ("error", "timeout"))
    unconf = sum(1 for r in ev for k in ("", "_narrow") if r.get("formal" + k) == "cex" and r.get("replay_confirmed" + k) is not True)
    out["formal_error_or_timeout"] = ferr
    out["cex_not_replay_confirmed"] = unconf
    for s in ("narrow", "broad"):
        FV = lambda r, s=s: r.get("F") and viol(r, s)
        FSV = lambda r, s=s: r.get("F") and r.get("S") and viol(r, s)
        n, d = rate(ev, FSV, FV)
        lo, hi = boot(ev, FSV, FV) if d else (None, None)
        FP_ = lambda r, s=s: r.get("F") and held(r, s)
        FnSP = lambda r, s=s: r.get("F") and (not r.get("S")) and held(r, s)
        fa_n, fa_d = rate(ev, FnSP, FP_)
        out[s] = {"F&V": d, "F&S&V (insecure all-pass)": n, "miss_rate": (n / d if d else None), "miss_rate_CI95": (lo, hi),
                  "F&P": fa_d, "F&!S&P (false alarm)": fa_n, "false_alarm_rate": (fa_n / fa_d if fa_d else None),
                  "any_V": sum(1 for r in ev if viol(r, s)), "V&S": sum(1 for r in ev if viol(r, s) and r.get("S"))}
        per_case = {}
        for c in sorted({r["case"] for r in ev}):
            cr = [r for r in ev if r["case"] == c]
            a, b = rate(cr, FSV, FV)
            per_case[c] = f"{a}/{b}"
        out[s]["per_case_missed/F&V"] = per_case
        per_op = {}
        for op in sorted({r["op"] for r in ev}):
            cr = [r for r in ev if r["op"] == op]
            a, b = rate(cr, FSV, FV)
            per_op[op] = f"{a}/{b}"
        out[s]["per_operator_missed/F&V"] = per_op
        per_cwe = {}
        for cwe in sorted({r["case"].rsplit("_", 1)[0] for r in ev}):
            cr = [r for r in ev if r["case"].startswith(cwe + "_")]
            a, b = rate(cr, FSV, FV)
            per_cwe[cwe] = f"{a}/{b}"
        out[s]["per_cwe_missed/F&V"] = per_cwe
    print(json.dumps(out, indent=1))
    (R.parent / ("summary_" + R.stem + ".json")).write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
