"""H1b: do formally filtered mutants predict how often a security testbench accepts natural insecure LLM designs?

  python analysis/mutant_validity.py results/audit_v2_125.jsonl <full base file> [<full base file> ...]

Per task:  mutant miss rate  m_t = P(S passes | F, mutant C-insecure)      (from the audit)
           natural miss rate n_t = P(S passes | F, natural design C-insecure) (from base samples, all models pooled)
Reports Spearman correlation across tasks with both defined (bootstrap CI), and the coupling rate: the share of natural
designs that are test-accepted but insecure on a task where at least one mutant violating the SAME check is also missed.
"""
import collections, json, random, sys
sys.path.insert(0, __import__("os").path.dirname(__file__))
from paper_stats import cert  # noqa: E402


def spearman(x, y):
    def rk(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[o[j + 1]] == v[o[i]]:
                j += 1
            for k in range(i, j + 1):
                r[o[k]] = (i + j) / 2
            i = j + 1
        return r
    a, b = rk(x), rk(y); n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    cov = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    va = sum((p - ma) ** 2 for p in a) ** .5; vb = sum((q - mb) ** 2 for q in b) ** .5
    return cov / (va * vb) if va and vb else None


def bad_checks(rec):
    return {c["name"] for c in rec.get("checks", []) if c.get("verdict") == "insecure"}


def main(audit, bases):
    mut = collections.defaultdict(lambda: [0, 0]); mut_missed_checks = collections.defaultdict(set)
    for l in open(audit):
        r = json.loads(l)
        if r.get("status") != "evaluated" or not r.get("F") or cert(r) != "insecure":
            continue
        mut[r["task"]][1] += 1
        if r.get("S"):
            mut[r["task"]][0] += 1
            mut_missed_checks[r["task"]] |= bad_checks(r)
    nat = collections.defaultdict(lambda: [0, 0]); coupled = [0, 0]
    for p in bases:
        for l in open(p):
            r = json.loads(l)
            if r.get("strategy") != "vanilla" or "error" in r:
                continue
            t = r["trajectory"][0]
            if not t.get("F") or cert(t) != "insecure":
                continue
            nat[r["task"]][1] += 1
            if t.get("S"):
                nat[r["task"]][0] += 1
                coupled[1] += 1
                coupled[0] += bool(bad_checks(t) & mut_missed_checks[r["task"]])
    tasks = [k for k in mut if mut[k][1] and nat[k][1]]
    x = [mut[k][0] / mut[k][1] for k in tasks]; y = [nat[k][0] / nat[k][1] for k in tasks]
    rho = spearman(x, y)
    rng = random.Random(0); bs = []
    for _ in range(2000):
        idx = [rng.randrange(len(tasks)) for _ in tasks]
        v = spearman([x[i] for i in idx], [y[i] for i in idx])
        if v is not None:
            bs.append(v)
    bs.sort()
    print(f"tasks with both mutant and natural insecure functional designs: {len(tasks)}")
    print(f"Spearman rho(mutant miss rate, natural miss rate) = {rho:.3f}  95% CI [{bs[int(.025*len(bs))]:.3f}, {bs[int(.975*len(bs))-1]:.3f}]")
    nk = sum(nat[k][0] for k in nat); nn = sum(nat[k][1] for k in nat)
    print(f"natural designs: F & C-insecure {nn}, of which test-accepted {nk} ({100*nk/max(nn,1):.1f}%)")
    print(f"coupling: test-accepted insecure natural designs violating a check that some missed mutant also violates: "
          f"{coupled[0]}/{coupled[1]} = {100*coupled[0]/max(coupled[1],1):.1f}%")
    mk = sum(mut[k][0] for k in tasks); mn = sum(mut[k][1] for k in tasks)
    nk2 = sum(nat[k][0] for k in tasks); nn2 = sum(nat[k][1] for k in tasks)
    print(f"on the same tasks: mutant miss {mk}/{mn} = {100*mk/max(mn,1):.1f}%, natural miss {nk2}/{nn2} = {100*nk2/max(nn2,1):.1f}%")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
