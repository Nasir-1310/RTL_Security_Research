"""Agreement between the two independent reviewers on the random control sample of the specification review.

  python analysis/review_agreement.py [returned.xlsx]     -> results/review_agreement.json and a text report

Reviewer 1: review/spec_review_updated.xlsx (rows of priority 3, the random control sample). Reviewer 2: the workbook
of review/second_reviewer_packet.zip as returned (default review/spec_review_20_returned.xlsx). Both judged the same
20 tasks and 96 checks, from the same material (oracle revision 2), without seeing each other's verdicts.

Reported per level (task, check): raw agreement and Cohen's kappa, both on the full verdict scale and on the binary
question that matters for the error rate (flagged = anything but OK; "unsure" counts as flagged, and separately the
pairs with an "unsure" are left out), with 95% intervals from a bootstrap over tasks. With most verdicts OK, kappa can
be low although raw agreement is high (the prevalence effect); both are reported, with the confusion table, and every
disagreement is listed for discussion.
"""
import collections, json, pathlib, random, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
R1 = ROOT / "review" / "spec_review_updated.xlsx"
R2 = ROOT / "review" / "spec_review_20_returned.xlsx"
OUT = ROOT / "results" / "review_agreement.json"
BOOT, SEED = 2000, 2026


def sheet(path, name):
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    r = list(wb[name].iter_rows(values_only=True))
    return [dict(zip(r[0], x)) for x in r[1:] if any(v is not None for v in x)]


def norm(v):
    return (v or "").strip().lower() or None


def kappa(pairs):
    """Cohen's kappa of [(a, b)]; None if undefined (both raters constant and equal)."""
    n = len(pairs)
    if not n:
        return None
    po = sum(a == b for a, b in pairs) / n
    ca, cb = collections.Counter(a for a, _ in pairs), collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n ** 2
    return None if pe == 1 else (po - pe) / (1 - pe)


def summary(pairs_by_task, label):
    """pairs_by_task: {task: [(v1, v2)]} -> agreement, kappa and bootstrap intervals (resampling tasks)."""
    pairs = [p for ps in pairs_by_task.values() for p in ps]
    tasks = sorted(pairs_by_task)
    rng = random.Random(SEED)
    boot_k, boot_a = [], []
    for _ in range(BOOT):
        s = [p for t in (rng.choice(tasks) for _ in tasks) for p in pairs_by_task[t]]
        k = kappa(s)
        if k is not None:
            boot_k.append(k)
        boot_a.append(sum(a == b for a, b in s) / len(s))
    q = lambda xs, f: sorted(xs)[min(len(xs) - 1, int(f * len(xs)))] if xs else None
    out = {"n": len(pairs), "agreement": sum(a == b for a, b in pairs) / len(pairs), "kappa": kappa(pairs),
           "agreement_ci": [q(boot_a, 0.025), q(boot_a, 0.975)], "kappa_ci": [q(boot_k, 0.025), q(boot_k, 0.975)],
           "table": {f"{a} | {b}": n for (a, b), n in sorted(collections.Counter(pairs).items())}}
    k = "n/a" if out["kappa"] is None else f"{out['kappa']:.2f} [{out['kappa_ci'][0]:.2f}, {out['kappa_ci'][1]:.2f}]"
    print(f"{label:40s} n={out['n']:3d}  agreement {100 * out['agreement']:.1f}%  kappa {k}")
    return out


def main():
    r2 = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else R2
    if not r2.exists():
        sys.exit(f"{r2} not found: put the second reviewer's returned workbook there, or pass its path")
    T1 = {t["Task"]: t for t in sheet(R1, "Tasks") if t.get("Priority") == 3}
    C1 = {(c["Task"], c["Check"]): c for c in sheet(R1, "Checks") if c.get("Priority") == 3}
    T2 = {t["Task"]: t for t in sheet(r2, "Tasks")}
    C2 = {(c["Task"], c["Check"]): c for c in sheet(r2, "Checks")}
    assert set(T2) == set(T1) and set(C2) == set(C1), "the returned workbook does not hold the 20 sampled tasks and their checks"
    tv = {t: (norm(T1[t]["Your verdict (task)"]), norm(T2[t]["Your verdict (task)"])) for t in T1}
    cv = {k: (norm(C1[k]["Your verdict"]), norm(C2[k]["Your verdict"])) for k in C1}
    missing = {"tasks": sorted(t for t, (a, b) in tv.items() if b is None), "checks": sorted(k for k, (a, b) in cv.items() if b is None)}
    if missing["tasks"] or missing["checks"]:
        print(f"not yet judged by reviewer 2: {len(missing['tasks'])} tasks, {len(missing['checks'])} checks (left out)")
    by_task = lambda d, f: {t: [f(v) for k, v in d.items() if (k if isinstance(k, str) else k[0]) == t and v[1] is not None and f(v)]
                                for t in T1}
    flag = lambda v: tuple("OK" if x == "ok" else "flagged" for x in v)
    sure = lambda v: flag(v) if "unsure" not in v else None
    rel = lambda q: str(q.resolve().relative_to(ROOT) if q.resolve().is_relative_to(ROOT) else q).replace("\\", "/")
    num = {"reviewer1": rel(R1), "reviewer2": rel(r2), "missing": missing,
           "time2_recorded": sum(float(t.get("Minutes spent") or 0) for t in T2.values())}
    # The column asks for minutes, but the second reviewer's entries (0.2 to 1.2 per task, 10.7 in all) are in no
    # usable unit. Their review time, confirmed through the user on 7 December 2026, was three to five hours, the
    # effort that the packet had estimated (review/second_reviewer/README.md).
    num["hours2"] = [3, 5]
    print(f"reviewer 2: {num['hours2'][0]} to {num['hours2'][1]} hours (confirmed; the time column sums to "
          f"{num['time2_recorded']:.1f} in no usable unit)")
    num["task_full"] = summary({t: ps for t, ps in by_task(tv, lambda v: v).items() if ps}, "tasks, full scale")
    num["task_flag"] = summary({t: ps for t, ps in by_task(tv, flag).items() if ps}, "tasks, OK vs flagged")
    num["check_full"] = summary({t: ps for t, ps in by_task(cv, lambda v: v).items() if ps}, "checks, full scale")
    num["check_flag"] = summary({t: ps for t, ps in by_task(cv, flag).items() if ps}, "checks, OK vs flagged")
    num["check_flag_sure"] = summary({t: ps for t, ps in by_task(cv, sure).items() if ps}, "checks, OK vs flagged, no unsure")
    # the error rate of the random sample as each reviewer sees it, and the disagreements to discuss
    num["flagged"] = {"reviewer1_tasks": sum(a != "ok" for a, b in tv.values() if a), "reviewer2_tasks": sum(b != "ok" for a, b in tv.values() if b),
                      "reviewer1_checks": sum(a != "ok" for a, b in cv.values() if a), "reviewer2_checks": sum(b != "ok" for a, b in cv.values() if b),
                      "either_tasks": sum((a or "ok") != "ok" or (b or "ok") != "ok" for a, b in tv.values())}
    # the random-sample error rate (tasks or checks that need changes) as each reviewer, and either of them, sees it,
    # with exact 95% intervals (as in analysis/expert_review.py)
    from expert_review import clopper_pearson
    num["rates"] = {}
    for lvl, d in (("tasks", tv), ("checks", cv)):
        for who, f in (("reviewer1", lambda a, b: (a or "ok") != "ok"), ("reviewer2", lambda a, b: (b or "ok") != "ok"),
                       ("either", lambda a, b: (a or "ok") != "ok" or (b or "ok") != "ok"),
                       ("both", lambda a, b: (a or "ok") != "ok" and (b or "ok") != "ok")):
            k, n = sum(f(a, b) for a, b in d.values()), len(d)
            lo, hi = clopper_pearson(k, n)
            num["rates"][f"{lvl}_{who}"] = {"k": k, "n": n, "est": k / n, "lo": lo, "hi": hi}
    num["disagreements"] = [{"task": k[0], "check": k[1], "reviewer1": a, "reviewer2": b,
                             "comment1": C1[k]["Comment"], "comment2": C2[k]["Comment"]} for k, (a, b) in sorted(cv.items()) if b and a != b]
    print(f"\nflagged tasks: reviewer 1 {num['flagged']['reviewer1_tasks']}, reviewer 2 {num['flagged']['reviewer2_tasks']}, "
          f"either {num['flagged']['either_tasks']} of {len(tv)}; flagged checks: {num['flagged']['reviewer1_checks']} and "
          f"{num['flagged']['reviewer2_checks']} of {len(cv)}")
    print(f"{len(num['disagreements'])} checks with different verdicts:")
    for d in num["disagreements"]:
        print(f"   {d['task']:28s} {d['check']:40s} {d['reviewer1']!s:24s} {d['reviewer2']!s}")
    OUT.write_text(json.dumps(num, indent=1, default=str) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
