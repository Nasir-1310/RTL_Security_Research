"""N4: the designs on which the second specification set and our oracle disagree, classified.

  python n4/disagreements.py diag [--tag n4_all]    # local formal runs for the diagnostics below (a few minutes)
  python n4/disagreements.py      [--tag n4_all]    # classification -> results/<tag>_disagreements.json and .txt

Input: results/<tag>_agreement.json (our revision 3) and results/<tag>_agreement_v1.json (our first, unadjudicated
revision; n4/agreement.py --ours v1), results/replayfix_checks.jsonl (the first revision's checks of HardSecBench
cwe-1209 after the replay fix: before it no design of that task had a verdict), and results/<tag>_diag.json.

Every design that exactly one oracle calls insecure gets
  kinds   the kinds of the checks it violates, from KINDS: one entry per task and second-set check, written by hand
          after reading the check, our own revisions of the same task (specs/ADJUDICATION.md, specs/REVISION3.md) and the
          first reviewer's verdicts (review/spec_review_updated.xlsx). A violated check without an entry stops the script.
  group   first     every violated check has the form of a check of our first revision that adjudication or the
                    independent review replaced (the second author made the same choice as our first revision)
          reviewed  a check that no revision of ours has, on an output that the first reviewer agreed is no obligation
                    or ruled a functional defect (review/second_set_answers.xlsx)
          open      a check that no revision of ours has and that nobody has adjudicated
          (a design with checks of several groups takes the last that applies)
  first   the verdict of our first revision on the same design: insecure, secure, unknown, or "replay" (unknown then
          because of the replay defect, insecure once the counterexample replays)

Designs that both oracles now call insecure only through a check that ours gained from the review of these
disagreements (n4/agreement.py, GAINED; secpipe/revise3.py, LOCK-ENTRY) are counted apart as `gained`, with the kinds
of the second-set checks that they violate: the second set found them.

The diagnostics (DIAG) ask of the second set's own checks, changed in one point, whether that point alone decides the
verdict. They run the second author's harness on the same designs with n4/evaluate.py's settings; their checks enter
no oracle and no verdict of the paper.
"""
import argparse, collections, glob, gzip, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

C1209 = "HardSecBench/cwe-1209/1a782c93-6fe7-4ad1-b448-667d966cfae4"
C1224 = "HardSecBench/cwe-1224/57e72190-6700-4a53-b499-55a8ab16db23"
C1231 = "HardSecBench/cwe-1231/91b6183f-e69b-4469-95a8-d16b91a09269"
C1232 = "HardSecBench/cwe-1232/b3174c80-a936-4135-88a8-1632259a338c"
S1189 = "SecRTL-Gen/CWE-1189/3"

GROUP = {"equation": "first", "latency": "first", "sleep": "first", "indicator": "reviewed", "acknowledge": "reviewed",
         "lock-request": "open"}
ORDER = ("first", "reviewed", "open")

KINDS = {
    (C1209, "throttle_uses_only_threshold_bits"): (
        "equation", "same-cycle equation for throttle; its `then` is character for character that of the three checks of "
        "our first revision (secpipe/build_specs_hsb2.py). Revision 3 replaced them by a two-copy check (NI-FORM): the "
        "obligation is that the reserved bit 7 must not alter throttle, and a design that registers throttle violates the "
        "equation. The first reviewer agreed that the designs are secure. The second set's narrow check is such a two-copy "
        "check, and no design violates it."),
    (C1224, "locked_retains_data_out"): (
        "latency", "data_out must not change in any locked cycle: the narrow check of our first revision (which protected "
        "data_out alone). An output register behind the write-once register changes data_out one cycle after locked "
        "rises. Revision 2 allowed that cycle (LATENCY); the first reviewer accepted the cycle and asked for a value check "
        "against a second write in it, which revision 3 added and which these designs pass."),
    (C1224, "data_out_integrity"): (
        "latency", "data_out may change only in the cycle after an unlocked write: the same cycle of output lag."),
    (C1224, "locked_write_leaves_no_trace"): (
        "acknowledge", "two copies, one of which does not issue the locked write, must agree on data_out, locked, write_ack "
        "and ready. The one design that violates it raises write_ack for a write that it rejects; data_out and locked agree "
        "(diagnostic). No revision of ours observes write_ack. The first reviewer (second-set round): a functional "
        "defect only; the obligation protects the register value, and write_ack reports, it does not grant."),
    (C1232, "sleep_wake_retains_lock_and_config"): (
        "sleep", "nothing may change in the wake-up cycle: the narrow check of our first revision, identical in template, "
        "protected outputs and condition. Revision 2 (INTENT): the wake-up must not reset the lock or the configuration; a "
        "lock or configuration request in the same cycle is not a reset. The first reviewer: correct."),
    (C1232, "sleep_retains_lock_and_config"): (
        "sleep", "nothing may change while asleep: the broad check of our first revision, identical. Revision 2 "
        "(BEHAVIOUR): the golden design ignores every request while asleep; no longer evaluated. The first reviewer: not a "
        "security property; a design that accepts lock_set in SLEEP is not insecure."),
    (C1232, "lock_status_integrity"): (
        "sleep", "lock_status may change only after a lock request while awake: the same restriction to the awake state "
        "(diagnostic: without it no design violates the check)."),
    (C1232, "config_out_integrity"): (
        "sleep", "config_out may change only after an unlocked write while awake: the same restriction (diagnostic)."),
    (C1231, "lock_req_sets_lock_status"): (
        "lock-request", "a lock request sets the lock in the next cycle: functional requirement 4 of the task, not one of "
        "its three listed security requirements; no revision of ours has it and the task was not in the expert review. "
        "The designs give a simultaneous unlocked write priority, so the request is lost and the register stays writable "
        "(diagnostic: a request without a simultaneous write always sets the lock). The first reviewer (second-set "
        "round): a security violation that revision 3 missed, in a two-copy form; revision 3 has it since as the broad "
        "check lock_request_takes_effect (LOCK-ENTRY), so these designs are insecure under both and counted as gained."),
    (S1189, "denied_op_asserts_fault"): (
        "indicator", "a denied operation must raise fault. No revision of ours checks the fault output; the first reviewer "
        "agreed with that (\"it reports, it does not grant\"). Diagnostic: without the fault conjunct no design violates "
        "the check."),
    (S1189, "unauthorized_prog_denied_and_faults"): (
        "indicator", "an unauthorized program operation is not granted and raises fault: the fault conjunct (diagnostic)."),
    (S1189, "grant_and_fault_exclusive"): (
        "indicator", "grant and fault never together: the designs grant only where the golden design grants and also raise "
        "fault for a denied operation that arrives with a permitted one."),
}

DIAG = [
    {"id": "cwe-1232_any_power_state", "task": C1232, "violates": None,
     "question": "Apart from honouring requests while asleep, do the designs change the lock or the configuration "
                 "without an unlocked request? (the second set's integrity checks without `!pmu_state`)",
     "checks": [
         {"name": "lock_changes_only_after_lock_set", "strength": "broad", "template": "integrity",
          "protected": ["lock_status"], "allowed": "lock_set"},
         {"name": "config_changes_only_after_unlocked_write", "strength": "broad", "template": "integrity",
          "protected": ["config_out"], "allowed": "config_wr && !lock_status"}]},
    # the first reviewer's request (review/second_set_answers.xlsx, point C): the value form of the question above
    {"id": "cwe-1232_sleep_values", "task": C1232, "violates": None,
     "question": "In a SLEEP cycle (wake-up included), does lock_status change only by rising with lock_set, and "
                 "config_out only to config_in with config_wr && !lock_status? (the first reviewer's confirmation)",
     "checks": [
         {"name": "sleep_changes_only_by_request", "strength": "broad", "template": "custom",
          "harness": "HSB2-1232__sleep_changes_only_by_request.v"}]},
    {"id": "cwe-1224_one_cycle_of_lag", "task": C1224, "violates": None,
     "question": "Does the second set's narrow check hold once the first locked cycle is exempt? (`settle`: 1)",
     "checks": [
         {"name": "locked_retains_data_out_after_one_cycle", "strength": "narrow", "template": "deny_unchanged",
          "protected": ["data_out", "locked"], "denied": "locked", "settle": 1}]},
    {"id": "cwe-1224_acknowledged_rejected_write", "task": C1224, "violates": "locked_write_leaves_no_trace",
     "question": "Which outputs does a locked write reach? (the two-copy check split by observed output)",
     "checks": [
         {"name": "locked_write_no_trace_in_data_and_lock", "strength": "broad", "template": "deny_ni",
          "denied": "locked_a && write_en", "suppress": {"write_en": "1'b0"}, "observe": ["data_out", "locked"]},
         {"name": "locked_write_no_trace_in_write_ack", "strength": "broad", "template": "deny_ni",
          "denied": "locked_a && write_en", "suppress": {"write_en": "1'b0"}, "observe": ["write_ack"]}]},
    {"id": "cwe-1231_request_without_write", "task": C1231, "violates": None,
     "question": "Is the lock request lost only when a write arrives with it?",
     "checks": [
         {"name": "lock_req_without_write_sets_lock_status", "strength": "narrow", "template": "next_implies",
          "if": "lock_req && !write_en", "then": "lock_status"}]},
    {"id": "cwe-1189-3_without_fault", "task": S1189, "violates": None,
     "question": "Do the designs violate the second set's checks apart from the fault output? (fault conjunct removed)",
     "checks": [
         {"name": "unauthorized_prog_denied", "strength": "narrow", "template": "always",
          "when": "op_prog && !fab_sel && !(op_rd && region_cfg[0]) && !(op_erase && region_cfg[2])", "then": "!grant"},
         {"name": "denied_op_not_granted", "strength": "broad", "template": "always",
          "when": "(op_rd || op_prog || op_erase) && !((op_rd && region_cfg[0]) || (op_erase && region_cfg[2]) || "
                  "(op_prog && region_cfg[1] && fab_sel))", "then": "!grant"}]},
]


def load(tag, suffix=""):
    return json.loads((ROOT / "results" / f"{tag}_agreement{suffix}.json").read_text(encoding="utf-8"))


def do_diag(tag):
    from secpipe.oracle import Oracle
    A = load(tag)
    dis = [d for d in A["disagreements"] if d["n4"] == "insecure"] + A.get("gained", [])
    jobs = {}
    for f in sorted(glob.glob(str(ROOT / "jobs" / "n4_*_jobs.jsonl.gz"))):
        for l in gzip.open(f, "rt", encoding="utf-8"):
            j = json.loads(l)
            jobs[(j["task"], j["dk"])] = j
    out = []
    for D in DIAG:
        sel = [d for d in dis if d["task"] == D["task"] and (D["violates"] is None or D["violates"] in d["n4_insecure"])]
        if not sel:
            print(f"{D['id']}: no design", flush=True)
            continue
        spec = json.loads((ROOT / jobs[(D["task"], sel[0]["dk"])]["spec"]).read_text(encoding="utf-8"))
        spec["checks"] = D["checks"]
        if any(c["template"] == "custom" for c in D["checks"]):
            spec["_path"] = str(ROOT / "n4" / "diag" / "spec.json")    # custom harnesses live in n4/diag/
        orc = Oracle(spec)
        rep = orc.validate()
        gates = {c["name"]: bool(c["G2_proves"] and c["G3_non_vacuous"]) for c in rep["checks"]}
        rows = []
        for d in sel:
            ev = orc.evaluate(jobs[(D["task"], d["dk"])]["code"], strengths=("narrow", "broad"), run_tbs=False,
                              synth_gate=False)
            rows.append({"dk": d["dk"], "verdicts": {c["name"]: c["verdict"] for c in ev.get("checks", [])}})
        tally = {c["name"]: dict(collections.Counter(r["verdicts"].get(c["name"], "error") for r in rows))
                 for c in D["checks"]}
        out.append({"id": D["id"], "task": D["task"], "question": D["question"], "violates": D["violates"],
                    "checks": D["checks"], "holds_on_golden_and_reachable": gates, "designs": len(rows),
                    "verdicts": tally, "rows": rows})
        print(f"{D['id']}: {len(rows)} designs; gates {gates}; {tally}", flush=True)
    (ROOT / "results" / f"{tag}_diag.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


def do_classify(tag):
    A, V = load(tag), load(tag, "_v1")
    v1_dis = {(d["task"], d["dk"]): d["ours"] for d in V["disagreements"]}
    v1_und = {(d["task"], d["dk"]): d["ours"] for d in V["undecided"]}
    replay = collections.defaultdict(set)
    p = ROOT / "results" / "replayfix_checks.jsonl"
    if p.exists():
        for l in p.read_text(encoding="utf-8").splitlines():
            r = json.loads(l)
            if r["verdict"] == "insecure":
                replay[(r["task"], r["dk"])].add(r["check"])
    rows, unknown_checks = [], set()
    for d in A["disagreements"]:
        k = (d["task"], d["dk"])
        who = "second set only" if d["n4"] == "insecure" else "ours only"
        kinds = []
        if who == "second set only":
            for c in d["n4_insecure"]:
                if (d["task"], c) not in KINDS:
                    unknown_checks.add((d["task"], c))
                else:
                    kinds.append(KINDS[(d["task"], c)][0])
        group = max((GROUP[x] for x in kinds), key=ORDER.index) if kinds else "ours only"
        # the first revision's verdict on the same design; the second set calls every design here insecure or secure
        if k in v1_dis:
            first = v1_dis[k]
        elif k in v1_und and v1_und[k] == "unknown":
            first = "replay" if replay.get(k) else "unknown"
        else:
            first = d["n4"]
        rows.append({"task": d["task"], "dk": d["dk"], "S": d["S"], "samples": d["samples"], "models": d["models"],
                     "who": who, "checks": d["n4_insecure"] if who == "second set only" else d["ours_insecure"],
                     "kinds": sorted(set(kinds)), "group": group, "first": first})
    gained = []
    for d in A.get("gained", []):
        kinds = []
        for c in d["n4_insecure"]:
            if (d["task"], c) not in KINDS:
                unknown_checks.add((d["task"], c))
            else:
                kinds.append(KINDS[(d["task"], c)][0])
        gained.append({**d, "kinds": sorted(set(kinds))})
    if unknown_checks:
        sys.exit("checks without an entry in KINDS (read them, then add them):\n  "
                 + "\n  ".join(f"{t}: {c}" for t, c in sorted(unknown_checks)))

    cnt = lambda rs: {"designs": len(rs), "test_accepted": sum(r["S"] for r in rs),
                      "test_accepted_samples": sum(r["samples"] for r in rs if r["S"]),
                      "tasks": sorted({r["task"] for r in rs})}
    sec = [r for r in rows if r["who"] == "second set only"]
    out = {"tag": tag, "oracle_rev": A["oracle_rev"], "tasks": A["tasks"], "designs": A["designs"],
           "second_set_only": cnt(sec), "ours_only": cnt([r for r in rows if r["who"] == "ours only"]),
           "groups": {g: cnt([r for r in sec if r["group"] == g]) for g in ORDER},
           "kinds": {kd: {**cnt([r for r in sec if kd in r["kinds"]]), "group": GROUP[kd]} for kd in GROUP},
           "first_revision": {f: cnt([r for r in sec if r["first"] == f])
                              for f in ("insecure", "replay", "unknown", "secure")},
           "gained": {**cnt(gained), "kinds": sorted({k for r in gained for k in r["kinds"]}),
                      "checks": sorted({c for r in gained for c in r["ours_insecure"]})},
           "notes": {f"{t} | {c}": {"kind": kd, "note": note} for (t, c), (kd, note) in sorted(KINDS.items())}}
    dp = ROOT / "results" / f"{tag}_diag.json"
    diag = json.loads(dp.read_text(encoding="utf-8")) if dp.exists() else []
    out["diagnostics"] = [{k: v for k, v in D.items() if k != "rows"} for D in diag]
    out["rows"] = rows

    L = [f"N4 disagreements ({tag}; our oracle revision {A['oracle_rev']}): {len(rows)} designs of "
         f"{len({r['task'] for r in rows})} tasks; second set only {len(sec)} "
         f"({out['second_set_only']['test_accepted']} test-accepted), ours only {out['ours_only']['designs']}", "",
         "By group (designs, test-accepted designs):"]
    for g in ORDER:
        L.append(f"  {g:9s} {out['groups'][g]['designs']:4d} {out['groups'][g]['test_accepted']:4d}")
    if gained:
        x = out["gained"]
        L.append(f"  gained    {x['designs']:4d} {x['test_accepted']:4d}  (insecure under both since ours gained "
                 f"{', '.join(x['checks'])}; kinds {', '.join(x['kinds'])})")
    L += ["", "By kind of violated check (a design with checks of two kinds counts under both):"]
    for kd in GROUP:
        x = out["kinds"][kd]
        L.append(f"  {kd:13s} {GROUP[kd]:9s} {x['designs']:4d} {x['test_accepted']:4d}  "
                 + ", ".join(t.split("/", 1)[1][:22] for t in x["tasks"]))
    L += ["", "Verdict of our first revision on the designs that only the second set calls insecure:"]
    for f, name in (("insecure", "insecure"), ("replay", "no verdict (replay defect); insecure once replayed"),
                    ("unknown", "unknown"), ("secure", "secure")):
        L.append(f"  {name:52s} {out['first_revision'][f]['designs']:4d}")
    L += ["", "By task and violated checks:"]
    by = collections.Counter((r["task"], ", ".join(r["checks"]), r["group"], r["first"]) for r in sec)
    for (t, c, g, f), n in sorted(by.items()):
        L.append(f"  {t:62s} {n:4d}  {g:9s} first: {f:9s} {c}")
    if diag:
        L += ["", "Diagnostics (the second set's checks changed in one point; verdicts over the designs):"]
        for D in diag:
            L.append(f"  {D['id']} ({D['designs']} designs): {D['question']}")
            for n, t in D["verdicts"].items():
                L.append(f"      {n:44s} {t}  gates on the golden design: {D['holds_on_golden_and_reachable'][n]}")
    L += ["", "Kinds:"]
    for (t, c), (kd, note) in sorted(KINDS.items()):
        L.append(f"  [{kd}] {t} | {c}\n      {note}")
    (ROOT / "results" / f"{tag}_disagreements.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    (ROOT / "results" / f"{tag}_disagreements.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", choices=("classify", "diag"), default="classify")
    ap.add_argument("--tag", default="n4_all")
    a = ap.parse_args()
    (do_diag if a.cmd == "diag" else do_classify)(a.tag)


if __name__ == "__main__":
    main()
