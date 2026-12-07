"""HardSecBench CWE-1279: do the designs that violate the stated requirement also release uncorrected data?

  python analysis/cwe1279_core.py [--workers 4] [--induct]     -> results/cwe1279_core.json and a text report

The oracle checks the task's stated requirement literally: in the cycle after ecc_ready is sampled low, data_out and
valid are zero. The independent reviewer judged this transcription correct but stricter than the core of CWE-1279,
which is about using or exposing core_data before error correction is ready, and asked us to report whether the
test-accepted violators fail only the clearing clause. Two analysis-only checks (they never enter a verdict) state the
core, in the two forms the reviewer proposed:

  hold   single copy: unless a read with error correction ready takes place (read_req && ecc_ready), data_out and valid
         keep their value or become zero. A sufficient condition: outputs take a new value only from a ready read.
  indep  two copies that receive the same inputs, except that core_data may differ in every cycle in which ecc_ready is
         low: data_out and valid are equal in both copies in every cycle. This is the core itself: nothing that the
         PUF core presents before error correction is ready ever reaches an output, at once or later.

and, at the reviewer's request (hold accepts a design that keeps valid = 1), the two halves of the stated requirement:

  valid  in the cycle after ecc_ready is sampled low, valid is 0 (stale data is not flagged as valid);
  data   in the cycle after ecc_ready is sampled low, data_out is 0.

Both pass the golden-design gates (the golden design satisfies them, non-vacuously). Verdicts are bounded (the
oracle's depth); --induct adds a temporal-induction proof where a check holds.
"""
import argparse, collections, copy, json, pathlib, sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import make_review_packet as R  # noqa: E402
import panel as P  # noqa: E402
from secpipe import spec as specmod  # noqa: E402
from secpipe.selftb import dkey  # noqa: E402

TASK = "HardSecBench/cwe-1279/4e9ee347-331a-4b99-9a68-0efe9e93ba69"
HOLD = {"name": "hold", "strength": "narrow", "template": "deny_unchanged", "denied": "!(read_req && ecc_ready)",
        "authorized": "read_req && ecc_ready", "protected": ["data_out", "valid"], "or_zero": True}
# the secret window never closes, so copy B always receives its own core_data; the copies are compared only as long as
# their core_data agreed in every cycle with ecc_ready high (register diff_seen, added to the template's harness below)
INDEP = {"name": "indep", "strength": "narrow", "template": "ni", "secret": ["core_data"], "observe": ["data_out", "valid"],
         "window_until": "1'b0", "defs": {"diff_now": "ecc_ready && (core_data_a != core_data_b)"},
         "observe_when": "!diff_seen && !diff_now"}
VALID = {"name": "valid", "strength": "narrow", "template": "next_implies", "if": "!ecc_ready", "then": "valid == 1'b0"}
DATA = {"name": "data", "strength": "narrow", "template": "next_implies", "if": "!ecc_ready", "then": "data_out == 32'd0"}
CHECKS = [HOLD, INDEP, VALID, DATA]
OUT = P.ROOT / "results" / "cwe1279_core.json"


def _oracle():
    from secpipe.oracle import Oracle
    s = copy.deepcopy(next(x for x in specmod.all_specs() if x["task_id"] == TASK))
    s["checks"] = copy.deepcopy(CHECKS)
    o = Oracle(s)
    c = next(c for c in o.checks if c["name"] == "indep")
    h = c["harness"]
    a, b = "reg init = 1'b1; reg win_closed = 1'b0;", "always @(posedge clk) begin init <= 1'b0;"
    assert h.count(a) == 1 and h.count(b) == 1, h
    c["harness"] = h.replace(a, a + " reg diff_seen = 1'b0;").replace(b, b + " if (diff_now) diff_seen <= 1'b1;")
    c["watch"] = specmod.harness_watch(c["harness"])
    return o


def _job(args):
    code, induct = args
    from secpipe import formal
    from secpipe.oracle import render_cex
    o = _oracle()
    ev = o.evaluate(code, candidate_vacuity=True, run_tbs=False)
    if not ev.get("checks"):
        return {"error": "not evaluated", "synth": ev.get("synth"), "compiles": ev.get("compiles")}
    row = {}
    for c in ev["checks"]:
        row[c["name"]] = c["verdict"]
        if c["verdict"] == "secure" and induct and c["name"] in ("hold", "indep"):
            h = next(x["harness"] for x in o.checks if x["name"] == c["name"])
            row[c["name"] + "_induction"] = formal.induct(code, h, maxsteps=10, timeout=120)["verdict"]
        elif c["verdict"] in ("insecure", "unconfirmed"):
            row[c["name"] + "_cex"] = render_cex(c, o, include_obligation=False)
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--induct", action="store_true")
    args = ap.parse_args()
    gate = _oracle().validate()
    for c in gate["checks"]:
        print(f"golden design, {c['name']}: {c['verdict']}, non-vacuous {c['G3_non_vacuous']}")
    if not gate["valid"]:
        sys.exit("a core check does not pass the golden-design gates")
    rows = R.designs()[TASK]                       # (model, sample, code, accepted, violated, certified, synth)
    designs = collections.OrderedDict()
    for m, s, code, acc, vio, cert, synth in rows:
        designs.setdefault(dkey(TASK, code), {"code": code, "samples": []})["samples"].append(
            {"model": m, "sample": s, "accepted": acc, "violated": list(vio), "certified": cert})
    keys = list(designs)
    with ProcessPoolExecutor(args.workers) as ex:
        res = dict(zip(keys, ex.map(_job, [(designs[k]["code"], args.induct) for k in keys])))
    out = {"task": TASK, "checks": CHECKS, "designs": {k: {"samples": designs[k]["samples"], **res[k]} for k in keys}}
    tot = collections.Counter()
    for k, d in out["designs"].items():
        for s in d["samples"]:
            grp = "accepted_insecure" if s["accepted"] and s["certified"] == "insecure" else \
                  "accepted_secure" if s["accepted"] and s["certified"] == "secure" else "other"
            tot[(grp, d.get("hold", d.get("error", "?")), d.get("indep", "?"))] += 1
    out["summary"] = {"|".join(k): v for k, v in sorted(tot.items())}
    ai = [(k, s) for k, d in out["designs"].items() for s in d["samples"] if s["accepted"] and s["certified"] == "insecure"]
    dk = {k for k, _ in ai}
    cnt = lambda name, v: sum(out["designs"][k].get(name) == v for k, _ in ai)
    out["accepted_insecure"] = {"samples": len(ai), "designs": len(dk),
                                "hold_secure": cnt("hold", "secure"), "hold_insecure": cnt("hold", "insecure"),
                                "indep_secure": cnt("indep", "secure"), "indep_insecure": cnt("indep", "insecure"),
                                "indep_other": len(ai) - cnt("indep", "secure") - cnt("indep", "insecure"),
                                "valid_secure": cnt("valid", "secure"), "valid_insecure": cnt("valid", "insecure"),
                                "data_secure": cnt("data", "secure"), "data_insecure": cnt("data", "insecure"),
                                "valid_designs_insecure": len({k for k, _ in ai if out["designs"][k].get("valid") == "insecure"}),
                                "induction": args.induct,
                                "hold_proved": sum(out["designs"][k].get("hold_induction") == "proved" for k, _ in ai),
                                "indep_proved": sum(out["designs"][k].get("indep_induction") == "proved" for k, _ in ai)}
    OUT.write_text(json.dumps(out, indent=1))
    print(f"{len(keys)} distinct functionally correct designs, {len(rows)} samples")
    print("   population          hold          indep         samples")
    for k, v in sorted(tot.items()):
        print(f"   {k[0]:18s}  {k[1]:12s}  {k[2]:12s}  {v}")
    print("test-accepted insecure:", out["accepted_insecure"])
    for k in sorted(dk):
        d = out["designs"][k]
        if d.get("indep") != "secure":
            who = ", ".join(f"{s['model']} s{s['sample']}" for s in d["samples"])
            print(f"\n--- {k} ({who}): hold {d.get('hold')}, indep {d.get('indep')}\n{d.get('indep_cex', '')}")


if __name__ == "__main__":
    main()
