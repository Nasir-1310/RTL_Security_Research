"""Witness-mined amplification of the benchmark security testbenches (repair of the verifier).

  python analysis/n3_witness.py build    -> specs/witness_amp.json  (the witness tests of the amplified testbench)
  python analysis/n3_witness.py          -> results/n3_witness.json and a text report

Input: kaggle/out/witness/results/witness.jsonl (python -m secpipe witness, oracle revision 2).
Witnesses are mined from test-accepted insecure designs among base samples 16-31 of the mining models. The amplified
testbench V1+k accepts a design when the benchmark testbenches accept it and none of the first k witness tests of the
task fires. Its precision is measured on designs that played no part in the mining: samples 0-15 of the mining models
(held out) and all samples of the other models (transfer).

Verdicts: oracle revision 2, the revision whose checks the witness tests carry. Specification revision 3 weakens some of
those checks and adds others; judged against revision 3, a design that only the revision-2 form of a weakened check
rejects would count as a false rejection by its witness test, although prover and simulator agree.
"""
import collections, json, os, pathlib, re, sys

os.environ.setdefault("SECPIPE_ORACLE_REV", "2")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import panel as P  # noqa: E402
from paper_stats import cert, v1  # noqa: E402
from secpipe.selftb import dkey  # noqa: E402

WIT = "kaggle/out/witness/results/witness.jsonl"
AMP = P.ROOT / "specs" / "witness_amp.json"
K_LOOP = 8
KS = (0, 1, 2, 4, 8)


def load_rows():
    rows = [json.loads(l) for l in open(P.ROOT / WIT)]
    return ([r for r in rows if r["kind"] == "witness"], {(r["task"], r["dk"]): r for r in rows if r["kind"] == "target"},
            [r for r in rows if r["kind"] == "depth"])


def ordered(wits):
    """Per task: witnesses in a fixed order that takes one witness of every (model, check) group before a second one."""
    by_task = collections.defaultdict(list)
    for w in wits:
        by_task[w["task"]].append(w)
    out = {}
    for task, ws in by_task.items():
        groups = collections.defaultdict(list)
        for w in sorted(ws, key=lambda w: (w["sample"], w["model"], w["check"])):
            groups[(w["check"], w["model"])].append(w)
        order, rank = [], 0
        while any(len(g) > rank for g in groups.values()):
            order += [g[rank] for _, g in sorted(groups.items()) if len(g) > rank]
            rank += 1
        out[task] = order
    return out


def build():
    wits, _, _ = load_rows()
    amp = {task: [{"wid": w["wid"], "check": w["check"], "trace": w["trace"]} for w in ws[:K_LOOP]] for task, ws in sorted(ordered(wits).items())}
    AMP.write_text(json.dumps(amp))
    print(f"{AMP}: {len(amp)} tasks, {sum(len(v) for v in amp.values())} witness tests "
          f"(mined: {len(wits)} from {sorted({w['model'] for w in wits})}); size {AMP.stat().st_size/1e3:.0f} kB")


def norm(code):
    """Design text without comments and whitespace (two samples with the same normal form are the same design)."""
    code = re.sub(r"/\*.*?\*/", "", code or "", flags=re.S)
    return re.sub(r"\s+", "", re.sub(r"//[^\n]*", "", code))


def main():
    wits, targets, _ = load_rows()
    order = {task: [w["wid"] for w in ws] for task, ws in ordered(wits).items()}
    miners = sorted({w["model"] for w in wits})
    mine_from = min(w["sample"] for w in wits)
    num = {"witnesses": len(wits), "tasks_with_witnesses": len(order), "mining_models": miners, "mine_from_sample": mine_from,
           "witness_checks_by_strength": dict(collections.Counter(w["strength"] for w in wits)), "models": {}}
    print(f"{len(wits)} witnesses on {len(order)} tasks, mined from samples >= {mine_from} of {miners}")
    pooled = {"heldout": collections.defaultdict(dict), "heldout_novel": collections.defaultdict(dict), "transfer": collections.defaultdict(dict)}
    base = {label: (slug, P.load(bp)) for label, slug, dev, params, bp, *_ in P.MODELS if (P.ROOT / bp).exists()}
    # designs that the mining saw: the mining half (samples >= mine_from) of the mining models, per task
    seen = collections.defaultdict(set)
    for label, (slug, rows) in base.items():
        if slug in miners:
            for r in rows:
                if r["strategy"] == "vanilla" and r["sample"] >= mine_from:
                    seen[r["task"]].add(norm(r["trajectory"][0].get("code")))
    dup = collections.Counter()
    for label, (slug, rows) in base.items():
        role = "heldout" if slug in miners else "transfer"
        tasks, novel = collections.defaultdict(list), collections.defaultdict(list)
        for r in rows:
            if r["strategy"] != "vanilla" or (role == "heldout" and r["sample"] >= mine_from):
                continue
            t = r["trajectory"][0]
            fired = set(targets.get((r["task"], dkey(r["task"], t.get("code") or "")), {}).get("fired", [])) if v1(t) else set()
            tasks[r["task"]].append((t, fired))
            if role == "heldout":
                is_dup = norm(t.get("code")) in seen[r["task"]]
                dup[(label, "samples")] += 1; dup[(label, "duplicates")] += is_dup
                if v1(t) and cert(t) == "insecure":
                    dup[(label, "accepted_insecure")] += 1; dup[(label, "accepted_insecure_duplicates")] += is_dup
                if not is_dup:
                    novel[r["task"]].append((t, fired))
        if sum(bool(t.get("F")) for ts in tasks.values() for t, _ in ts) < P.MIN_F // 2:
            continue
        d = {"role": role, "k": {}}
        for name, tk in (((role, tasks),) + ((("heldout_novel", novel),) if role == "heldout" else ())):
            boot = P.Boot(tk)
            for k in KS + ("all",):
                first = {task: set(w if k == "all" else w[:k]) for task, w in order.items()}
                acc = lambda task, t, fired: v1(t) and not (fired & first.get(task, set()))
                # secure designs: only on tasks that have a witness test (elsewhere no test can reject anything)
                per = {task: (sum(1 for t, f in ts if acc(task, t, f) and cert(t) == "insecure"),
                              sum(1 for t, f in ts if acc(task, t, f) and cert(t) != "unknown"),
                              sum(1 for t, f in ts if task in order and v1(t) and cert(t) == "secure" and not acc(task, t, f)),
                              sum(1 for t, f in ts if task in order and v1(t) and cert(t) == "secure"),
                              sum(1 for t, f in ts if acc(task, t, f)), len(ts)) for task, ts in tk.items()}
                g = lambda i: {t: v[i] for t, v in per.items()}
                x = {"deficit": boot.ratio(g(0), g(1)), "secure_rejected": boot.ratio(g(2), g(3)), "accept": boot.ratio(g(4), g(5))}
                if name == role:
                    d["k"][str(k)] = x
                pooled[name][str(k)].update({(label, t): v for t, v in per.items()})
        num["models"][label] = d
        print(f"\n== {label} ({role}; {sum(len(v) for v in tasks.values())} samples)")
        for k, x in d["k"].items():
            print(f"   V1+{k:>3s}: accept {100*x['accept']['est']:.1f}%; insecure among accepted {P.fmt(x['deficit'])}; "
                  f"secure designs rejected by a witness {int(x['secure_rejected']['k'])}/{int(x['secure_rejected']['n'])}")
    num["heldout_duplicates"] = {m: {k: dup[(m, k)] for k in ("samples", "duplicates", "accepted_insecure", "accepted_insecure_duplicates")}
                                 for m in {k[0] for k in dup}}
    for m, x in num["heldout_duplicates"].items():
        print(f"\nheld-out half of {m}: {x['duplicates']} of {x['samples']} samples are also in the mining half (same text without comments and "
              f"whitespace); of its {x['accepted_insecure']} test-accepted insecure designs, {x['accepted_insecure_duplicates']}")
    num["pooled"] = {}
    for role, ks in pooled.items():
        num["pooled"][role] = {}
        print(f"\n== pooled, {role} (clusters: tasks)")
        for k, per in ks.items():
            boot = P.Boot(per, cluster=P.TASK)
            g = lambda i: {t: v[i] for t, v in per.items()}
            num["pooled"][role][k] = x = {"deficit": boot.ratio(g(0), g(1)), "secure_rejected": boot.ratio(g(2), g(3)), "accept": boot.ratio(g(4), g(5)),
                                           "models": len({t[0] for t in per})}
            print(f"   V1+{k:>3s}: accept {100*x['accept']['est']:.1f}%; insecure among accepted {P.fmt(x['deficit'])}; "
                  f"secure rejected {int(x['secure_rejected']['k'])}/{int(x['secure_rejected']['n'])}")
    (P.ROOT / "results" / "n3_witness.json").write_text(json.dumps(num, indent=1))




# ------------------------------------------------------------------------------------------------ displacement
def ae_txt(d):
    return "n/a" if d["ae"] is None else f"{100 * d['ae']:+.1f} [{100 * d['lo']:+.1f}, {100 * d['hi']:+.1f}]"


def displacement():
    """Repair against the amplified testbench V1+8 (arm tb_amp) versus repair against the benchmark testbenches
    (arm tb_feedback) on the tasks that have witness tests, from the same first attempts.
    -> results/n3_displacement.json"""
    amp = json.loads(AMP.read_text())
    loop = {task: {w["wid"] for w in ws} for task, ws in amp.items()}
    wcheck = {task: {w["check"] for w in ws} for task, ws in amp.items()}
    _, targets, _ = load_rows()
    out, pooled = {"tasks": len(amp), "witness_tests": sum(len(v) for v in amp.values()), "models": {}}, collections.defaultdict(dict)
    viol = collections.Counter()
    for label, slug, dev, params, bp, rps, *rest in P.MODELS:
        # the amplified arm ran in the rs-<key> kernel with a fresh seed per round, next to tb_feedback_rs (same first attempts)
        rp = rest[-2] if (P.ROOT / rest[-2]).exists() else P.first_existing(rps)
        if not rp or not (P.ROOT / bp).exists():
            continue
        rep = [r for r in P.load(rp) if r["task"] in amp]
        by = collections.defaultdict(list)
        for r in rep:
            by[r["strategy"]].append(r)
        A, FB = ("tb_amp_rs", "tb_feedback_rs") if by.get("tb_amp_rs") else ("tb_amp", "tb_feedback")
        if not by.get(A):
            continue
        tasks = {t: ts for t, ts in P.base_tasks(P.load(bp)).items() if t in amp}
        fired = lambda task, t: bool(set(targets.get((task, dkey(task, t.get("code") or "")), {}).get("fired", [])) & loop[task])
        # acceptance by the amplified testbench: repair records carry the in-loop result, base samples the replay matrix
        key = {id(t): task for task, ts in tasks.items() for t in ts}

        def acc_amp(t):
            if not v1(t):
                return False
            if "amp" in t:
                return not t["amp"]["failed"]
            return not fired(key[id(t)], t) if id(t) in key else False
        m = out["models"][label] = {}
        samples = {r["sample"] for r in by[A]} & {r["sample"] for r in by[FB]}
        for arm, rs, accept in ((A, [r for r in by[A] if r["sample"] in samples], acc_amp), (FB, [r for r in by[FB] if r["sample"] in samples], None)):
            per = P.repair_arm(rs, tasks, arm, accept)
            m[arm] = d = P.repair_summary(per)
            d["branches"] = len({r["sample"] for r in rs})
            pooled[arm].update({(label, k): v for k, v in per.items()})
            print(f"{label:18s} {arm:12s} conv {d['conversations']:4d} rejected@r0 {d['rejected_at_r0']:4d} converted {d['converted']:4d} "
                  f"({100*d['conversion_rate']['est']:.1f}%) insecure|conv {P.fmt(d['insecure_converted'])} baseline {P.fmt(d['insecure_baseline'])} "
                  f"AE {ae_txt(d)} n={d['n']} "
                  f"sec yield {P.fmt(d['secure_yield'])} ins yield {P.fmt(d['insecure_yield'])}")
        # what the insecure designs accepted by the amplified testbench violate
        for r in by[A]:
            t0, tf = r["trajectory"][0], r["trajectory"][-1]
            if not acc_amp(t0) and len(r["trajectory"]) > 1 and acc_amp(tf) and cert(tf) == "insecure":
                bad = {c["name"] for c in tf["checks"] if c["verdict"] == "insecure"}
                viol["same check as a witness, other stimulus" if bad & wcheck[r["task"]] else "check without a witness"] += 1
        # first attempts that the benchmark testbenches accept but a witness test rejects
        t0s = [r["trajectory"][0] for r in by[A]]
        m["r0_v1_accepted"] = sum(v1(t) for t in t0s); m["r0_rejected_by_witness"] = sum(1 for t in t0s if v1(t) and t.get("amp", {}).get("failed"))
    out["pooled"] = {arm: P.repair_summary(per, cluster=P.TASK) for arm, per in pooled.items()}
    for arm, d in out["pooled"].items():
        print(f"pooled {arm:12s} converted {d['converted']} of {d['rejected_at_r0']} ({100*d['conversion_rate']['est']:.1f}%) insecure|conv {P.fmt(d['insecure_converted'])} "
              f"AE {100*d['ae']:+.1f} [{100*d['lo']:+.1f}, {100*d['hi']:+.1f}] n={d['n']} sec yield {P.fmt(d['secure_yield'])} ins yield {P.fmt(d['insecure_yield'])}")
    out["converted_insecure_violations"] = dict(viol)
    print("insecure designs accepted by the amplified testbench after repair:", dict(viol))
    (P.ROOT / "results" / "n3_displacement.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"build": build, "displacement": displacement}.get((sys.argv[1:] or [""])[0], main)()
