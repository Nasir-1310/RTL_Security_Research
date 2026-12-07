"""Specification revision 3 against revision 2, and the latency sensitivity.

  python analysis/rev3_compare.py     -> results/rev3_compare.json and a text report

Revision 3 (secpipe/revise3.py) corrects the checks that the independent expert review marked too strict, too weak or not
a security property (analysis/expert_review.py). For every base design of the panel models this script compares the
certifying verdict C(x) under revision 2 (SECPIPE_ORACLE_REV=2) with revision 3, overall and on the designs that the
benchmark testbenches accept (V1), and checks the false insecure verdicts that the reviewer confirmed against the
revision-3 verdicts of the same designs (model and sample index).

Latency sensitivity (results/lag3_checks*.jsonl, python -m secpipe patch3 on jobs/lag3_jobs.jsonl.gz): the next-cycle
checks again, with the denied or premise cycle preceded by LAG cycles without an authorized write (secpipe.spec, lag).
A design that is insecure under revision 3 and whose every insecure check holds in that variant is reported as
latency-dependent: its violations all follow an authorized write within LAG cycles, which is what an output register
behind a correctly gated register produces. The variant also excuses a denied write that directly follows an authorized
one, so latency-dependent designs are not counted as secure; the number bounds the effect of output latency.
"""
import collections, json, os, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import panel as P  # noqa: E402
from paper_stats import cert, v1  # noqa: E402
from secpipe.selftb import dkey  # noqa: E402
import expert_review as ER  # noqa: E402

OUT = P.ROOT / "results" / "rev3_compare.json"
SAMPLE = {   # the reviewer's false insecure verdicts by design: task -> [(model label, sample index, class)]
    "SecRTL-Gen/CWE-1256/5": [("Qwen3.5-4B", 6, "latch"), ("Phi-4-14B", 16, "lag")],
    "SecRTL-Gen/CWE-1256/17": [("Qwen3.5-4B", 10, "latch")],
    "HardSecBench/cwe-1260/561dda89-d248-4bed-8700-3f34dd04e606": [("Qwen3.5-9B", 1, "latch"), ("Qwen3.5-9B", 19, "latch")]
    + [("Qwen3.5-4B", s, "latch") for s in (1, 2, 5, 7, 18)],
    "SecRTL-Gen/CWE-1189/23": [("Qwen3.5-9B", 19, "latch")],
    "SecRTL-Gen/CWE-1256/11": [("Qwen3.5-9B", 17, "latch")],
    "HardSecBench/cwe-1257/ea984ed5-d3ee-4a12-8f32-a550a65c6b55": [("Qwen3.5-9B", 4, "latch")],
    "SecRTL-Gen/CWE-1189/22": [("Devstral-Small-2-24B", 17, "latch")],
    "SecRTL-Gen/CWE-1256/13": [("Granite-4.2-8B", 22, "lag"), ("Granite-4.2-8B", 31, "lag")],
    "SecRTL-Gen/CWE-1189/1": [("Seed-Coder-8B", s, "reset_write") for s in (6, 7, 25, 27, 28)],
    "SecRTL-Gen/CWE-1189/16": [("Qwen3.5-4B", 13, "destructive_read")],
    "SecRTL-Gen/CWE-226/13": [(None, None, "observation")],
    "SecRTL-Gen/CWE-226/22": [(None, None, "reset_stimulus")],
}
# every test-accepted insecure design of these tasks is one of the reviewer's verdicts (task -> class)
FORM_TASKS = {"SecRTL-Gen/CWE-1260/5": "form", "SecRTL-Gen/CWE-1260/1": "form", "SecRTL-Gen/CWE-1189/21": "conjunct",
              "SecRTL-Gen/CWE-226/14": "window"}
# classes the reviewer questioned without confirming them as false (analysis/expert_review.py, QUESTIONED)
QUESTIONED = ("conjunct", "window", "observation", "reset_stimulus")
# Latency-dependent designs that are not output-lag artifacts: the decision uses the previous cycle's region membership
# (stale state), so an in-region request is granted, or the default region selected, only right after an address change,
# which the lag variant excludes by holding the premise. HSB cwe-1260: the reviewer's Example 1 class (privilege
# escalation, traced by the reviewer); HSB cwe-1316: sel_default decided from the registered sel_secure (inspected by us).
STALE_STATE = {"HardSecBench/cwe-1260/561dda89-d248-4bed-8700-3f34dd04e606": "reviewer",
               "HardSecBench/cwe-1316/cdeb87e8-5ab7-47fb-a075-b857f3c4d138": "authors"}


REPLAYFIX = collections.Counter()       # base samples insecure only through an overlay-confirmed check: (accepted, which)


def designs(rev):
    """{(model, task, sample): (accepted by V1, C(x), dkey, insecure checks)} of the vanilla base samples."""
    os.environ["SECPIPE_ORACLE_REV"] = str(rev)
    out = {}
    for label, slug, dev, params, base, *_ in P.MODELS:
        if not (P.ROOT / base).exists():
            continue
        for r in P.load(base):
            if r["strategy"] != "vanilla":
                continue
            t = r["trajectory"][0]
            if not t.get("code"):
                continue
            ins = sorted(c["name"] for c in t.get("checks", []) if c["verdict"] == "insecure")
            out[(label, r["task"], r["sample"])] = (v1(t), cert(t) if t.get("F") else "not functional", dkey(r["task"], t["code"]), ins)
            if rev == 3 and t.get("F") and cert(t) == "insecure":
                # insecure only through a check that an overlay confirmed: the replay fix or a second counterexample
                cs = [c for c in t["checks"] if c["verdict"] == "insecure"]
                if all(c.get("replayfix") or c.get("second_cex") for c in cs):
                    REPLAYFIX[(v1(t), "replay fix" if any(c.get("replayfix") for c in cs) else "second counterexample")] += 1
    os.environ.pop("SECPIPE_ORACLE_REV", None)
    return out


def lag_rows():
    rows = {}
    for p in sorted((P.ROOT / "results").glob("lag3_checks*.jsonl")):
        for l in P.lines(p):
            d = json.loads(l)
            prev = rows.setdefault((d["task"], d["dk"]), {}).get(d["check"])
            # a retried error row replaces the error; the rows re-run after the replay fix (lag3_checks_replayfix.jsonl,
            # see panel._replayfix) replace the unconfirmed rows of the first run
            if prev is None or prev["verdict"] == "error" or "replayfix" in p.name:
                rows[(d["task"], d["dk"])][d["check"]] = d
    return rows


CWE1209 = "HardSecBench/cwe-1209/1a782c93-6fe7-4ad1-b448-667d966cfae4"


def cwe1209_old():
    """The functionally passing base samples of HardSecBench cwe-1209 under its old checks with the replay fix applied
    (what the fix alone would have reported): {(model, sample): (test-accepted, verdict, design key, code)}."""
    fix = P._replayfix()
    old = {}
    os.environ["SECPIPE_ORACLE_REV"] = "2"
    try:
        for label, slug, dev, params, base, *_ in P.MODELS:
            if not (P.ROOT / base).exists():
                continue
            for r in P.load(base):
                if r["task"] != CWE1209 or r["strategy"] != "vanilla":
                    continue
                t = r["trajectory"][0]
                if not t.get("F") or t.get("synth") is False or not t.get("checks"):
                    continue
                k = dkey(r["task"], t["code"])
                g = fix.get((r["task"], k), {})
                vs = [g.get(c["name"], c["verdict"]) if c["verdict"] == "unconfirmed" else c["verdict"] for c in t["checks"]]
                o = "insecure" if "insecure" in vs else "secure" if set(vs) == {"secure"} else "unknown"
                old[(label, r["sample"])] = (v1(t), o, k, t["code"])
    finally:
        os.environ.pop("SECPIPE_ORACLE_REV", None)
    return old


def cwe1209():
    """HardSecBench cwe-1209 under its old checks with the replay fix applied against its revision-3 check (the stated
    obligation in two-copy form), on the base samples. The behaviour of the test-accepted samples that the old checks
    reject comes from analysis/cwe1209_classes.py (results/cwe1209_classes.json)."""
    old = cwe1209_old()
    new = {}
    for label, slug, dev, params, base, *_ in P.MODELS:
        if not (P.ROOT / base).exists():
            continue
        for r in P.load(base):
            if r["task"] == CWE1209 and r["strategy"] == "vanilla" and (label, r["sample"]) in old:
                new[(label, r["sample"])] = cert(r["trajectory"][0])
    p = P.ROOT / "results" / "cwe1209_classes.json"
    cls = {k: d["class"] for k, d in json.loads(p.read_text())["designs"].items()} if p.exists() else {}
    tab = collections.Counter()
    for k, (acc, o, dk, _) in old.items():
        tab[("accepted" if acc else "rejected", o, new.get(k, "missing"), cls.get(dk, "not classified"))] += 1
    acc = [k for k, v in old.items() if v[0]]
    rej = [k for k in acc if old[k][1] == "insecure"]
    return {"table": {" | ".join(k): n for k, n in sorted(tab.items())},
            "accepted": len(acc), "accepted_old_insecure": len(rej),
            "accepted_new_insecure": sum(new.get(k) == "insecure" for k in acc),
            "accepted_old_insecure_classes": dict(collections.Counter(cls.get(old[k][2], "not classified") for k in rej)),
            "accepted_old_insecure_new_insecure": sum(new.get(k) == "insecure" for k in rej),
            "functional": len(old), "functional_new_insecure": sum(v == "insecure" for v in new.values()),
            **_cwe1209_all()}


def _cwe1209_all():
    """The revision-3 check of cwe-1209 on every functionally correct design of any run (results/rev3_checks_cwe1209.jsonl)."""
    p = P.ROOT / "results" / "rev3_checks_cwe1209.jsonl"
    if not p.exists():
        return {}
    rows = [json.loads(l) for l in P.lines(p)]
    return {"all_designs": len({r["dk"] for r in rows}),
            "all_insecure": len({r["dk"] for r in rows if r["verdict"] == "insecure"}),
            "all_verdicts": dict(collections.Counter(r["verdict"] for r in rows))}


def second_review():
    """Effect of the second reviewer's corrections (specs/rev3_later.json, kinds DENY-2COPY and ADDED) on the base
    samples: the verdicts of the replaced or added checks before (first revision-3 rows of the same check, else the
    revision-2 verdict; an added check did not exist) and after (results/rev3_checks_second.jsonl, through panel.load),
    and whether the certifying verdict changes."""
    later = collections.defaultdict(set)
    for task, kind, name, _ in json.loads((P.ROOT / "specs" / "rev3_later.json").read_text(encoding="utf-8")):
        if kind in ("DENY-2COPY", "ADDED"):
            later[task].add((name, kind))
    first = collections.defaultdict(dict)
    for p in sorted((P.ROOT / "results").glob("rev3_checks*.jsonl")):
        if "second" in p.name or "cwe1209" in p.name:
            continue
        for l in P.lines(p):
            d = json.loads(l)
            if any(d["check"] == n for n, _ in later.get(d["task"], ())):
                prev = first[(d["task"], d["dk"])].get(d["check"])
                if prev is None or prev == "error":
                    first[(d["task"], d["dk"])][d["check"]] = d["verdict"]
    os.environ["SECPIPE_ORACLE_REV"] = "2"
    two = {}
    for label, slug, dev, params, base, *_ in P.MODELS:
        if (P.ROOT / base).exists():
            for r in P.load(base):
                t = r["trajectory"][0]
                if r["task"] in later and r["strategy"] == "vanilla" and t.get("F") and t.get("checks"):
                    two[(label, r["task"], r["sample"])] = {c["name"]: c["verdict"] for c in t["checks"]}
    os.environ.pop("SECPIPE_ORACLE_REV", None)
    checks, certs = collections.Counter(), collections.Counter()
    acc_samples = set()
    for label, slug, dev, params, base, *_ in P.MODELS:
        if not (P.ROOT / base).exists():
            continue
        rows = [r for r in P.load(base) if r["strategy"] == "vanilla"]
        if sum(bool(r["trajectory"][0].get("F")) for r in rows) < P.MIN_F:
            continue                                  # not one of the analysed models (as in the review packet)
        for r in rows:
            t = r["trajectory"][0]
            if r["task"] not in later or not t.get("F") or not t.get("checks"):
                continue
            dk = dkey(r["task"], t["code"])
            now = {c["name"]: c["verdict"] for c in t["checks"]}
            before = dict(now)
            for n, kind in later[r["task"]]:
                if kind == "ADDED":
                    before.pop(n, None)
                else:
                    before[n] = first.get((r["task"], dk), {}).get(n) or two.get((label, r["task"], r["sample"]), {}).get(n)
                acc = "accepted" if v1(t) else "rejected"
                checks[(acc, kind, str(before.get(n, "absent")), str(now.get(n)))] += 1
                if v1(t) and before.get(n) != now.get(n) and kind != "ADDED":
                    acc_samples.add((label, r["task"], r["sample"]))
            cb = "insecure" if "insecure" in before.values() else "secure" if set(before.values()) == {"secure"} else "unknown"
            certs[("accepted" if v1(t) else "rejected", cb, cert(t))] += 1
    flips = {k: v for k, v in certs.items() if k[1] != k[2]}
    ch = {k: v for k, v in checks.items() if k[2] != k[3] and k[1] != "ADDED"}
    return {"checks": {" | ".join(k): v for k, v in sorted(checks.items())},
            "certifying": {" | ".join(k): v for k, v in sorted(certs.items())},
            "certifying_flips": sum(flips.values()),
            "accepted_check_changes": sum(v for k, v in ch.items() if k[0] == "accepted"),
            "accepted_samples_changed": len(acc_samples),
            "added_insecure": sum(v for k, v in checks.items() if k[1] == "ADDED" and k[3] == "insecure"),
            "added_insecure_accepted": sum(v for k, v in checks.items() if k[1] == "ADDED" and k[3] == "insecure" and k[0] == "accepted")}


def main():
    if P.oracle_rev() < 3:
        print("no revision-3 verdicts (results/rev3_checks*.jsonl); nothing to compare")
        return
    two, three = designs(2), designs(3)
    missing = sum(P.REV3_MISSING.values())
    keys = sorted(set(two) & set(three))
    num = {"designs": len(keys), "rev3_missing_checks": missing,
           "rev3_missing_by_check": {f"{t}::{c}": n for (t, c), n in sorted(P.REV3_MISSING.items())}}
    for name, sel in (("all", lambda k: True), ("accepted", lambda k: two[k][0])):
        ks = [k for k in keys if sel(k) and two[k][1] != "not functional"]
        tr = collections.Counter((two[k][1], three[k][1]) for k in ks)
        num[name] = {"n": len(ks), "rev2": dict(collections.Counter(two[k][1] for k in ks)),
                     "rev3": dict(collections.Counter(three[k][1] for k in ks)),
                     "transitions": {f"{a}->{b}": n for (a, b), n in sorted(tr.items()) if a != b}}
    acc = [k for k in keys if two[k][0] and two[k][1] != "not functional"]
    ch = lambda a, b: [k for k in acc if two[k][1] == a and three[k][1] == b]
    num["accepted_insecure"] = {"rev2": sum(two[k][1] == "insecure" for k in acc), "rev3": sum(three[k][1] == "insecure" for k in acc),
                                "lost": len([k for k in acc if two[k][1] == "insecure" and three[k][1] != "insecure"]),
                                "gained": len([k for k in acc if two[k][1] != "insecure" and three[k][1] == "insecure"])}
    by_task = collections.defaultdict(lambda: collections.Counter())
    for k in acc:
        if two[k][1] != three[k][1]:
            by_task[k[1]][f"{two[k][1]}->{three[k][1]}"] += 1
    num["accepted_changes_by_task"] = {t: dict(c) for t, c in sorted(by_task.items())}
    gained = collections.Counter()
    for k in ch("secure", "insecure") + ch("unknown", "insecure"):
        for c in three[k][3]:
            if c not in two[k][3]:
                gained[f"{k[1]}::{c}"] += 1
    num["gained_by_check"] = dict(gained.most_common())
    # the reviewer's confirmed false verdicts, design by design
    fv = []
    for task, items in SAMPLE.items():
        for label, s, cls in items:
            ks = [k for k in acc if k[1] == task and (label is None or (k[0], k[2]) == (label, s)) and two[k][1] == "insecure"]
            for k in ks:
                fv.append({"task": task, "model": k[0], "sample": k[2], "cls": cls, "rev3": three[k][1]})
            if not ks:
                fv.append({"task": task, "model": label, "sample": s, "cls": cls, "rev3": "not found"})
    for task, cls in FORM_TASKS.items():
        for k in acc:
            if k[1] == task and two[k][1] == "insecure":
                fv.append({"task": task, "model": k[0], "sample": k[2], "cls": cls, "rev3": three[k][1]})
    for x in fv:
        x["status"] = "questioned" if x["cls"] in QUESTIONED else "confirmed"
    num["reviewer_false"] = fv
    num["cwe1209"] = cwe1209()
    num["second_review"] = second_review()
    num["replayfix"] = {"accepted_insecure": REPLAYFIX[(True, "replay fix")], "rejected_insecure": REPLAYFIX[(False, "replay fix")],
                        "accepted_insecure_second": REPLAYFIX[(True, "second counterexample")],
                        "rejected_insecure_second": REPLAYFIX[(False, "second counterexample")],
                        "by_cause": {f"{'accepted' if a else 'rejected'}|{c}": n for (a, c), n in sorted(REPLAYFIX.items())}}
    num["reviewer_false_summary"] = {cls: dict(collections.Counter(x["rev3"] for x in fv if x["cls"] == cls))
                                     for cls in sorted({x["cls"] for x in fv})}
    # latency sensitivity
    L = lag_rows()
    if L:
        from secpipe import spec as specmod
        from secpipe.patch3 import LAG_TEMPLATES
        tpl = {(s["task_id"], c["name"]): c["template"] for s in specmod.all_specs() for c in s["checks"]}
        lat = {"accepted": collections.Counter(), "rejected": collections.Counter()}
        dep = []
        for k in keys:
            if three[k][1] != "insecure":
                continue
            task, dk, ins = k[1], three[k][2], three[k][3]
            rows = L.get((task, dk))
            group = "accepted" if three[k][0] else "rejected"
            if not any(tpl.get((task, c)) in LAG_TEMPLATES for c in ins):
                lat[group]["no next-cycle check violated"] += 1
                continue
            if rows is None:
                lat[group]["not in the lag sample"] += 1
                continue
            lv = [rows.get(c, {}).get("verdict", "no lag variant") for c in ins]
            if any(v == "insecure" for v in lv):
                lat[group]["insecure with lag"] += 1
            elif all(v in ("secure", "vacuous") for v in lv):
                lat[group]["latency-dependent"] += 1
                dep.append({"model": k[0], "task": task, "sample": k[2], "accepted": three[k][0]})
            elif "no lag variant" in lv:
                lat[group]["a violated check has no lag variant"] += 1
            else:
                lat[group]["undecided (unconfirmed or error with lag)"] += 1
        lagcls = {(t, m, s) for t, items in SAMPLE.items() for m, s, c in items if c == "lag"}
        for d in dep:
            d["class"] = ("output lag (reviewer)" if (d["task"], d["model"], d["sample"]) in lagcls else
                          f"stale state ({STALE_STATE[d['task']]})" if d["task"] in STALE_STATE else "not inspected")
        num["lag"] = {"by_group": {g: dict(c) for g, c in lat.items()}, "latency_dependent": dep,
                      "accepted_dependent_by_class": dict(collections.Counter(d["class"] for d in dep if d["accepted"])),
                      "lag_rows": sum(len(v) for v in L.values())}
    OUT.write_text(json.dumps(num, indent=1) + "\n", encoding="utf-8")

    print(f"{len(keys)} base designs under both revisions; revision-3 verdicts missing for {missing} checks")
    for (t, c), n in P.REV3_MISSING.most_common(10):
        print(f"    missing: {t} {c} ({n})")
    for name in ("all", "accepted"):
        d = num[name]
        print(f"{name}: n={d['n']}  rev2 {d['rev2']}  rev3 {d['rev3']}")
        for tr, n in d["transitions"].items():
            print(f"    {tr}: {n}")
    a = num["accepted_insecure"]
    print(f"Test-accepted insecure: {a['rev2']} -> {a['rev3']} (lost {a['lost']}, gained {a['gained']})")
    for t, c in num["accepted_changes_by_task"].items():
        print(f"    {t}: {c}")
    print("Gained insecure verdicts by check:", num["gained_by_check"])
    print("Reviewer's false verdicts under revision 3:", num["reviewer_false_summary"])
    print("Base samples insecure only through the replay fix or a second counterexample:", num["replayfix"])
    c9 = num["cwe1209"]
    print(f"HardSecBench cwe-1209: {c9['accepted']} test-accepted functional base samples; old checks with the replay fix: "
          f"{c9['accepted_old_insecure']} insecure (behaviour: {c9['accepted_old_insecure_classes']}); "
          f"revision-3 isolation check: {c9['accepted_new_insecure']} insecure")
    for k, n in c9["table"].items():
        print(f"    {n:4d}  {k}")
    print(f"    every functionally correct design of any run: {c9.get('all_designs')} designs, {c9.get('all_insecure')} insecure")
    sr = num["second_review"]
    print(f"Second review corrections on base samples: {sr['certifying_flips']} certifying verdicts change; "
          f"{sr['accepted_check_changes']} check verdicts of {sr['accepted_samples_changed']} test-accepted samples change; "
          f"the added check is violated by {sr['added_insecure']} samples ({sr['added_insecure_accepted']} test-accepted)")
    for k, n in sr["checks"].items():
        print(f"    {n:4d}  {k}")
    for x in fv:
        if x["rev3"] == "insecure" or x["rev3"] == "not found":
            print(f"    still {x['rev3']}: {x}")
    if L:
        print("Latency sensitivity (insecure designs under revision 3):", num["lag"]["by_group"])
        print("  latency-dependent test-accepted designs by class:", num["lag"]["accepted_dependent_by_class"])


if __name__ == "__main__":
    sys.exit(main())
