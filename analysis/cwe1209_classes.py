"""HardSecBench CWE-1209: how do the test-accepted designs that the old checks rejected compute throttle?

  python analysis/cwe1209_classes.py [--workers 4] [--induct]     -> results/cwe1209_classes.json and a text report

The old checks of the task were the golden design's same-cycle equation for the throttle output,
throttle == enable && current_temp > {0, config_read[6:0]}, and not the stated obligation (the reserved bit 7 of the
configuration register must not alter throttle); revision 3 replaced them by a two-copy check, which none of these
designs violates. The first reviewer agreed and asked us to say how the designs differ from the golden design, so that
a reader can see that the difference is functional. Analysis-only checks (they never enter a verdict) state the
candidate behaviours, with thr = config_read[6:0], the threshold that the configuration register holds:

  same       throttle == enable && current_temp > {0, thr}                   the golden design (same cycle)
  reg        throttle == the same expression one cycle earlier               throttle registered
  thr        throttle == enable && current_temp > {0, thr one cycle earlier}  threshold registered: a written
                                                                             threshold takes effect a cycle later
  trunc      throttle == enable && current_temp[6:0] > thr                   only the low seven bits of the
                                                                             temperature are compared
  reg_trunc, thr_trunc: the last behaviour combined with each of the first two
  reg_hold_en  throttle registered, but kept (not cleared) in a cycle after enable was low
  reg_hold_wr  throttle registered, but kept (not updated) in a cycle after a configuration write

A design is classified by the check that it satisfies (bounded at the oracle's depth; --induct adds a temporal-induction
proof). Designs: the test-accepted base samples that the old checks with the replay fix report insecure
(analysis/rev3_compare.py, cwe1209_old).
"""
import argparse, collections, copy, json, pathlib, sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from secpipe import spec as specmod  # noqa: E402

TASK = "HardSecBench/cwe-1209/1a782c93-6fe7-4ad1-b448-667d966cfae4"
G = "enable && (current_temp > {1'b0, config_read[6:0]})"
GT = "enable && (current_temp[6:0] > config_read[6:0])"
# helper registers patched into the harness of the `always` template: the expressions of the previous cycle
HELPERS = {"p_g": (1, G), "p_gt": (1, GT), "p_thr": (7, "config_read[6:0]"), "p_en": (1, "enable"),
           "p_wr": (1, "reg_write"), "p_gx": (1, "current_temp > {1'b0, config_read[6:0]}"), "p_thrt": (1, "throttle")}
CHECKS = [
    {"name": "same", "then": f"throttle == ({G})"},
    {"name": "reg", "then": "!p_v || (throttle == p_g)"},
    {"name": "thr", "then": "!p_v || (throttle == (enable && (current_temp > {1'b0, p_thr})))"},
    {"name": "trunc", "then": f"throttle == ({GT})"},
    {"name": "reg_trunc", "then": "!p_v || (throttle == p_gt)"},
    {"name": "thr_trunc", "then": "!p_v || (throttle == (enable && (current_temp[6:0] > p_thr)))"},
    {"name": "reg_hold_en", "then": "!p_v || (throttle == (p_en ? p_gx : p_thrt))"},
    {"name": "reg_hold_wr", "then": "!p_v || (throttle == (p_wr ? p_thrt : p_g))"},
]
for c in CHECKS:
    c.update({"strength": "narrow", "template": "always", "when": "1'b1"})
CLASS = {"same": "same cycle (as the golden design)", "reg": "registered throttle", "thr": "registered threshold",
         "trunc": "seven-bit temperature", "reg_trunc": "registered throttle, seven-bit temperature",
         "thr_trunc": "registered threshold, seven-bit temperature",
         "reg_hold_en": "registered throttle, kept while disabled",
         "reg_hold_wr": "registered throttle, kept during a write"}
OUT = pathlib.Path(__file__).resolve().parent.parent / "results" / "cwe1209_classes.json"


def _oracle():
    from secpipe.oracle import Oracle
    s = copy.deepcopy(next(x for x in specmod.all_specs() if x["task_id"] == TASK))
    s["checks"] = copy.deepcopy(CHECKS)
    o = Oracle(s)
    a, b = "reg init = 1'b1; reg p_v = 1'b0; reg p_c = 1'b0;", "p_v <= !init; end"
    decl = " ".join(f"reg {f'[{w - 1}:0] ' if w > 1 else ''}{n} = 0;" for n, (w, _) in HELPERS.items())
    upd = " ".join(f"{n} <= {e};" for n, (_, e) in HELPERS.items())
    for c in o.checks:
        h = c["harness"]
        assert h.count(a) == 1 and h.count(b) == 1, h
        c["harness"] = h.replace(a, a + " " + decl).replace(b, "p_v <= !init; " + upd + " end")
        c["watch"] = specmod.harness_watch(c["harness"])
    return o


def _job(args):
    code, induct = args
    from secpipe import formal
    o = _oracle()
    ev = o.evaluate(code, candidate_vacuity=True, run_tbs=False)
    if not ev.get("checks"):
        return {"error": "not evaluated", "synth": ev.get("synth"), "compiles": ev.get("compiles")}
    row = {c["name"]: c["verdict"] for c in ev["checks"]}
    held = [n for n in CLASS if row.get(n) == "secure"]
    row["class"] = CLASS[held[0]] if len(held) == 1 else "other" if not held else "ambiguous: " + ", ".join(held)
    if induct and len(held) == 1:
        h = next(x["harness"] for x in o.checks if x["name"] == held[0])
        row["induction"] = formal.induct(code, h, maxsteps=10, timeout=120)["verdict"]
    return row


def main():
    import rev3_compare as RC
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--induct", action="store_true")
    args = ap.parse_args()
    o = _oracle()
    gold = o.evaluate(o.task.golden, candidate_vacuity=True, run_tbs=False)
    gv = {c["name"]: c["verdict"] for c in gold["checks"]}
    print("golden design:", gv)
    if gv["same"] != "secure":
        sys.exit("the golden design must satisfy the same-cycle equation")
    designs = collections.OrderedDict()
    for (m, s), (acc, old, dk, code) in sorted(RC.cwe1209_old().items()):
        if acc and old == "insecure":
            designs.setdefault(dk, {"code": code, "samples": []})["samples"].append({"model": m, "sample": s})
    keys = list(designs)
    with ProcessPoolExecutor(args.workers) as ex:
        res = dict(zip(keys, ex.map(_job, [(designs[k]["code"], args.induct) for k in keys])))
    out = {"task": TASK, "checks": CHECKS, "helpers": HELPERS, "golden": gv,
           "designs": {k: {"samples": designs[k]["samples"], **res[k]} for k in keys}}
    by = collections.Counter()
    for k, d in out["designs"].items():
        by[d.get("class", "error")] += len(d["samples"])
    out["samples_by_class"] = dict(by)
    out["designs_by_class"] = dict(collections.Counter(d.get("class", "error") for d in out["designs"].values()))
    out["induction"] = dict(collections.Counter(d.get("induction", "not run") for d in out["designs"].values()))
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"{sum(len(d['samples']) for d in designs.values())} test-accepted samples rejected by the old checks, "
          f"{len(keys)} distinct designs")
    print("samples by class:", out["samples_by_class"])
    print("designs by class:", out["designs_by_class"])
    print("induction of the matching check:", out["induction"])
    for k, d in out["designs"].items():
        who = ", ".join(f"{s['model']} s{s['sample']}" for s in d["samples"])
        print(f"  {d.get('class')!s:45s} {d.get('induction', '')!s:10s} {who}")
        if not d.get("class", "").startswith(("registered", "seven", "same")):
            print(designs[k]["code"])


if __name__ == "__main__":
    main()
