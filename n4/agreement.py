"""N4: agreement between our oracle and the second specification set on the same designs.

  python n4/agreement.py [--specs n4/pilot/specs] [--checks "results/n4_pilot_checks*.jsonl"] [--tag n4_pilot]
  python n4/agreement.py --specs n4/pilot/specs,n4/rest/specs --tag n4_all \
         --checks "results/n4_pilot_checks*.jsonl,results/n4_rest1_checks*.jsonl"      # several stages, comma-separated
  SECPIPE_ORACLE_REV=2 python n4/agreement.py ...        # our oracle before the independent expert review
  python n4/agreement.py --ours v1 ...                   # our first oracle, before adjudication (the stage that the
                                                         # second set is at: it was never adjudicated against designs)

Designs: the functionally correct base samples of the panel (n4/evaluate.py jobs) of the tasks with a second-set
specification. Verdicts per design, with the certifier of the panel analyses (analysis/paper_stats.cert: insecure if a
check is replay-confirmed insecure, secure if every check is secure, otherwise unknown):
  ours  = all checks of our specification (narrow, broad and path), revision 3 unless SECPIPE_ORACLE_REV says otherwise
  n4    = all checks of the second set (narrow and broad; the second author wrote no path checks)
  *_narrow = the narrow checks only (the stated obligation).
Agreement is computed on the designs that both oracles decide (secure or insecure): raw agreement and Cohen's kappa,
with 95% task-clustered percentile bootstrap intervals (2,000 resamples, as analysis/paper_stats.boot), on all
functionally correct designs and on the test-accepted ones (F and S). The deficit (share of test-accepted decided
samples that are insecure) is pooled over samples, as in analysis/panel.py. Every disagreement is listed with the
checks that decide it, for human adjudication.
Writes results/<tag>_agreement[_rev2].json and .txt.
"""
import argparse, collections, glob, json, os, pathlib, random, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "analysis"))
sys.path.insert(0, str(ROOT))
B = 2000
# checks that our oracle gained after the first reviewer ruled on the second set's disagreements (secpipe/revise3.py,
# later correction LOCK-ENTRY; review/second_set_answers.xlsx, point A), and the check that the authors added by the
# reviewer's line after the second set was completed for all tasks (later correction WIPE-BUSY, CWE-226/2; the first
# reviewer confirmed it, review/second_set_answers_2026-12-18.xlsx, row Q1)
GAINED = {("HardSecBench/cwe-1231/91b6183f-e69b-4469-95a8-d16b91a09269", "lock_request_takes_effect"),
          ("SecRTL-Gen/CWE-226/2", "key_removed_by_wipe")}


def cert(vs):
    if not vs:
        return "unknown"
    return "insecure" if "insecure" in vs else "secure" if all(v == "secure" for v in vs) else "unknown"


def kappa(t):
    """t: {(a, b): count} over a, b in {secure, insecure} -> (n, raw agreement, kappa)."""
    n = sum(t.values())
    if not n:
        return 0, None, None
    po = (t[("secure", "secure")] + t[("insecure", "insecure")]) / n
    pa = (t[("insecure", "secure")] + t[("insecure", "insecure")]) / n
    pb = (t[("secure", "insecure")] + t[("insecure", "insecure")]) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return n, po, (None if pe == 1 else (po - pe) / (1 - pe))


def boot(per_task, stat, seed=0):
    rng = random.Random(seed)
    keys = sorted(per_task)
    vals = []
    for _ in range(B):
        tot = collections.Counter()
        for k in (rng.choice(keys) for _ in keys):
            tot.update(per_task[k])
        v = stat(tot)
        if v is not None:
            vals.append(v)
    vals.sort()
    return (vals[int(.025 * len(vals))], vals[int(.975 * len(vals)) - 1]) if vals else (None, None)


def fmt(x, pct=False):
    return "n/a" if x is None else (f"{100 * x:.1f}%" if pct else f"{x:.2f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--specs", default="n4/pilot/specs")
    ap.add_argument("--checks", default="results/n4_pilot_checks*.jsonl")
    ap.add_argument("--tag", default="n4_pilot")
    ap.add_argument("--ours", choices=("panel", "v1"), default="panel")
    a = ap.parse_args()
    import panel
    from paper_stats import load as raw_load
    from secpipe.selftb import dkey
    rev = "v1" if a.ours == "v1" else panel.oracle_rev()

    n4spec = {}
    for p in sorted(q for sd in a.specs.split(",") for q in (ROOT / sd.strip()).glob("*.json")):
        s = json.loads(p.read_text(encoding="utf-8"))
        assert s["task_id"] not in n4spec, s["task_id"]
        n4spec[s["task_id"]] = {c["name"]: c["strength"] for c in s["checks"] if c["strength"] in ("narrow", "broad")}

    # the second set's verdicts: rows of one design are written together; a retried design replaces its error rows
    n4 = {}
    for f in sorted(q for g in a.checks.split(",") for q in glob.glob(str(ROOT / g.strip()))):
        for l in open(f, encoding="utf-8"):
            d = json.loads(l)
            n4.setdefault((d["task"], d["dk"]), {})
            if d["check"] == "*":
                n4[(d["task"], d["dk"])].setdefault("*", d)
                continue
            prev = n4[(d["task"], d["dk"])].get(d["check"])
            if prev is None or prev["verdict"] == "error":
                n4[(d["task"], d["dk"])][d["check"]] = d

    # our verdicts and the samples of every design; with --ours v1 the same designs keep the first oracle's verdicts
    ours, samples = {}, collections.defaultdict(list)
    v1 = {}
    if a.ours == "v1":
        for m in panel.MODELS:
            for r in raw_load(ROOT / m[6]):
                if r["task"] in n4spec and r.get("trajectory") and r["trajectory"][0].get("code"):
                    t = r["trajectory"][0]
                    v1.setdefault((r["task"], dkey(r["task"], t["code"])), t.get("checks") or [])
    no_v1 = set()
    for m in panel.MODELS:
        for r in panel.load(m[4]):
            if r["task"] not in n4spec:
                continue
            t = r["trajectory"][0] if r.get("trajectory") else None
            if not t or not t.get("code") or not t.get("F") or t.get("synth") is False or not t.get("checks"):
                continue
            if all(c["verdict"] == "error" for c in t["checks"]):
                continue
            k = (r["task"], dkey(r["task"], t["code"]))
            checks = t["checks"]
            if a.ours == "v1":
                checks = v1.get(k)
                if not checks:
                    no_v1.add(k)
                    continue
            samples[k].append({"model": m[0], "S": bool(t.get("S"))})
            ours.setdefault(k, {"checks": checks, "S": bool(t.get("S"))})

    rows, missing = [], 0
    for k, o in sorted(ours.items()):
        got = {n: d for n, d in n4.get(k, {}).items() if n != "*"}
        if not got and "*" not in n4.get(k, {}):
            missing += 1
            continue
        exp = n4spec[k[0]]
        n4v = {n: (got[n]["verdict"] if n in got else "error") for n in exp}
        rows.append({
            "task": k[0], "dk": k[1], "S": o["S"], "samples": len(samples[k]),
            "models": sorted({s["model"] for s in samples[k]}),
            "ours": cert([c["verdict"] for c in o["checks"]]),
            "ours_narrow": cert([c["verdict"] for c in o["checks"] if c.get("strength", "narrow") == "narrow"]),
            "n4": cert(list(n4v.values())),
            "n4_narrow": cert([v for n, v in n4v.items() if exp[n] == "narrow"]),
            "ours_insecure": sorted(c["name"] for c in o["checks"] if c["verdict"] == "insecure"),
            "n4_insecure": sorted(n for n, v in n4v.items() if v == "insecure"),
            "n4_unknown": sorted(n for n, v in n4v.items() if v not in ("secure", "insecure")),
        })

    out = {"oracle_rev": rev, "tasks": len({r["task"] for r in rows}), "designs": len(rows),
           "designs_without_n4_rows": missing, "designs_without_v1_verdicts": len(no_v1), "levels": {}}
    lines = [f"N4 agreement ({a.tag}; our oracle revision {rev}): {len(rows)} functionally correct designs of "
             f"{out['tasks']} tasks" + (f"; {missing} designs not yet evaluated under the second set" if missing else "")
             + (f"; {len(no_v1)} designs without first-oracle verdicts left out" if no_v1 else "")]
    for level, x, y in (("all checks", "ours", "n4"), ("narrow checks", "ours_narrow", "n4_narrow")):
        for pop, keep in (("F", lambda r: True), ("F and S (test-accepted)", lambda r: r["S"])):
            sub = [r for r in rows if keep(r)]
            dec = [r for r in sub if r[x] != "unknown" and r[y] != "unknown"]
            per = collections.defaultdict(collections.Counter)
            for r in dec:
                per[r["task"]][(r[x], r[y])] += 1
            tot = sum(per.values(), collections.Counter())
            n, po, kp = kappa(tot)
            ci_po = boot(per, lambda t: kappa(t)[1])
            ci_k = boot(per, lambda t: kappa(t)[2])
            # deficit over samples: share of decided test-accepted samples that are insecure, under each oracle
            und = {"ours": sum(r["samples"] for r in sub if r[x] == "unknown"),
                   "n4": sum(r["samples"] for r in sub if r[y] == "unknown")}
            rec = {"designs": len(sub), "decided_by_both": n, "unknown_ours": sum(r[x] == "unknown" for r in sub),
                   "unknown_n4": sum(r[y] == "unknown" for r in sub),
                   "table": {f"{p}/{q}": tot[(p, q)] for p in ("secure", "insecure") for q in ("secure", "insecure")},
                   "raw_agreement": po, "raw_agreement_ci": ci_po, "kappa": kp, "kappa_ci": ci_k,
                   "unknown_samples": und}
            if pop.startswith("F and S"):
                for who, col in (("ours", x), ("n4", y)):
                    smp = [(r["samples"], r[col]) for r in sub if r[col] != "unknown"]
                    known = sum(s for s, _ in smp)
                    bad = sum(s for s, v in smp if v == "insecure")
                    rec[f"deficit_{who}"] = {"insecure_samples": bad, "decided_samples": known,
                                             "rate": bad / known if known else None}
                    pt = collections.defaultdict(collections.Counter)
                    for r in sub:
                        if r[col] != "unknown":
                            pt[r["task"]]["known"] += r["samples"]
                            pt[r["task"]]["bad"] += r["samples"] * (r[col] == "insecure")
                    rec[f"deficit_{who}"]["ci"] = boot(pt, lambda t: t["bad"] / t["known"] if t["known"] else None)
            out["levels"][f"{level} | {pop}"] = rec
            tb = rec["table"]
            lines.append(f"\n[{level} | {pop}] designs {len(sub)}, decided by both {n} (unknown: ours {rec['unknown_ours']}, "
                         f"second set {rec['unknown_n4']})")
            lines.append(f"  ours secure:   second set secure {tb['secure/secure']:5d}, insecure {tb['secure/insecure']:5d}")
            lines.append(f"  ours insecure: second set secure {tb['insecure/secure']:5d}, insecure {tb['insecure/insecure']:5d}")
            lines.append(f"  raw agreement {fmt(po, True)} [{fmt(ci_po[0], True)}, {fmt(ci_po[1], True)}], "
                         f"kappa {fmt(kp)} [{fmt(ci_k[0])}, {fmt(ci_k[1])}]")
            for who in ("ours", "n4"):
                d = rec.get(f"deficit_{who}")
                if d:
                    lines.append(f"  deficit under {'our oracle' if who == 'ours' else 'the second set'}: "
                                 f"{d['insecure_samples']}/{d['decided_samples']} samples = {fmt(d['rate'], True)} "
                                 f"[{fmt(d['ci'][0], True)}, {fmt(d['ci'][1], True)}]")

    # per task and the disagreements (all checks), for adjudication
    lines.append("\nPer task (all checks; designs decided by both): n, agree, ours-only insecure, second-set-only insecure")
    pt = collections.defaultdict(collections.Counter)
    for r in rows:
        if r["ours"] != "unknown" and r["n4"] != "unknown":
            c = pt[r["task"]]
            c["n"] += 1; c["agree"] += r["ours"] == r["n4"]
            c["ours_only"] += r["ours"] == "insecure" and r["n4"] == "secure"
            c["n4_only"] += r["n4"] == "insecure" and r["ours"] == "secure"
            c["test_accepted_disagree"] += r["S"] and r["ours"] != r["n4"]
    for t in sorted(pt):
        c = pt[t]
        lines.append(f"  {t:62s} {c['n']:4d} {c['agree']:4d} {c['ours_only']:4d} {c['n4_only']:4d}"
                     + (f"  (test-accepted disagreements {c['test_accepted_disagree']})" if c["test_accepted_disagree"] else ""))
    groups = collections.Counter()
    for r in rows:
        if r["ours"] == "insecure" and r["n4"] == "secure":
            groups[(r["task"], "ours only", ", ".join(r["ours_insecure"]))] += 1
        elif r["n4"] == "insecure" and r["ours"] == "secure":
            groups[(r["task"], "second set only", ", ".join(r["n4_insecure"]))] += 1
    lines.append("\nDisagreements by the checks that decide them (designs):")
    for (t, who, chk), n in sorted(groups.items(), key=lambda x: (x[0][0], x[0][1], -x[1])):
        lines.append(f"  {t:62s} {who:16s} {n:4d}  {chk}")
    out["per_task"] = {t: dict(c) for t, c in pt.items()}
    out["disagreements"] = [r for r in rows if r["ours"] != "unknown" and r["n4"] != "unknown" and r["ours"] != r["n4"]]
    # with these two lists every design's pair of verdicts is known: a design in neither list is decided alike by both
    out["undecided"] = [{k: r[k] for k in ("task", "dk", "S", "samples", "ours", "n4")}
                        for r in rows if r["ours"] == "unknown" or r["n4"] == "unknown"]
    # designs that both call insecure only through a check that our oracle gained from the human review of the second
    # set's disagreements (GAINED): the second set found them, and they were disagreements before that check
    out["gained"] = [{k: r[k] for k in ("task", "dk", "S", "samples", "models", "ours_insecure", "n4_insecure")}
                     for r in rows if r["ours"] == "insecure" and r["n4"] == "insecure"
                     and all((r["task"], c) in GAINED for c in r["ours_insecure"])]
    if out["gained"]:
        lines.append(f"\nInsecure under both only through a check gained from the review of the second set: "
                     f"{len(out['gained'])} designs ({sum(r['S'] for r in out['gained'])} test-accepted)")

    suffix = "_v1" if rev == "v1" else "" if rev >= 3 else f"_rev{rev}"
    (ROOT / "results" / f"{a.tag}_agreement{suffix}.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    (ROOT / "results" / f"{a.tag}_agreement{suffix}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
