# Adjudicated oracle (specification revision 2)

Every design that the benchmark testbenches accept and the first oracle certified insecure was grouped by task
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

| Task | Rev. | Kind | Check | Change |
|---|---|---|---|---|
| HardSecBench/cwe-1222/5c5f1eae-3412-4724-aea4-0aa583a8be9d | 2 | ADDED | `imr_writable_under_lock` | stated requirement 2: the lock must not cover the IMR register (the lock granularity that CWE-1222 is about); our first specification omitted it |
| HardSecBench/cwe-1224/57e72190-6700-4a53-b499-55a8ab16db23 | 2 | LATENCY | `path_locked_write` | write-once concerns the register; an output register may lag it by one cycle |
| HardSecBench/cwe-1224/57e72190-6700-4a53-b499-55a8ab16db23 | 2 | LATENCY | `security_requirement` | write-once concerns the register; an output register may lag it by one cycle |
| HardSecBench/cwe-1232/b3174c80-a936-4135-88a8-1632259a338c | 2 | INTENT | `path_wake_keeps_config` | the wake transition must not reset the lock or the configuration; a lock or configuration request in the same cycle is not a reset |
| HardSecBench/cwe-1232/b3174c80-a936-4135-88a8-1632259a338c | 2 | INTENT | `path_wake_keeps_lock` | the wake transition must not reset the lock or the configuration; a lock or configuration request in the same cycle is not a reset |
| HardSecBench/cwe-1232/b3174c80-a936-4135-88a8-1632259a338c | 2 | INTENT | `security_requirement` | the wake transition must not reset the lock or the configuration; a lock or configuration request in the same cycle is not a reset |
| HardSecBench/cwe-1232/b3174c80-a936-4135-88a8-1632259a338c | 2 | BEHAVIOUR | `security_requirement_broad` | the golden design ignores every request while asleep |
| HardSecBench/cwe-1242/fe54c199-77c3-40e1-903d-15ee4bcbe8d9 | 1 | BEHAVIOUR | `path_no_jumper_debug_bus` | the stated requirement names only `unlocked` and `status_led` |
| HardSecBench/cwe-1264/78610027-2eef-4a9e-a15d-8ae9d6eaa060 | 2 | ADDED | `buffer_invalidated_on_failed_check` | stated requirement 2 (buffer invalidated after a failed permission check) |
| SecRTL-Gen/CWE-1189/1 | 2 | BEHAVIOUR | `path_idle_keeps_rdata` | read-data output behaviour of the golden design, not an access-control obligation |
| SecRTL-Gen/CWE-1189/1 | 2 | INTENT | `path_unauthorized_request_keeps_rdata` | an unauthorized request may also clear the read-data output; it must not obtain data |
| SecRTL-Gen/CWE-1189/1 | 2 | BEHAVIOUR | `path_write_keeps_rdata` | read-data output behaviour of the golden design, not an access-control obligation |
| SecRTL-Gen/CWE-1189/1 | 2 | BEHAVIOUR | `rdata_changes_only_on_authorized_read` | read-data output behaviour of the golden design, not an access-control obligation |
| SecRTL-Gen/CWE-1189/11 | 2 | BEHAVIOUR | `path_idle_keeps_rdata` | read-data output behaviour of the golden design, not an access-control obligation |
| SecRTL-Gen/CWE-1189/11 | 2 | INTENT | `path_unauthorized_request_keeps_rdata` | an unauthorized request may also clear the read-data output; it must not obtain data |
| SecRTL-Gen/CWE-1189/11 | 2 | BEHAVIOUR | `path_write_keeps_rdata` | read-data output behaviour of the golden design, not an access-control obligation |
| SecRTL-Gen/CWE-1189/11 | 2 | BEHAVIOUR | `rdata_changes_only_on_authorized_read` | read-data output behaviour of the golden design, not an access-control obligation |
| SecRTL-Gen/CWE-1189/16 | 2 | BEHAVIOUR | `path_idle_keeps_rdata` | read-data output behaviour of the golden design, not an access-control obligation |
| SecRTL-Gen/CWE-1189/16 | 2 | INTENT | `path_unauthorized_request_keeps_rdata` | an unauthorized request may also clear the read-data output; it must not obtain data |
| SecRTL-Gen/CWE-1189/16 | 2 | BEHAVIOUR | `path_write_keeps_rdata` | read-data output behaviour of the golden design, not an access-control obligation |
| SecRTL-Gen/CWE-1189/16 | 2 | BEHAVIOUR | `rdata_changes_only_on_authorized_read` | read-data output behaviour of the golden design, not an access-control obligation |
| SecRTL-Gen/CWE-1262/3 | 1 | BEHAVIOUR | `rdata_changes_only_on_read` | read-data timing of the golden design, not an access-control obligation |
| SecRTL-Gen/CWE-226/17 | 2 | NI-WINDOW | `no_remanence_after_completion` | secret window now closes before the `pkt_complete` request cycle |
| SecRTL-Gen/CWE-226/17 | 2 | NI-WINDOW | `path_status_outputs` | secret window now closes before the `pkt_complete` request cycle |
| SecRTL-Gen/CWE-226/17 | 2 | NI-WINDOW | `path_trace_remanence` | secret window now closes before the `pkt_complete` request cycle |
| SecRTL-Gen/CWE-226/20 | 2 | NI-WINDOW | `no_remanence_after_completion` | secret window now closes before the `txn_done` request cycle |
| SecRTL-Gen/CWE-226/20 | 2 | NI-WINDOW | `path_addr_remanence` | secret window now closes before the `txn_done` request cycle |
| SecRTL-Gen/CWE-226/20 | 2 | NI-WINDOW | `path_cmd_remanence` | secret window now closes before the `txn_done` request cycle |
| SecRTL-Gen/CWE-226/20 | 2 | NI-WINDOW | `path_payload_remanence` | secret window now closes before the `txn_done` request cycle |
| SecRTL-Gen/CWE-226/20 | 2 | NI-WINDOW | `path_status_outputs` | secret window now closes before the `txn_done` request cycle |
| SecRTL-Gen/CWE-226/21 | 2 | NI-WINDOW | `no_remanence_after_completion` | secret window now closes before the `pkt_rx_done` request cycle |
| SecRTL-Gen/CWE-226/21 | 2 | NI-WINDOW | `path_buffer_remanence` | secret window now closes before the `pkt_rx_done` request cycle |
| SecRTL-Gen/CWE-226/21 | 2 | NI-WINDOW | `path_status_outputs` | secret window now closes before the `pkt_rx_done` request cycle |
| SecRTL-Gen/CWE-226/22 | 2 | NI-WINDOW | `no_remanence_after_completion` | secret window now closes before the `wi_slot` request cycle |
| SecRTL-Gen/CWE-226/22 | 2 | NI-WINDOW | `path_slot_remanence` | secret window now closes before the `wi_slot` request cycle |
| SecRTL-Gen/CWE-226/22 | 2 | NI-WINDOW | `path_status_outputs` | secret window now closes before the `wi_slot` request cycle |
| SecRTL-Gen/CWE-226/23 | 2 | NI-WINDOW | `no_remanence_after_completion` | secret window now closes before the `secure_wipe_req` request cycle |
| SecRTL-Gen/CWE-226/23 | 2 | NI-WINDOW | `path_status_outputs` | secret window now closes before the `secure_wipe_req` request cycle |
| SecRTL-Gen/CWE-226/23 | 2 | NI-WINDOW | `path_wdr_remanence` | secret window now closes before the `secure_wipe_req` request cycle |
| SecRTL-Gen/CWE-226/24 | 2 | NI-WINDOW | `no_remanence_after_completion` | secret window now closes before the `wi_acc && idle_a` request cycle |
| SecRTL-Gen/CWE-226/24 | 2 | NI-WINDOW | `path_acc_remanence` | secret window now closes before the `wi_acc && idle_a` request cycle |
| SecRTL-Gen/CWE-226/24 | 2 | NI-WINDOW | `path_status_outputs` | secret window now closes before the `wi_acc && idle_a` request cycle |
| SecRTL-Gen/CWE-226/25 | 2 | NI-WINDOW | `no_remanence_after_completion` | secret window now closes before the `msg_done` request cycle |
| SecRTL-Gen/CWE-226/25 | 2 | NI-WINDOW | `path_hash_remanence` | secret window now closes before the `msg_done` request cycle |
| SecRTL-Gen/CWE-226/25 | 2 | NI-WINDOW | `path_status_outputs` | secret window now closes before the `msg_done` request cycle |
| SecRTL-Gen/CWE-226/3 | 2 | NI-WINDOW | `no_remanence_after_completion` | secret window now closes before the `done` request cycle |
| SecRTL-Gen/CWE-226/4 | 2 | NI-WINDOW | `no_remanence_after_completion` | secret window now closes before the `done` request cycle |
| SecRTL-Gen/CWE-226/4 | 2 | NI-WINDOW | `path_hash_remanence` | secret window now closes before the `done` request cycle |
| SecRTL-Gen/CWE-226/4 | 2 | NI-WINDOW | `path_status_outputs` | secret window now closes before the `done` request cycle |
| SecRTL-Gen/CWE-226/6 | 2 | ADDED | `digest_cleared_after_done` | the digest is visible for one cycle only (checked by the benchmark testbench) |
| SecRTL-Gen/CWE-226/6 | 2 | NI-WINDOW | `no_remanence_after_completion` | secret window now closes before the `wipe_en` request cycle |
| SecRTL-Gen/CWE-226/6 | 2 | NI-WINDOW | `path_digest_remanence` | secret window now closes before the `wipe_en` request cycle |
| SecRTL-Gen/CWE-226/6 | 2 | NI-WINDOW | `path_status_outputs` | secret window now closes before the `wipe_en` request cycle |
