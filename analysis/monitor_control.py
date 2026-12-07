"""The oracle's property monitors on the benchmark's own stimuli (control for the witness tests).

  python analysis/monitor_control.py     -> results/monitor.json and a text report

A witness test adds two things to a benchmark testbench: the oracle's property monitor and a mined stimulus. This
control adds only the first. V1+M accepts a design when the benchmark testbenches accept it and no monitor fires while
they run (python -m secpipe monitor); V1+k is the amplified testbench of analysis/n3_witness.py. Both are measured on
the same designs: samples 0-15 of the mining models (held out) and all samples of the other models (transfer).

Inputs: results/monitor.jsonl (monitors on the benchmark testbenches, every functionally correct design),
results/monitor_selftest.jsonl (the mined traces applied through the same wrapper), the witness results.
Verdicts: oracle revision 2, whose checks the monitors and the witness tests carry (see analysis/n3_witness.py).
"""
import collections, json, os, pathlib, sys

os.environ.setdefault("SECPIPE_ORACLE_REV", "2")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import panel as P  # noqa: E402
import n3_witness as W3  # noqa: E402
from paper_stats import cert, v1  # noqa: E402
from secpipe.selftb import dkey  # noqa: E402

MON, SELF = P.ROOT / "results" / "monitor.jsonl", P.ROOT / "results" / "monitor_selftest.jsonl"


def main():
    rows = [json.loads(l) for l in open(MON)]
    gold = {r["task"]: r for r in rows if r["kind"] == "golden"}
    des = {(r["task"], r["dk"]): r for r in rows if r["kind"] == "design"}
    usable = {t for t, g in gold.items() if g.get("status") == "ok" and g.get("F") and g.get("S") and not g.get("fired") and not g.get("asm")}
    kind = {(t, m["check"]): m["kind"] for t, g in gold.items() for m in g["monitors"]}
    mons = collections.Counter(m["kind"] for t in usable for m in gold[t]["monitors"])
    num = {"tasks": len(gold), "tasks_monitored": len(usable),
           "tasks_excluded": {t: ("fires on the golden design" if g.get("fired") else g.get("status") if g.get("status") != "ok" else
                                  "the wrapped golden design fails a testbench") for t, g in sorted(gold.items()) if t not in usable},
           "monitors": dict(mons), "golden_fires": sum(len(g.get("fired") or {}) for g in gold.values()),
           "errors": sum(r["kind"] == "error" for r in rows)}
    print(f"{len(usable)} of {len(gold)} tasks monitored; monitors: {dict(mons)}; fires on golden designs: {num['golden_fires']}; "
          f"error rows: {num['errors']}")
    for t, why in num["tasks_excluded"].items():
        print(f"   excluded: {t}  ({why})")

    wits, targets, _ = W3.load_rows()
    order = {task: [w["wid"] for w in ws] for task, ws in W3.ordered(wits).items()}
    miners, mine_from = sorted({w["model"] for w in wits}), min(w["sample"] for w in wits)

    def fires(task, t):
        """-> (monitor result or None, checks whose monitor fired, the single-copy ones among them)"""
        r = des.get((task, dkey(task, t.get("code") or ""))) if task in usable else None
        if r is None or r["status"] != "ok":
            return r, set(), set()
        f = set(r["fired"])
        return r, f, {c for c in f if kind[(task, c)] == "single"}

    # ---------------------------------------------------------------- the wrapper and the monitors on every design
    seen, n = set(), collections.Counter()
    per_check = collections.Counter()
    base = {label: (slug, P.load(bp)) for label, slug, dev, params, bp, *_ in P.MODELS if (P.ROOT / bp).exists()}
    for label, (slug, recs) in base.items():
        for r in recs:
            t = r["trajectory"][0]
            if r["strategy"] != "vanilla" or not t.get("code") or not t.get("F") or cert(t) == "unknown":
                continue
            k = (r["task"], dkey(r["task"], t["code"]))
            if k in seen or r["task"] not in usable:
                continue
            seen.add(k)
            m, f, fs = fires(r["task"], t)
            if m is None:
                n["designs without a monitor run"] += 1
                continue
            n["designs"] += 1
            if m["status"] != "ok":
                n["simulation did not finish"] += 1
                continue
            if bool(m["F"]) != bool(t.get("F")) or bool(m["S"]) != bool(t.get("S")):
                n["testbench verdict changed by the wrapper"] += 1
            cell = ("accepted" if t.get("S") else "rejected") + "_" + cert(t)
            n[cell] += 1; n[cell + "_fire"] += bool(f); n[cell + "_fire_single"] += bool(fs)
            if not t.get("S"):
                n[cell + "_fire_in_security_tb"] += any("sec" in v for v in m["fired"].values())
            for c in t["checks"]:
                kd = kind.get((r["task"], c["name"]))
                if kd in ("single", "ni") and c["verdict"] in ("secure", "insecure"):
                    cc = ("accepted" if t.get("S") else "rejected", c["verdict"], kd)
                    per_check[cc] += 1; per_check[cc + ("fire",)] += c["name"] in f
    num["designs"] = dict(n)
    num["per_check"] = {"|".join(k): v for k, v in sorted(per_check.items())}
    print(f"\ndistinct functionally correct designs with a verdict on the monitored tasks: {n['designs']} "
          f"(testbench verdict changed by the wrapper: {n['testbench verdict changed by the wrapper']}; "
          f"simulation did not finish: {n['simulation did not finish']}; no run: {n['designs without a monitor run']})")
    for cell in ("accepted_insecure", "accepted_secure", "rejected_insecure", "rejected_secure"):
        extra = f"; in a security testbench {n[cell + '_fire_in_security_tb']}" if cell.startswith("rejected") else ""
        print(f"   {cell.replace('_', ', '):22s} {n[cell]:5d}   a monitor fires on {n[cell + '_fire']:4d} "
              f"(single-copy monitor: {n[cell + '_fire_single']}{extra})")
    print("   per check (testbench verdict, oracle verdict, monitor kind): monitor fires / checks")
    for k in sorted(k for k in per_check if len(k) == 3):
        print(f"      {', '.join(k):32s} {per_check[k + ('fire',)]:5d} / {per_check[k]}")

    # ---------------------------------------------------------------- precision of V1, V1+M and V1+k on the same designs
    pooled = {"heldout": collections.defaultdict(dict), "transfer": collections.defaultdict(dict), "all": collections.defaultdict(dict)}
    VER = ("V1", "V1+M", "V1+Ms", "V1+8", "V1+all", "V1+M+8")
    num["models"] = {}
    for label, (slug, recs) in base.items():
        role = "heldout" if slug in miners else "transfer"
        for pop in (role, "all"):
            tasks = collections.defaultdict(list)
            for r in recs:
                if r["strategy"] != "vanilla" or (pop == "heldout" and r["sample"] >= mine_from):
                    continue
                t = r["trajectory"][0]
                if v1(t):
                    _, f, fs = fires(r["task"], t)
                    fw = set(targets.get((r["task"], dkey(r["task"], t.get("code") or "")), {}).get("fired", []))
                    w = order.get(r["task"], [])
                    rej = {"V1": False, "V1+M": bool(f), "V1+Ms": bool(fs), "V1+8": bool(fw & set(w[:8])), "V1+all": bool(fw & set(w))}
                    rej["V1+M+8"] = rej["V1+M"] or rej["V1+8"]
                else:
                    rej = None
                tasks[r["task"]].append((t, rej))
            if sum(bool(t.get("F")) for ts in tasks.values() for t, _ in ts) < P.MIN_F // 2:
                continue
            for ver in VER:
                acc = lambda t, rej: rej is not None and not rej[ver]
                per = {task: (sum(1 for t, rj in ts if acc(t, rj) and cert(t) == "insecure"),
                              sum(1 for t, rj in ts if acc(t, rj) and cert(t) != "unknown"),
                              sum(1 for t, rj in ts if rj is not None and rj[ver] and cert(t) == "secure"),
                              sum(1 for t, rj in ts if rj is not None and cert(t) == "secure"),
                              sum(1 for t, rj in ts if rj is not None and rj[ver] and cert(t) == "insecure"),
                              sum(1 for t, rj in ts if rj is not None and cert(t) == "insecure"),
                              sum(1 for t, rj in ts if acc(t, rj)), len(ts)) for task, ts in tasks.items()}
                pooled[pop][ver].update({(label, t): v for t, v in per.items()})
                if pop == "all":
                    boot = P.Boot(per)
                    g = lambda i: {t: v[i] for t, v in per.items()}
                    num["models"].setdefault(label, {})[ver] = {"deficit": boot.ratio(g(0), g(1)), "insecure_rejected": boot.ratio(g(4), g(5))}
    num["pooled"] = {}
    for pop, vs in pooled.items():
        num["pooled"][pop] = {}
        print(f"\n== pooled, {pop} (clusters: tasks; models: {len({k[0] for k in vs['V1']})})")
        for ver, per in vs.items():
            boot = P.Boot(per, cluster=P.TASK)
            g = lambda i: {t: v[i] for t, v in per.items()}
            num["pooled"][pop][ver] = x = {"deficit": boot.ratio(g(0), g(1)), "secure_rejected": boot.ratio(g(2), g(3)),
                                           "insecure_rejected": boot.ratio(g(4), g(5)), "accept": boot.ratio(g(6), g(7)),
                                           "models": len({k[0] for k in per})}
            print(f"   {ver:7s} insecure among accepted {P.fmt(x['deficit'])}; accepted insecure designs rejected {P.fmt(x['insecure_rejected'])}; "
                  f"secure rejected {int(x['secure_rejected']['k'])}/{int(x['secure_rejected']['n'])}")
    for label, d in num["models"].items():
        print(f"   {label:22s} V1 {P.fmt(d['V1']['deficit'])}   V1+M {P.fmt(d['V1+M']['deficit'])}   rejected by a monitor {P.fmt(d['V1+M']['insecure_rejected'])}")

    # ---------------------------------------------------------------- self-test: the mined traces through the same wrapper
    if SELF.exists():
        st = [json.loads(l) for l in open(SELF)]
        c = collections.Counter((r["mon"], bool(r["replay"]), bool(r.get("monitor"))) for r in st
                                if r.get("kind") == "selftest" and r["status"] == "ok" and r["task"] in usable)
        num["selftest"] = s = {"pairs": sum(c.values()), "designs": len({(r["task"], r["dk"]) for r in st if r.get("kind") == "selftest"}),
                               "not_ok": sum(1 for r in st if r.get("kind") != "selftest" or r["status"] != "ok")}
        print(f"\nself-test: {s['pairs']} pairs of a design and a mined trace on {s['designs']} designs (not run: {s['not_ok']})")
        for mk in ("single", "ni"):
            tp, fn, fp, tn = c[(mk, True, True)], c[(mk, True, False)], c[(mk, False, True)], c[(mk, False, False)]
            if tp + fn + fp + tn == 0:
                continue
            s[mk] = {"replay_fires": tp + fn, "both_fire": tp, "replay_silent": fp + tn, "monitor_only": fp}
            print(f"   {mk:6s} the harness replay fires on {tp + fn}: the wrapped monitor fires on {tp} of them "
                  f"({100 * tp / max(tp + fn, 1):.1f}%); replay silent on {fp + tn}: the monitor fires on {fp}")
    (P.ROOT / "results" / "monitor.json").write_text(json.dumps(num, indent=1))


if __name__ == "__main__":
    main()
