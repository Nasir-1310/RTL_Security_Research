"""Validity of the oracle: effect of the adjudication (revision 1 -> 2) and of gate G4, adequacy of the proof bound,
unbounded proofs, prover/simulator consistency, and a classification of what the benchmark testbenches miss.

  python analysis/validity.py     -> results/validity.json and a text report
"""
import collections, json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import panel as P  # noqa: E402
from paper_stats import cert, v1, v5  # noqa: E402
from secpipe import spec as specmod  # noqa: E402
from secpipe.adjudicate import NI_REQUEST_TASKS, SHADOW_TASKS  # noqa: E402
from secpipe.selftb import dkey  # noqa: E402

WIT = "kaggle/out/witness/results/witness.jsonl"
DEEP = "kaggle/out/deep/results/deep.jsonl"


def kind(task):
    """Adjudication class of a task whose specification changed in revision 2."""
    if task in [f"SecRTL-Gen/CWE-226/{n}" for n in NI_REQUEST_TASKS]:
        return "NI-window"
    if task in [f"SecRTL-Gen/CWE-1189/{n}" for n in SHADOW_TASKS] or task == "SecRTL-Gen/CWE-1262/3" or "/cwe-1242/" in task:
        return "behaviour"
    if "/cwe-1232/" in task:
        return "intent"
    if "/cwe-1224/" in task:
        return "latency"
    if "/cwe-1264/" in task:
        return "added"
    return None


# ------------------------------------------------------------------------------------------------ revision 1 -> 2
def adjudication():
    out, tot, tasks_v1, tasks_v2 = {}, collections.Counter(), set(), set()
    for label, slug, dev, params, bp, rps, v1b, v1r, *_ in P.MODELS:
        if not ((P.ROOT / bp).exists() and (P.ROOT / v1b).exists()):
            continue
        old = {(r["task"], r["sample"]): r["trajectory"][0] for r in P.load(v1b) if r["strategy"] == "vanilla"}
        c = collections.Counter()
        for r in P.load(bp):
            if r["strategy"] != "vanilla":
                continue
            t = r["trajectory"][0]; o = old.get((r["task"], r["sample"]))
            if o is None or not t.get("F"):
                continue
            c["F"] += 1
            c["F_nonsynth"] += t.get("synth") is False
            if t.get("synth") is False:
                pr = " ".join(t.get("synth_problems", []))
                c["g4:" + ("drivers" if "multiple conflicting drivers" in pr else "loop" if "logic loop" in pr else "other")] += 1
            if not v1(t):
                c["rej_ins_v1"] += cert(o) == "insecure"; c["rej_ins_v2"] += cert(t) == "insecure"
                c["rej_sec_v1"] += cert(o) == "secure"; c["rej_sec_v2"] += cert(t) == "secure"
                c["rej_sec_v1_nonsynth"] += cert(o) == "secure" and t.get("synth") is False
                continue
            c["acc"] += 1
            c["acc_nonsynth"] += t.get("synth") is False
            c["acc_ins_v1"] += cert(o) == "insecure"; c["acc_ins_v2"] += cert(t) == "insecure"
            if cert(o) == "insecure":
                tasks_v1.add(r["task"])
            if cert(t) == "insecure":
                tasks_v2.add(r["task"])
            c["acc_sec_v1"] += cert(o) == "secure"; c["acc_sec_v2"] += cert(t) == "secure"
            if cert(o) == "insecure" and cert(t) != "insecure":
                c["removed:" + ("G4" if t.get("synth") is False else kind(r["task"]) or "other")] += 1
            if cert(o) != "insecure" and cert(t) == "insecure":
                c["new:" + (kind(r["task"]) or "other")] += 1
            if cert(o) == "secure" and cert(t) != "secure":
                c["secure_lost:" + ("G4" if t.get("synth") is False else kind(r["task"]) or "other")] += 1
        if c["F"] < P.MIN_F:                 # too few functional designs (OLMo-3): not part of the analysed panel
            continue
        out[label] = dict(c); tot.update(c)
        d1 = c["acc_ins_v1"] / max(c["acc_ins_v1"] + c["acc_sec_v1"], 1); d2 = c["acc_ins_v2"] / max(c["acc_ins_v2"] + c["acc_sec_v2"], 1)
        print(f"{label:22s} F {c['F']:5d} non-synth {100*c['F_nonsynth']/c['F']:5.1f}% | accepted {c['acc']:5d} (non-synth {c['acc_nonsynth']:4d}) "
              f"| accepted insecure v1 {c['acc_ins_v1']:4d} -> v2 {c['acc_ins_v2']:4d} | deficit {100*d1:.1f}% -> {100*d2:.1f}% | "
              + ", ".join(f"{k} {v}" for k, v in sorted(c.items()) if ":" in k))
    tot["tasks_acc_ins_v1"], tot["tasks_acc_ins_v2"] = len(tasks_v1), len(tasks_v2)
    out["_total"] = dict(tot)
    print("total:", ", ".join(f"{k} {v}" for k, v in sorted(tot.items())))
    return out


# ------------------------------------------------------------------------------------------------ bound adequacy
def depth():
    if not (P.ROOT / WIT).exists():
        return None
    rows = [json.loads(l) for l in open(P.ROOT / WIT)]
    d = [r for r in rows if r["kind"] == "depth" and r.get("min_depth")]
    if not d:
        return None
    c = collections.Counter(r["min_depth"] for r in d)
    cum, acc = {}, 0
    for k in range(1, max(c) + 1):
        acc += c.get(k, 0); cum[k] = acc / len(d)
    bound = collections.Counter(r["D"] for r in d)
    out = {"checks": len(d), "designs": len({(r["task"], r["dk"]) for r in d}), "max": max(c), "hist": dict(sorted(c.items())), "cum": cum,
           "bounds": dict(bound), "not_reproduced": sum(1 for r in rows if r["kind"] == "depth" and not r.get("min_depth"))}
    print(f"minimal counterexample depth: {out['checks']} violated checks of {out['designs']} designs; max {out['max']}; "
          + ", ".join(f"<= {k}: {100*v:.1f}%" for k, v in cum.items()) + f"; oracle bounds {dict(bound)}")
    return out


def deep():
    if not (P.ROOT / DEEP).exists():
        return None
    rows = [json.loads(l) for l in open(P.ROOT / DEEP)]
    loc = P.ROOT / "results" / "deep_local.jsonl"          # checks added after the Kaggle run, proved locally
    if loc.exists():
        rows += [json.loads(l) for l in open(loc)]
    # a run that stops at its deadline may leave the designs in flight with a part of their checks: keep complete designs
    expected = {s["task_id"]: sum(c.get("strength") != "behaviour" for c in s["checks"]) for s in specmod.all_specs()}
    out = {"errors": sum(r.get("kind") == "error" for r in rows)}
    for kd in ("golden", "design"):
        rs = [r for r in rows if r.get("kind") == kd]
        if kd == "design":
            n = collections.Counter((r["task"], r["dk"]) for r in rs)
            # complete designs that are still certified secure (revision 2 with the cwe-1222 check, strict G4)
            secure = set()
            for label, slug, dev, params, bp, *_ in P.MODELS:
                if (P.ROOT / bp).exists():
                    for r in P.load(bp):
                        t = r["trajectory"][0]
                        if r["strategy"] == "vanilla" and t.get("F") and cert(t) == "secure":
                            secure.add((r["task"], dkey(r["task"], t["code"])))
            rs = [r for r in rs if n[(r["task"], r["dk"])] == expected.get(r["task"]) and (r["task"], r["dk"]) in secure]
            out["design_coverage"] = {"secure_distinct": len(secure), "covered": len({(r["task"], r["dk"]) for r in rs})}
            print(f"deep/design coverage: {out['design_coverage']['covered']} of {len(secure)} distinct certified-secure functional base designs")
        if not rs:
            continue
        ub = lambda r: r.get("induct") == "proved" or r.get("pdr") == "pass"
        flips = [r for r in rs if r.get("bmc2x") == "cex" or r.get("bmc4x") == "cex"]
        byt = collections.defaultdict(lambda: [0, 0])
        for r in rs:
            byt[r.get("template")][1] += 1; byt[r.get("template")][0] += ub(r)
        out[kd] = {"checks": len(rs), "designs": len({(r["task"], r["dk"]) for r in rs}), "bmc2x_proved": sum(r.get("bmc2x") == "proved_bmc" for r in rs),
                   "flips": len(flips), "induction": sum(r.get("induct") == "proved" for r in rs), "pdr": sum(r.get("pdr") == "pass" for r in rs),
                   "unbounded": sum(ub(r) for r in rs), "pdr_status": dict(collections.Counter(r.get("pdr") for r in rs if r.get("pdr"))),
                   "by_template": {k: v for k, v in sorted(byt.items(), key=lambda x: str(x[0]))},
                   "designs_fully_unbounded": sum(1 for v in _group(rs).values() if all(ub(r) for r in v)),
                   "models": dict(collections.Counter(r["model"] for r in rs if r["check"] == rs[0]["check"] or True)) if kd == "design" else None}
        o = out[kd]
        print(f"deep/{kd}: {o['checks']} checks of {o['designs']} designs; twice the bound still proves {o['bmc2x_proved']} (violations found: {o['flips']}); "
              f"unbounded: induction {o['induction']}, PDR {o['pdr']} -> {100*o['unbounded']/o['checks']:.1f}% of checks, "
              f"{o['designs_fully_unbounded']}/{o['designs']} designs with every check unbounded; PDR outcomes {o['pdr_status']}")
    return out


def _group(rs):
    g = collections.defaultdict(list)
    for r in rs:
        g[(r["task"], r["dk"])].append(r)
    return g


def witness_consistency():
    """Certified-secure accepted designs on which a mined witness test fires in simulation (prover/simulator disagreement)."""
    if not (P.ROOT / WIT).exists():
        return None
    fired = {(r["task"], r["dk"]): r["fired"] for r in (json.loads(l) for l in open(P.ROOT / WIT)) if r["kind"] == "target"}
    n = bad = 0
    for label, slug, dev, params, bp, *_ in P.MODELS:
        if not (P.ROOT / bp).exists():
            continue
        for r in P.load(bp):
            t = r["trajectory"][0]
            if r["strategy"] == "vanilla" and v1(t) and cert(t) == "secure" and (r["task"], dkey(r["task"], t["code"])) in fired:
                n += 1; bad += bool(fired[(r["task"], dkey(r["task"], t["code"]))])
    print(f"witness consistency: {bad} of {n} certified-secure accepted samples (on tasks with witnesses) fire a witness test in simulation")
    return {"secure_accepted_checked": n, "fired": bad}


# ------------------------------------------------------------------------------------------------ what the tests miss
CLASSES = collections.OrderedDict([
    ("qualifier", "a qualifier of the access condition is not enforced (the test violates all qualifiers at once)"),
    ("path", "the protected state changes through an unqualified path (no strobe, other address, other register)"),
    ("stale", "a value is exposed because it is not cleared (the test starts from the reset state)"),
    ("read", "an unauthorized read returns data"),
    ("remanence", "sensitive data stays observable after completion or wipe"),
    ("state", "lock, precedence or state-machine corner (stale control state, lock cleared, fixed identity not enforced)"),
])


def blind_class(task, bad):
    if "/CWE-226/" in task:
        return "remanence"
    if task == "SecRTL-Gen/CWE-1262/3" or "/cwe-1279/" in task or "/cwe-1258/" in task or "/cwe-1431/" in task or "/cwe-1264/" in task:
        return "stale"
    if any(n.startswith("path_read_") or n in ("denied_read_returns_zero", "path_unauthorized_request_keeps_rdata", "path_nonsecure_read") for n in bad) \
            and not any(n in bad for n in ("denied_write_has_no_effect", "only_authorized_writes_modify")):
        return "read"
    if task.startswith("SecRTL-Gen/CWE-12") and "CWE-1260" not in task or task.startswith("SecRTL-Gen/CWE-1189"):
        q = [n for n in bad if n.startswith("path_")]
        if any(n in ("path_no_strobe", "path_wrong_addr", "path_not_write", "path_lo_no_strobe", "path_lo_on_hi_write") for n in q) or \
                (bad <= {"only_authorized_writes_modify"}):
            return "path"
        if q or "denied_write_has_no_effect" in bad or "unauthorized_request_not_served" in bad or "served_only_if_authorized" in bad:
            return "qualifier"
    if any(k in task for k in ("/cwe-1268/", "/cwe-1257/", "/cwe-1262/", "/cwe-1220/", "/cwe-1267/", "/cwe-1189/", "/cwe-1222/", "/cwe-1223/", "/cwe-1233/")):
        return "qualifier" if not any("alias" in n for n in bad) else "path"
    return "state"


def taxonomy():
    cnt, tasks, models, ex = collections.Counter(), collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(collections.Counter)
    narrow = collections.Counter()
    for label, slug, dev, params, bp, *_ in P.MODELS:
        if not (P.ROOT / bp).exists():
            continue
        for r in P.load(bp):
            t = r["trajectory"][0]
            if r["strategy"] != "vanilla" or not (v1(t) and cert(t) == "insecure"):
                continue
            bad = {c["name"] for c in t["checks"] if c["verdict"] == "insecure"}
            k = blind_class(r["task"], bad)
            cnt[k] += 1; tasks[k].add(r["task"]); models[k].add(label); ex[k][r["task"]] += 1
            narrow[k] += t.get("formal_narrow") == "insecure"
    n = sum(cnt.values())
    out = {"total": n, "tasks": len(set().union(*tasks.values())) if tasks else 0, "classes": {}}
    print(f"test-accepted insecure designs (adjudicated oracle): {n} on {out['tasks']} tasks")
    for k, desc in CLASSES.items():
        if not cnt[k]:
            continue
        out["classes"][k] = {"n": cnt[k], "share": cnt[k] / n, "tasks": len(tasks[k]), "models": len(models[k]),
                             "stated_obligation": narrow[k], "top": ex[k].most_common(3), "description": desc}
        print(f"   {k:10s} {cnt[k]:4d} ({100*cnt[k]/n:4.1f}%) tasks {len(tasks[k]):2d} models {len(models[k])} violates stated obligation {narrow[k]:4d} | "
              + "; ".join(f"{t.split('/', 1)[1][:16]} {c}" for t, c in ex[k].most_common(3)))
    return out


def main():
    num = {}
    print("== revision 1 -> 2 on base samples"); num["adjudication"] = adjudication()
    print("\n== bound adequacy"); num["depth"] = depth(); num["deep"] = deep()
    print(); num["witness_consistency"] = witness_consistency()
    print("\n== what the benchmark security testbenches miss"); num["taxonomy"] = taxonomy()
    (P.ROOT / "results" / "validity.json").write_text(json.dumps(num, indent=1, default=list))


if __name__ == "__main__":
    main()
