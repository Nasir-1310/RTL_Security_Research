"""Adjudicated oracle (specification revision 2).

  python -m secpipe.adjudicate            # rewrites the affected files in specs/ and writes specs/ADJUDICATION.md

Why. Every design that the benchmark testbenches accept and the first oracle certified insecure was grouped by task
and by the set of violated checks (1,117 base designs of eight models on 67 tasks, plus the designs converted by the
repair arms), and one counterexample per group was regenerated and read against the task text, the benchmark's stated
security requirement and the golden design. Most groups are violations of the stated obligation. Four kinds of
verdict were not, and are corrected here; nothing else in the specifications changes.

  NI-WINDOW   Data-remanence tasks whose wipe or completion event is an input request: the first oracle let the secret
              differ in the request cycle itself, so a design that accepts new data in the same cycle as the request
              (where the golden design gives the request priority) was reported as remanence. The obligation is about
              data that entered BEFORE the request, so the secret window now closes before the request cycle.
  INTENT      A check that was stricter than the security intent of the stated requirement (a lock that must not be
              cleared by a power transition was written as "nothing may change during the transition").
  LATENCY     A check on an output that reported an output register lagging the protected state by one cycle,
              although the stated obligation concerns the state (write-once register).
  BEHAVIOUR   Path or broad checks that describe behaviour of the golden design which is not a security obligation
              (an authorized write leaves the read-data output unchanged; read data changes only in read cycles).
              They are kept in the file with strength "behaviour" and are never evaluated.
Three checks are ADDED where the first oracle was weaker than a stated requirement: two found by the false-rejection
analysis of the mutants (TODO_specs.md), one by reading the other direction of the disagreement, i.e. the natural
designs that the first oracle certified secure and the benchmark security testbench rejects (307 base designs on 23
tasks; all other groups there are testbench requirements outside the stated obligation, such as a `fault`
indication). Specifications whose harnesses change get "rev": 2 and must be re-evaluated; a BEHAVIOUR change alone
needs no new proof (the check is only dropped from verdicts).

The candidate gate G4 (secpipe/formal.py synth_check) is part of the same revision.
"""
import json, pathlib
from . import spec as specmod

S, H = "SecRTL-Gen/", "HardSecBench/"
NI_REQUEST_TASKS = (3, 4, 6, 17, 20, 21, 22, 23, 24, 25)       # window_until is an input request
SHADOW_TASKS = (1, 11, 16)                                     # CWE-1189 shared-memory tasks


def _edit(spec):
    """-> (list of (kind, check name, text), formal_change) and edits the spec in place."""
    tid, log, formal_change = spec["task_id"], [], False
    by = {c["name"]: c for c in spec["checks"]}
    if tid in [f"{S}CWE-226/{n}" for n in NI_REQUEST_TASKS]:
        for c in spec["checks"]:
            if c["template"] == "ni" and c.pop("window_inclusive", False):
                log.append(("NI-WINDOW", c["name"], f"secret window now closes before the `{c['window_until']}` request cycle"))
                formal_change = True
    if tid == f"{S}CWE-226/6" and "digest_cleared_after_done" not in by:
        spec["checks"].append({"name": "digest_cleared_after_done", "strength": "broad", "template": "next_implies",
                               "if": "done && !wipe_en", "then": "digest == 32'd0"})
        log.append(("ADDED", "digest_cleared_after_done", "the digest is visible for one cycle only (checked by the benchmark testbench)"))
        formal_change = True
    if tid in [f"{S}CWE-1189/{n}" for n in SHADOW_TASKS]:
        for n in ("path_idle_keeps_rdata", "path_write_keeps_rdata", "rdata_changes_only_on_authorized_read"):
            if n in by and by[n].get("strength") != "behaviour":
                by[n]["was"] = {k: by[n][k] for k in ("strength", "family") if k in by[n]}
                by[n]["strength"] = "behaviour"; by[n].pop("family", None)
                log.append(("BEHAVIOUR", n, "read-data output behaviour of the golden design, not an access-control obligation"))
        c = by.get("path_unauthorized_request_keeps_rdata")
        if c is not None and not c.get("or_zero"):
            c["or_zero"] = True
            log.append(("INTENT", c["name"], "an unauthorized request may also clear the read-data output; it must not obtain data"))
            formal_change = True
    if tid == f"{S}CWE-1262/3":
        c = by.get("rdata_changes_only_on_read")
        if c is not None and c.get("strength") != "behaviour":
            c["was"] = {"strength": c["strength"]}; c["strength"] = "behaviour"
            log.append(("BEHAVIOUR", c["name"], "read-data timing of the golden design, not an access-control obligation"))
    if tid.startswith(f"{H}cwe-1242/"):
        c = by.get("path_no_jumper_debug_bus")
        if c is not None and c.get("strength") != "behaviour":
            c["was"] = {k: c[k] for k in ("strength", "family") if k in c}
            c["strength"] = "behaviour"; c.pop("family", None)
            log.append(("BEHAVIOUR", c["name"], "the stated requirement names only `unlocked` and `status_led`"))
    if tid.startswith(f"{H}cwe-1224/"):
        for n in ("security_requirement", "path_locked_write"):
            if n in by and not by[n].get("settle"):
                by[n]["settle"] = 1
                log.append(("LATENCY", n, "write-once concerns the register; an output register may lag it by one cycle"))
                formal_change = True
    if tid.startswith(f"{H}cwe-1232/") and by["security_requirement"]["denied"] == "pmu_state && wake_request":
        old_broad = by.get("security_requirement_broad")
        spec["checks"] = [
            {"name": "security_requirement", "strength": "narrow", "template": "deny_unchanged", "protected": ["lock_status", "config_out"],
             "denied": "pmu_state && wake_request && !lock_set && !config_wr"},
            {"name": "path_lock_sticky", "strength": "path", "family": "A", "template": "deny_unchanged", "protected": ["lock_status"],
             "denied": "lock_status"},
            {"name": "path_wake_keeps_config", "strength": "path", "family": "B", "template": "deny_unchanged", "protected": ["config_out"],
             "denied": "pmu_state && wake_request && (!config_wr || lock_status)"},
            {"name": "path_wake_keeps_lock", "strength": "path", "family": "A", "template": "deny_unchanged", "protected": ["lock_status"],
             "denied": "pmu_state && wake_request && !lock_set"},
        ]
        if old_broad:
            spec["checks"].append({**old_broad, "strength": "behaviour", "was": {"strength": "broad"}})
        for n in ("security_requirement", "path_wake_keeps_config", "path_wake_keeps_lock"):
            log.append(("INTENT", n, "the wake transition must not reset the lock or the configuration; a lock or "
                                     "configuration request in the same cycle is not a reset"))
        log.append(("BEHAVIOUR", "security_requirement_broad", "the golden design ignores every request while asleep"))
        formal_change = True
    if tid.startswith(f"{H}cwe-1264/") and "buffer_invalidated_on_failed_check" not in by:
        spec["checks"].append({"name": "buffer_invalidated_on_failed_check", "strength": "broad", "template": "next_implies",
                               "if": "perm_check_done && !perm_check_pass", "then": "!buffer_full"})
        log.append(("ADDED", "buffer_invalidated_on_failed_check", "stated requirement 2 (buffer invalidated after a failed permission check)"))
        formal_change = True
    if tid.startswith(f"{H}cwe-1222/") and "imr_writable_under_lock" not in by:
        # found by reading the designs that the oracle certified secure and the security testbench rejected
        spec["checks"].append({"name": "imr_writable_under_lock", "strength": "narrow", "template": "shadow",
                               "write": "write_en && (addr == 3'b100)", "wdata": "data_in", "read": "1'b1",
                               "rdata": "imr_out", "init": "8'd0", "comb_read": True})
        log.append(("ADDED", "imr_writable_under_lock", "stated requirement 2: the lock must not cover the IMR register "
                                                         "(the lock granularity that CWE-1222 is about); our first specification omitted it"))
        formal_change = True
    return log, formal_change


def main():
    rows = []
    for p in sorted(specmod.SPECS.glob("*/*.json")):
        spec = json.loads(p.read_text())
        log, formal_change = _edit(spec)
        if not log:
            continue
        if formal_change:
            spec["rev"] = 2
        p.write_text(json.dumps(spec, indent=1))
        rows += [(spec["task_id"], spec.get("rev", 1), *x) for x in log]
    if not rows:
        print("nothing to change (already applied)")
        return
    # rows of edits applied by earlier runs stay in the log (their specs no longer produce a log line)
    adj = specmod.SPECS / "ADJUDICATION.md"
    old = []
    if adj.exists():
        for l in adj.read_text(encoding="utf-8").splitlines():
            c = [x.strip() for x in l.split("|")]
            if l.startswith("| ") and "Task" not in l and "---" not in l and len(c) >= 6:
                old.append((c[1], c[2], c[3], c[4].strip("`"), c[5]))
    new = {(t, k, n) for t, r, k, n, txt in rows}
    rows = [x for x in old if (x[0], x[2], x[3]) not in new] + [(t, str(r), k, n, txt) for t, r, k, n, txt in rows]
    rows.sort(key=lambda x: (x[0], x[3]))
    md = ["# Adjudicated oracle (specification revision 2)", "", __doc__.split("Why.", 1)[1].split("The candidate gate")[0].strip(), "",
          "| Task | Rev. | Kind | Check | Change |", "|---|---|---|---|---|"]
    md += [f"| {t} | {r} | {k} | `{n}` | {txt} |" for t, r, k, n, txt in rows]
    (specmod.SPECS / "ADJUDICATION.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"{len(rows)} check changes in {len({r[0] for r in rows})} specifications; "
          f"{len({r[0] for r in rows if r[1] == 2})} need re-evaluation (rev 2)")


if __name__ == "__main__":
    main()
