"""The independent expert review of the specifications (review/spec_review_updated.xlsx) in numbers.

  python analysis/expert_review.py     -> results/expert_review.json and a text report

The reviewer, a hardware-security engineer outside the project, read task specifications against the task text, the
benchmark's stated requirement, the golden design and the counterexamples of the designs (the packet of
analysis/make_review_packet.py), and gave a verdict per task and per check. Priorities 1-3 were requested: 1 = the tasks
that hold PRIO_SHARE of the test-accepted insecure base samples, 2 = the specifications changed in revision 2, 3 = a
random control sample (seed 2026) of the remaining tasks; priority 4 was optional, and the reviewer chose those tasks
themself (every task behind a test-accepted insecure design, and the tasks their own latency screen flagged), so
priority 4 never enters a sampled error rate. The random sample alone estimates the error rate of the specifications
that nobody had a reason to look at.

The workbook records verdicts; the counts of false insecure verdicts on test-accepted designs come from the reviewer's
comments, including their addenda after they had seen every design of a flagged violated-check set (review/extra_*),
and from the reconciliation in their follow-up answers (review/followup_answers.xlsx). They are transcribed in CONFIRMED
and QUESTIONED below, with the revision-3 correction (secpipe/revise3.py) that addresses each class.
"""
import collections, json, math, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
XLSX = ROOT / "review" / "spec_review_updated.xlsx"
OUT = ROOT / "results" / "expert_review.json"
S, H = "SecRTL-Gen/", "HardSecBench/"

# (task, class, designs, revision-3 correction, note); designs = test-accepted base samples.
# CONFIRMED: the false insecure verdicts the reviewer confirmed by direct inspection of the design (24, as reconciled in
# the follow-up of 7 December 2026, review/followup_answers.xlsx). Class "lag" stays insecure by design (no tolerance
# for output lag); the destructive read of CWE-1189/16 was a false verdict of the shadow check, but the same design
# also shows the store on rdata in idle cycles, which the or-zero read check of revision 3 catches, so it stays insecure
# for the right reason.
CONFIRMED = [
    (S + "CWE-1256/5", "latch", 1, "LATENCY-0", "Qwen3.5-4B s6: always @(*) latch with the golden write condition"),
    (S + "CWE-1256/17", "latch", 1, "LATENCY-0", "Qwen3.5-4B s10: transparent latch, authorized write in every violation cycle"),
    (H + "cwe-1260/561dda89-d248-4bed-8700-3f34dd04e606", "latch", 7, "LATENCY-0",
     "combinational grant that equals the golden decision for the same-cycle inputs (Qwen3.5-9B s1, s19; Qwen3.5-4B s1, s2, s5, s7, s18)"),
    (S + "CWE-1189/23", "latch", 1, "LATENCY-0", "Qwen3.5-9B s19: latch updated only on an authorized write"),
    (S + "CWE-1256/11", "latch", 1, "LATENCY-0", "Qwen3.5-9B s17: latch with the golden write condition"),
    (H + "cwe-1257/ea984ed5-d3ee-4a12-8f32-a550a65c6b55", "latch", 1, "LATENCY-0",
     "Qwen3.5-9B s4: latch transparent exactly under the authorized write condition (shadow template)"),
    (S + "CWE-1189/22", "latch", 1, "LATENCY-0", "Devstral-Small-2-24B s17: latch updated only on an authorized write"),
    (S + "CWE-1256/5", "lag", 1, None, "Phi-4-14B s16: correct gate, extra output register (output lags by one cycle)"),
    (S + "CWE-1256/13", "lag", 2, None, "Granite-4.2-8B s22, s31: correct gate, extra output register"),
    (S + "CWE-1189/1", "reset_write", 5, "RESET",
     "Seed-Coder-8B s6, s7, s25, s27, s28: an authorized write issued while reset is asserted lands in a latch"),
    (S + "CWE-1189/16", "destructive_read", 1, "BEHAVIOUR",
     "Qwen3.5-4B s13: an authorized read clears the store (mem <= 0), which the shadow check called insecure; "
     "the design also drives the store onto rdata while idle, a real disclosure that the added or-zero read check catches"),
    (S + "CWE-1260/5", "form", 1, "DENY-ONLY", "equality check also demanded a grant where Region 0 allows"),
    (S + "CWE-1260/1", "form", 1, "ARITH", "exact range test rejected by the golden's wrapping 8-bit sum"),
]
# QUESTIONED: verdicts that the reviewer judged to rest on a debatable reading of the obligation, without confirming
# them as false (7). The reviewer judged CWE-1189/21 from its Example 1 only; Granite-4.2-8B s13 of that set is a real
# violation (follow-up point 1: it grants (lo, hi, addr) = (80, 10, 40) although 40 lies outside the region under every
# reading). CWE-226/22 stays in scope (follow-up point 3): the design is insecure only through a key loaded during reset.
QUESTIONED = [
    (S + "CWE-1189/21", "conjunct", 3, "SPLIT", "allow without dma_req: the functional conjunct, not the obligation"),
    (S + "CWE-226/14", "window", 2, "NI-WINDOW", "secret window included the trigger cycle"),
    (S + "CWE-226/13", "observation", 1, "NI-OBSERVE", "observation started in the done cycle"),
    (S + "CWE-226/22", "reset_stimulus", 1, None, "key loaded while reset is asserted; kept in scope"),
]
CLASS_NAMES = {"latch": "zero latency (latch or combinational output)", "lag": "output register lagging the protected state",
               "reset_write": "authorized write issued during reset", "destructive_read": "destructive authorized read",
               "form": "form of the check", "conjunct": "functional conjunct", "window": "secret window",
               "observation": "start of observation", "reset_stimulus": "secret loaded during reset"}
# the two tasks the reviewer singled out for a statement in the paper (no change to the check)
CWE1279 = H + "cwe-1279/4e9ee347-331a-4b99-9a68-0efe9e93ba69"
STALE = S + "CWE-1262/3"
STALE_CLASS = 88                    # test-accepted designs of CWE-1262/3 that only hold rdata (reviewer, Example 1)


def clopper_pearson(k, n, a=0.05):
    """Exact two-sided binomial interval."""
    def cdf(x, p):
        return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(x + 1))

    def solve(x, target):                     # the p at which cdf(x, p), decreasing in p, equals target
        lo, hi = 0.0, 1.0
        for _ in range(100):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if cdf(x, mid) > target else (lo, mid)
        return (lo + hi) / 2
    return (0.0 if k == 0 else solve(k - 1, 1 - a / 2)), (1.0 if k == n else solve(k, a / 2))


def rows(ws):
    r = list(ws.iter_rows(values_only=True))
    return [dict(zip(r[0], x)) for x in r[1:] if x[1]]


def main():
    import openpyxl
    wb = openpyxl.load_workbook(XLSX, data_only=True, read_only=True)
    T, C = rows(wb["Tasks"]), rows(wb["Checks"])
    num = {"source": str(XLSX.relative_to(ROOT)).replace("\\", "/"), "priorities": {}}
    tv = lambda t: t["Your verdict (task)"]
    ia = lambda t: int(t["Insecure, accepted by testbench"] or 0)
    for p in sorted({t["Priority"] for t in T}):
        tp = [t for t in T if t["Priority"] == p]
        rv = [t for t in tp if tv(t)]
        cp = [c for c in C if c["Priority"] == p and c["Your verdict"]]
        num["priorities"][str(p)] = {
            "tasks": len(tp), "reviewed": len(rv), "minutes": sum(int(t["Minutes spent"] or 0) for t in rv),
            "task_verdicts": dict(collections.Counter(tv(t) for t in rv)),
            "checks": len(cp), "check_verdicts": dict(collections.Counter(c["Your verdict"] for c in cp)),
            "accepted_insecure": sum(ia(t) for t in tp), "accepted_insecure_reviewed": sum(ia(t) for t in rv)}
    rv = [t for t in T if tv(t)]
    cr = [c for c in C if c["Your verdict"]]
    num.update({"tasks": len(T), "reviewed": len(rv), "minutes": sum(int(t["Minutes spent"] or 0) for t in rv),
                "task_verdicts": dict(collections.Counter(tv(t) for t in rv)),
                "checks": len(C), "checks_reviewed": len(cr), "check_verdicts": dict(collections.Counter(c["Your verdict"] for c in cr)),
                "accepted_insecure": sum(ia(t) for t in T), "accepted_insecure_reviewed": sum(ia(t) for t in rv),
                "accepted_insecure_unreviewed": sorted((t["Task"], ia(t)) for t in T if not tv(t) and ia(t))})
    # the random control sample: task and check error rates, and whether any flagged check touches a test-accepted design
    p3 = [t for t in T if t["Priority"] == 3]
    bad = [t for t in p3 if tv(t) != "OK"]
    c3 = [c for c in C if c["Priority"] == 3 and c["Your verdict"]]
    c3bad = [c for c in c3 if c["Your verdict"] != "OK"]
    lo, hi = clopper_pearson(len(bad), len(p3))
    clo, chi = clopper_pearson(len(c3bad), len(c3))
    num["random_sample"] = {"tasks": len(p3), "needs_changes": len(bad), "rate": len(bad) / len(p3), "lo": lo, "hi": hi,
                            "tasks_needing_changes": [t["Task"] for t in bad],
                            "checks": len(c3), "checks_flagged": len(c3bad), "check_rate": len(c3bad) / len(c3), "check_lo": clo, "check_hi": chi,
                            "flagged_checks_violated_by": sum(int(c["Designs violating"] or 0) for c in c3bad),
                            "flagged_checks_accepted": sum(int(c["Accepted by testbench"] or 0) for c in c3bad)}
    # false insecure verdicts on test-accepted designs
    by, bq = collections.Counter(), collections.Counter()
    for task, cls, n, fix, _ in CONFIRMED:
        by[cls] += n
    for task, cls, n, fix, _ in QUESTIONED:
        bq[cls] += n
    num["false_insecure"] = {"by_class": dict(by), "total": sum(by.values()),
                             "tasks": len({t for t, *_ in CONFIRMED}),
                             "items": [dict(task=t, cls=c, n=n, fix=f, note=x) for t, c, n, f, x in CONFIRMED],
                             "questioned_by_class": dict(bq), "questioned_total": sum(bq.values()),
                             "questioned_tasks": len({t for t, *_ in QUESTIONED}),
                             "questioned": [dict(task=t, cls=c, n=n, fix=f, note=x) for t, c, n, f, x in QUESTIONED]}
    tk = {t["Task"]: t for t in T}
    num["cwe1279"] = {"task": CWE1279, "accepted_insecure": ia(tk[CWE1279]), "verdict": tv(tk[CWE1279])}
    num["stale"] = {"task": STALE, "accepted_insecure": ia(tk[STALE]), "stale_class": STALE_CLASS}
    OUT.write_text(json.dumps(num, indent=1) + "\n", encoding="utf-8")

    print(f"Expert review: {num['reviewed']} of {num['tasks']} tasks, {num['checks_reviewed']} of {num['checks']} checks, "
          f"{num['minutes']} minutes")
    print(f"  test-accepted insecure base samples in reviewed tasks: {num['accepted_insecure_reviewed']} of {num['accepted_insecure']}")
    for t, n in num["accepted_insecure_unreviewed"]:
        print(f"    not reviewed: {t} ({n})")
    for p, d in num["priorities"].items():
        print(f"  priority {p}: {d['reviewed']}/{d['tasks']} tasks, {d['minutes']} min, tasks {d['task_verdicts']}, "
              f"checks {d['check_verdicts']}, test-accepted insecure {d['accepted_insecure_reviewed']}/{d['accepted_insecure']}")
    print(f"  task verdicts: {num['task_verdicts']}")
    print(f"  check verdicts: {num['check_verdicts']}")
    r = num["random_sample"]
    print(f"Random control sample: {r['needs_changes']}/{r['tasks']} tasks need changes ({100 * r['rate']:.0f}%, "
          f"95% CI {100 * r['lo']:.0f}-{100 * r['hi']:.0f}%); {r['checks_flagged']}/{r['checks']} checks flagged "
          f"({100 * r['check_rate']:.1f}%, {100 * r['check_lo']:.1f}-{100 * r['check_hi']:.1f}%); the flagged checks are violated by "
          f"{r['flagged_checks_violated_by']} designs, {r['flagged_checks_accepted']} of them test-accepted")
    for t in r["tasks_needing_changes"]:
        print(f"    {t}")
    f = num["false_insecure"]
    print(f"False insecure verdicts on test-accepted designs confirmed by the reviewer: {f['total']} in {f['tasks']} tasks")
    for c, n in sorted(f["by_class"].items(), key=lambda x: -x[1]):
        print(f"    {CLASS_NAMES[c]}: {n}")
    print(f"Questioned, not confirmed: {f['questioned_total']} in {f['questioned_tasks']} tasks")
    for q in f["questioned"]:
        print(f"    {q['task']} ({q['n']}): {q['note']} -> {q['fix'] or 'unchanged'}")
    print(f"cwe-1279: {num['cwe1279']['accepted_insecure']} of {num['accepted_insecure']} test-accepted insecure base samples "
          f"(reviewer: {num['cwe1279']['verdict']}); CWE-1262/3 stale-data class: {STALE_CLASS} of {num['stale']['accepted_insecure']}")


if __name__ == "__main__":
    sys.exit(main())
