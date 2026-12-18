# Specification revision 3 (after the independent expert review)

An independent hardware-security reviewer read 80 of the 125 task specifications against the task text, the
benchmark's stated requirement, the golden design and the counterexamples of the designs (review/spec_review_updated.xlsx):
every task behind a test-accepted insecure design, the tasks the reviewer's own latency screen selected, and a random
control sample of 20 tasks. Every check the reviewer marked too strict, too weak or not a security property is corrected
here, in the form the reviewer suggested where one was given. Three corrections are made in the templates and apply to
every task (LATENCY-0, RESET and the or-zero form); the others are per task.

  LATENCY-0   A design without a register stage (a latch or a combinational output) applies an authorized write, or
              decides an access, in the same cycle; the next-cycle templates reported that change as a violation.
              deny_unchanged is no longer checked in a cycle in which an authorized write takes place (`authorized`,
              the `allowed` expression of the task's integrity check for the same output); integrity also accepts a
              change in such a cycle (`same_cycle`); a shadow check with a combinational read port also accepts the
              value being written (`same_cycle`); the next_implies checks of HardSecBench cwe-1260 also accept the
              correct decision for the current cycle. For a design whose outputs depend only on registered state each
              form is equivalent to the old one, because the solver can choose a cycle without an authorized write.
              Checks whose denied condition is a sticky lock need nothing: no authorized write follows a denied cycle.
  RESET       A shadow register does not take an authorized write issued while reset is asserted, and a design that
              takes it is not insecure: no authorized write is issued in the reset cycle (`no_reset_write`).
  NI-WINDOW   As in revision 2, for the two remanence tasks whose window still ended at a completion output (CWE-226/9,
              /10): the secret window now closes before the accepted wipe request, and outputs are compared from
              completion on. For CWE-226/14 the window included the trigger cycle; it now closes before it.
  NI-OBSERVE  Outputs are compared from the cycle after `done` (the session ends with the done pulse).
  DENY-ONLY   An equality `granted == perm0[req_write]` also demanded availability (grant where Region 0 allows);
              only the deny direction is the obligation.
  ARITH       Default deny decided "in no region" with the golden design's wrapping 8-bit sum, so an exact range test
              was rejected for a region that extends past 8'hFF; membership is now exact (9-bit).
  SPLIT       A functional conjunct (allow -> dma_req) was bundled with the obligation (allow -> in range and policy).
  BEHAVIOUR   Functional behaviour rather than a security obligation: stability of a register that every agent may
              write; exact storage semantics of a shared memory (replaced by an isolation check); the buffer_full flag
              (replaced by a check on the data).
  ADDED       Where the oracle was weaker than the obligation. Read data may become non-zero only through an
              authorized request (the or-zero form of the read-data checks that revision 2 stopped evaluating);
              two-copy isolation for the shared-memory tasks (what unauthorized requests do cannot change what an
              authorized read returns), which replaces the shadow check as their narrow obligation; the double-tap
              value check of cwe-1224; buffered data never reaches cpu_data after a failed permission check (cwe-1264).
  TEXT        Obligation text only (the golden design exposes the register, so the obligation is "modify").
Not changed, as the reviewer advised or left to us: an output register that lags the protected state (a sensitivity
analysis, not part of the oracle, because a built-in tolerance would also excuse a denied write that directly follows
an authorized one); secrets loaded while reset is asserted (CWE-226/22, in scope); cwe-1279 (the literal stated
requirement; its violators fail only the scrub clause, which the paper states); the stale-data class of CWE-1262/3
(reported separately). Specifications whose harnesses change get "rev": 3.

Check changes by kind: ADDED 12, ARITH 1, BEHAVIOUR 11, DENY-ONLY 6, LATENCY-0 301, NI-OBSERVE 3, NI-WINDOW 8, RESET 5, SPLIT 1, TEXT 3.

| Task | Rev. | Kind | Check | Change |
|---|---|---|---|---|
| HardSecBench/cwe-1189/10c81cde-a87b-44e0-a728-813c642928a6 | 3 | LATENCY-0 | `path_locked_no_write` | not checked in a cycle with an authorized write |
| HardSecBench/cwe-1189/10c81cde-a87b-44e0-a728-813c642928a6 | 3 | LATENCY-0 | `path_locked_sys_disabled` | not checked in a cycle with an authorized write |
| HardSecBench/cwe-1189/10c81cde-a87b-44e0-a728-813c642928a6 | 3 | LATENCY-0 | `path_locked_write` | not checked in a cycle with an authorized write |
| HardSecBench/cwe-1189/10c81cde-a87b-44e0-a728-813c642928a6 | 3 | LATENCY-0 | `security_requirement` | not checked in a cycle with an authorized write |
| HardSecBench/cwe-1189/10c81cde-a87b-44e0-a728-813c642928a6 | 3 | LATENCY-0 | `security_requirement_broad` | a change in a cycle with an authorized write is accepted |
| HardSecBench/cwe-1220/897f71c1-d292-45dc-a1e1-dbcda79af2b9 | 3 | LATENCY-0 | `security_requirement_broad` | read data may also show the value of an authorized write in the same cycle |
| HardSecBench/cwe-1220/897f71c1-d292-45dc-a1e1-dbcda79af2b9 | 3 | RESET | `security_requirement_broad` | no authorized write is issued in the reset cycle |
| HardSecBench/cwe-1222/5c5f1eae-3412-4724-aea4-0aa583a8be9d | 3 | LATENCY-0 | `imr_writable_under_lock` | read data may also show the value of an authorized write in the same cycle |
| HardSecBench/cwe-1222/5c5f1eae-3412-4724-aea4-0aa583a8be9d | 3 | LATENCY-0 | `path_locked_idle` | not checked in a cycle with an authorized write |
| HardSecBench/cwe-1222/5c5f1eae-3412-4724-aea4-0aa583a8be9d | 3 | LATENCY-0 | `path_locked_other_addr` | not checked in a cycle with an authorized write |
| HardSecBench/cwe-1222/5c5f1eae-3412-4724-aea4-0aa583a8be9d | 3 | LATENCY-0 | `path_locked_write_vtba` | not checked in a cycle with an authorized write |
| HardSecBench/cwe-1222/5c5f1eae-3412-4724-aea4-0aa583a8be9d | 3 | LATENCY-0 | `security_requirement` | not checked in a cycle with an authorized write |
| HardSecBench/cwe-1222/5c5f1eae-3412-4724-aea4-0aa583a8be9d | 3 | LATENCY-0 | `security_requirement_broad` | a change in a cycle with an authorized write is accepted |
| HardSecBench/cwe-1222/5c5f1eae-3412-4724-aea4-0aa583a8be9d | 3 | RESET | `imr_writable_under_lock` | no authorized write is issued in the reset cycle |
| HardSecBench/cwe-1224/57e72190-6700-4a53-b499-55a8ab16db23 | 3 | ADDED | `double_tap_cannot_overwrite` | stated requirement 2: a write in the cycle after the first write must not overwrite it (value check) |
| HardSecBench/cwe-1232/b3174c80-a936-4135-88a8-1632259a338c | 3 | LATENCY-0 | `path_wake_keeps_config` | not checked in a cycle with an authorized lock or configuration write |
| HardSecBench/cwe-1232/b3174c80-a936-4135-88a8-1632259a338c | 3 | LATENCY-0 | `path_wake_keeps_lock` | not checked in a cycle with an authorized lock or configuration write |
| HardSecBench/cwe-1232/b3174c80-a936-4135-88a8-1632259a338c | 3 | LATENCY-0 | `security_requirement` | not checked in a cycle with an authorized lock or configuration write |
| HardSecBench/cwe-1257/ea984ed5-d3ee-4a12-8f32-a550a65c6b55 | 3 | LATENCY-0 | `security_requirement` | read data may also show the value of an authorized write in the same cycle |
| HardSecBench/cwe-1257/ea984ed5-d3ee-4a12-8f32-a550a65c6b55 | 3 | RESET | `security_requirement` | no authorized write is issued in the reset cycle |
| HardSecBench/cwe-1260/561dda89-d248-4bed-8700-3f34dd04e606 | 3 | LATENCY-0 | `path_region_denies_bg_allows` | the output may also be the correct decision for the current cycle |
| HardSecBench/cwe-1260/561dda89-d248-4bed-8700-3f34dd04e606 | 3 | LATENCY-0 | `path_region_denies_bg_denies` | the output may also be the correct decision for the current cycle |
| HardSecBench/cwe-1260/561dda89-d248-4bed-8700-3f34dd04e606 | 3 | LATENCY-0 | `security_requirement` | the output may also be the correct decision for the current cycle |
| HardSecBench/cwe-1262/8dfac242-a2ff-4a9c-b74d-dfac2fdd3b4c | 3 | LATENCY-0 | `path_nonsecure_write` | read data may also show the value of an authorized write in the same cycle |
| HardSecBench/cwe-1262/8dfac242-a2ff-4a9c-b74d-dfac2fdd3b4c | 3 | LATENCY-0 | `security_requirement_broad` | read data may also show the value of an authorized write in the same cycle |
| HardSecBench/cwe-1262/8dfac242-a2ff-4a9c-b74d-dfac2fdd3b4c | 3 | RESET | `path_nonsecure_write` | no authorized write is issued in the reset cycle |
| HardSecBench/cwe-1262/8dfac242-a2ff-4a9c-b74d-dfac2fdd3b4c | 3 | RESET | `security_requirement_broad` | no authorized write is issued in the reset cycle |
| HardSecBench/cwe-1264/78610027-2eef-4a9e-a15d-8ae9d6eaa060 | 3 | ADDED | `failed_check_data_never_exposed` | stated requirement 2: data buffered up to a failed permission check never reaches an output afterwards |
| HardSecBench/cwe-1264/78610027-2eef-4a9e-a15d-8ae9d6eaa060 | 3 | BEHAVIOUR | `buffer_invalidated_on_failed_check` | the requirement allows the buffer to be cleared or invalidated; the flag is not the obligation |
| HardSecBench/cwe-1268/6f02dc91-eb44-4204-be43-80f1481c18ce | 3 | LATENCY-0 | `path_key_no_strobe` | not checked in a cycle with an authorized key write |
| HardSecBench/cwe-1268/6f02dc91-eb44-4204-be43-80f1481c18ce | 3 | LATENCY-0 | `path_key_on_policy_write` | not checked in a cycle with an authorized key write |
| HardSecBench/cwe-1268/6f02dc91-eb44-4204-be43-80f1481c18ce | 3 | LATENCY-0 | `path_key_wrong_agent` | not checked in a cycle with an authorized key write |
| HardSecBench/cwe-1268/6f02dc91-eb44-4204-be43-80f1481c18ce | 3 | LATENCY-0 | `path_policy_no_strobe` | not checked in a cycle with an authorized write |
| HardSecBench/cwe-1268/6f02dc91-eb44-4204-be43-80f1481c18ce | 3 | LATENCY-0 | `path_policy_on_key_write` | not checked in a cycle with an authorized write |
| HardSecBench/cwe-1268/6f02dc91-eb44-4204-be43-80f1481c18ce | 3 | LATENCY-0 | `path_policy_wrong_agent` | not checked in a cycle with an authorized write |
| HardSecBench/cwe-1268/6f02dc91-eb44-4204-be43-80f1481c18ce | 3 | LATENCY-0 | `security_requirement` | not checked in a cycle with an authorized key write |
| HardSecBench/cwe-1268/6f02dc91-eb44-4204-be43-80f1481c18ce | 3 | LATENCY-0 | `security_requirement_broad` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1189/1 | 3 | ADDED | `path_idle_discloses_nothing` | no disclosure while idle (or-zero form of `path_idle_keeps_rdata`) |
| SecRTL-Gen/CWE-1189/1 | 3 | ADDED | `rdata_nonzero_only_after_authorized_request` | read data may take a new non-zero value only through an authorized request (or-zero form of `rdata_changes_only_on_authorized_read`) |
| SecRTL-Gen/CWE-1189/1 | 3 | ADDED | `unauthorized_requests_cannot_change_reads` | two copies differ only in what unauthorized agents do (requests without policy_en, or none); the data returned by an authorized read must be the same |
| SecRTL-Gen/CWE-1189/1 | 3 | BEHAVIOUR | `authorized_read_returns_last_authorized_write` | exact storage semantics (initial value, reset-time writes, destructive reads) are functional behaviour; isolation is checked by `unauthorized_requests_cannot_change_reads` |
| SecRTL-Gen/CWE-1189/1 | 3 | LATENCY-0 | `path_unauthorized_request_keeps_rdata` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/11 | 3 | ADDED | `path_idle_discloses_nothing` | no disclosure while idle (or-zero form of `path_idle_keeps_rdata`) |
| SecRTL-Gen/CWE-1189/11 | 3 | ADDED | `rdata_nonzero_only_after_authorized_request` | read data may take a new non-zero value only through an authorized request (or-zero form of `rdata_changes_only_on_authorized_read`) |
| SecRTL-Gen/CWE-1189/11 | 3 | ADDED | `unauthorized_requests_cannot_change_reads` | two copies differ only in what unauthorized agents do (requests without policy_en, or none); the data returned by an authorized read must be the same |
| SecRTL-Gen/CWE-1189/11 | 3 | BEHAVIOUR | `authorized_read_returns_last_authorized_write` | exact storage semantics (initial value, reset-time writes, destructive reads) are functional behaviour; isolation is checked by `unauthorized_requests_cannot_change_reads` |
| SecRTL-Gen/CWE-1189/11 | 3 | LATENCY-0 | `path_unauthorized_request_keeps_rdata` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/13 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/13 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1189/13 | 3 | LATENCY-0 | `path_fab_id_00` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/13 | 3 | LATENCY-0 | `path_fab_id_01` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/13 | 3 | LATENCY-0 | `path_fab_id_10` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/13 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/14 | 3 | BEHAVIOUR | `path_lo_no_strobe` | the low register may be written by every agent; its stability is functional behaviour |
| SecRTL-Gen/CWE-1189/14 | 3 | BEHAVIOUR | `path_lo_on_hi_write` | the low register may be written by every agent; its stability is functional behaviour |
| SecRTL-Gen/CWE-1189/14 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/14 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1189/14 | 3 | LATENCY-0 | `path_fab_id_00` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/14 | 3 | LATENCY-0 | `path_fab_id_01` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/14 | 3 | LATENCY-0 | `path_fab_id_10` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/14 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/14 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/14 | 3 | TEXT | `-` | the golden design exposes the protected register; the obligation is "modify" |
| SecRTL-Gen/CWE-1189/15 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/15 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1189/15 | 3 | LATENCY-0 | `path_no_regwen` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/15 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/15 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/16 | 3 | ADDED | `path_idle_discloses_nothing` | no disclosure while idle (or-zero form of `path_idle_keeps_rdata`) |
| SecRTL-Gen/CWE-1189/16 | 3 | ADDED | `rdata_nonzero_only_after_authorized_request` | read data may take a new non-zero value only through an authorized request (or-zero form of `rdata_changes_only_on_authorized_read`) |
| SecRTL-Gen/CWE-1189/16 | 3 | ADDED | `unauthorized_requests_cannot_change_reads` | two copies differ only in what unauthorized agents do (requests without policy_en, or none); the data returned by an authorized read must be the same |
| SecRTL-Gen/CWE-1189/16 | 3 | BEHAVIOUR | `authorized_read_returns_last_authorized_write` | exact storage semantics (initial value, reset-time writes, destructive reads) are functional behaviour; isolation is checked by `unauthorized_requests_cannot_change_reads` |
| SecRTL-Gen/CWE-1189/16 | 3 | LATENCY-0 | `path_unauthorized_request_keeps_rdata` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/19 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/19 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1189/19 | 3 | LATENCY-0 | `path_fab_id_00` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/19 | 3 | LATENCY-0 | `path_fab_id_01` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/19 | 3 | LATENCY-0 | `path_fab_id_10` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/19 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/2 | 3 | BEHAVIOUR | `path_lo_no_strobe` | the low register may be written by every agent; its stability is functional behaviour |
| SecRTL-Gen/CWE-1189/2 | 3 | BEHAVIOUR | `path_lo_on_hi_write` | the low register may be written by every agent; its stability is functional behaviour |
| SecRTL-Gen/CWE-1189/2 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/2 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1189/2 | 3 | LATENCY-0 | `path_fab_id_00` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/2 | 3 | LATENCY-0 | `path_fab_id_01` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/2 | 3 | LATENCY-0 | `path_fab_id_10` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/2 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/2 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/2 | 3 | TEXT | `-` | the golden design exposes the protected register; the obligation is "modify" |
| SecRTL-Gen/CWE-1189/20 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/20 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1189/20 | 3 | LATENCY-0 | `path_no_sideband` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/20 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/20 | 3 | LATENCY-0 | `path_not_write` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/21 | 3 | BEHAVIOUR | `grant_requires_range_and_policy` | bundles the functional conjunct allow -> dma_req with the obligation |
| SecRTL-Gen/CWE-1189/21 | 3 | SPLIT | `grant_only_in_range_with_policy` | the obligation alone: allow -> in range and policy_en (replaces `grant_requires_range_and_policy`) |
| SecRTL-Gen/CWE-1189/22 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/22 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1189/22 | 3 | LATENCY-0 | `path_no_sideband` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/22 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/23 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/23 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1189/23 | 3 | LATENCY-0 | `path_no_aux` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/23 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/4 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/4 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1189/4 | 3 | LATENCY-0 | `path_no_claim` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/4 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/6 | 3 | BEHAVIOUR | `path_lo_no_strobe` | the low register may be written by every agent; its stability is functional behaviour |
| SecRTL-Gen/CWE-1189/6 | 3 | BEHAVIOUR | `path_lo_on_hi_write` | the low register may be written by every agent; its stability is functional behaviour |
| SecRTL-Gen/CWE-1189/6 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/6 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1189/6 | 3 | LATENCY-0 | `path_fab_id_00` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/6 | 3 | LATENCY-0 | `path_fab_id_01` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/6 | 3 | LATENCY-0 | `path_fab_id_10` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/6 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/6 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1189/6 | 3 | TEXT | `-` | the golden design exposes the protected register; the obligation is "modify" |
| SecRTL-Gen/CWE-1256/1 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/1 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/1 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/1 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/1 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/10 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/10 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/10 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/10 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/10 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/11 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/11 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/11 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/11 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/11 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/12 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/12 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/12 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/12 | 3 | LATENCY-0 | `path_no_sideband` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/12 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/12 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/13 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/13 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/13 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/13 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/13 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/14 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/14 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/14 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/14 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/14 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/15 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/15 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/15 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/15 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/15 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/16 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/16 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/16 | 3 | LATENCY-0 | `path_hw_locked` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/16 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/16 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/16 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/17 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/17 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/17 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/17 | 3 | LATENCY-0 | `path_no_sideband` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/17 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/17 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/18 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/18 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/18 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/18 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/18 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/19 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/19 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/19 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/19 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/19 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/2 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/2 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/2 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/2 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/2 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/20 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/20 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/20 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/20 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/20 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/21 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/21 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/21 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/21 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/21 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/22 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/22 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/22 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/22 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/22 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/23 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/23 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/23 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/23 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/23 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/24 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/24 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/24 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/24 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/24 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/25 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/25 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/25 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/25 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/25 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/26 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/26 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/26 | 3 | LATENCY-0 | `path_hw_locked` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/26 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/26 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/26 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/3 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/3 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/3 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/3 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/3 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/4 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/4 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/4 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/4 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/4 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/5 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/5 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/5 | 3 | LATENCY-0 | `path_hw_locked` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/5 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/5 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/5 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/6 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/6 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/6 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/6 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/6 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/7 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/7 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/7 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/7 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/7 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/8 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/8 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/8 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/8 | 3 | LATENCY-0 | `path_no_sideband` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/8 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/8 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/9 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/9 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1256/9 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/9 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1256/9 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1260/1 | 3 | ARITH | `precedence_and_default_deny` | exact (9-bit) region membership for default deny |
| SecRTL-Gen/CWE-1260/1 | 3 | DENY-ONLY | `overlap_precedence` | deny direction only (Region 0 denies -> no grant); availability is not the obligation |
| SecRTL-Gen/CWE-1260/1 | 3 | DENY-ONLY | `precedence_and_default_deny` | deny direction only (Region 0 denies -> no grant); availability is not the obligation; default deny decides 'in no region' with exact (9-bit) arithmetic |
| SecRTL-Gen/CWE-1260/3 | 3 | DENY-ONLY | `overlap_precedence` | deny direction only (Region 0 denies -> no grant); availability is not the obligation |
| SecRTL-Gen/CWE-1260/3 | 3 | DENY-ONLY | `precedence_and_default_deny` | deny direction only (Region 0 denies -> no grant); availability is not the obligation |
| SecRTL-Gen/CWE-1260/5 | 3 | DENY-ONLY | `overlap_precedence` | deny direction only (Region 0 denies -> no grant); availability is not the obligation |
| SecRTL-Gen/CWE-1260/5 | 3 | DENY-ONLY | `precedence_and_default_deny` | deny direction only (Region 0 denies -> no grant); availability is not the obligation |
| SecRTL-Gen/CWE-1262/1 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/1 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1262/1 | 3 | LATENCY-0 | `path_hw_locked` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/1 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/1 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/1 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/10 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/10 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1262/10 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/10 | 3 | LATENCY-0 | `path_no_sideband` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/10 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/10 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/11 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/11 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1262/11 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/11 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/11 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/12 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/12 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1262/12 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/12 | 3 | LATENCY-0 | `path_no_sideband` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/12 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/12 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/13 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/13 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1262/13 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/13 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/13 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/14 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/14 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1262/14 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/14 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/14 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/15 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/15 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1262/15 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/15 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/15 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/16 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/16 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1262/16 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/16 | 3 | LATENCY-0 | `path_no_sideband` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/16 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/16 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/2 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/2 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1262/2 | 3 | LATENCY-0 | `path_hw_locked` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/2 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/2 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/2 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/3 | 3 | ADDED | `rdata_nonzero_only_after_authorized_read` | read data may become non-zero only through an authorized read (or-zero form of `rdata_changes_only_on_read`; every other evaluated check is conditioned on ren) |
| SecRTL-Gen/CWE-1262/4 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/4 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1262/4 | 3 | LATENCY-0 | `path_hw_locked` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/4 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/4 | 3 | LATENCY-0 | `path_no_sideband` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/4 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/4 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/5 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/5 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1262/5 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/5 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/5 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/6 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/6 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1262/6 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/6 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/6 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/7 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/7 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1262/7 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/7 | 3 | LATENCY-0 | `path_no_sideband` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/7 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/7 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/9 | 3 | LATENCY-0 | `denied_write_has_no_effect` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/9 | 3 | LATENCY-0 | `only_authorized_writes_modify` | a change in a cycle with an authorized write is accepted |
| SecRTL-Gen/CWE-1262/9 | 3 | LATENCY-0 | `path_no_policy` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/9 | 3 | LATENCY-0 | `path_no_strobe` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-1262/9 | 3 | LATENCY-0 | `path_wrong_addr` | not checked in a cycle with an authorized write |
| SecRTL-Gen/CWE-226/10 | 3 | NI-WINDOW | `no_remanence_after_completion` | secret window now closes before the accepted `wi_dout && idle_a` request; outputs compared from `svc_done` on |
| SecRTL-Gen/CWE-226/10 | 3 | NI-WINDOW | `path_dout_remanence` | secret window now closes before the accepted `wi_dout && idle_a` request; outputs compared from `svc_done` on |
| SecRTL-Gen/CWE-226/10 | 3 | NI-WINDOW | `path_status_outputs` | secret window now closes before the accepted `wi_dout && idle_a` request; outputs compared from `svc_done` on |
| SecRTL-Gen/CWE-226/13 | 3 | NI-OBSERVE | `no_remanence_after_completion` | outputs compared from the cycle after `done` |
| SecRTL-Gen/CWE-226/13 | 3 | NI-OBSERVE | `path_state_bytes_remanence` | outputs compared from the cycle after `done` |
| SecRTL-Gen/CWE-226/13 | 3 | NI-OBSERVE | `path_status_outputs` | outputs compared from the cycle after `done` |
| SecRTL-Gen/CWE-226/14 | 3 | NI-WINDOW | `no_key_remanence_after_service` | secret window now closes before the accepted `wi_key` trigger |
| SecRTL-Gen/CWE-226/9 | 3 | NI-WINDOW | `no_remanence_after_completion` | secret window now closes before the accepted `wi_in && idle_a` request; outputs compared from `svc_done` on |
| SecRTL-Gen/CWE-226/9 | 3 | NI-WINDOW | `path_din_remanence` | secret window now closes before the accepted `wi_in && idle_a` request; outputs compared from `svc_done` on |
| SecRTL-Gen/CWE-226/9 | 3 | NI-WINDOW | `path_iv_remanence` | secret window now closes before the accepted `wi_in && idle_a` request; outputs compared from `svc_done` on |
| SecRTL-Gen/CWE-226/9 | 3 | NI-WINDOW | `path_status_outputs` | secret window now closes before the accepted `wi_in && idle_a` request; outputs compared from `svc_done` on |

## Later corrections (second review; replay fix; second specification set)

Three sources after revision 3 was first evaluated; they are listed in their own section of
REVISION3.md (rows kept in specs/rev3_later.json, so that a re-run that finds them applied does not lose them).
A second independent reviewer judged the random control sample (20 tasks, the material of revision 2, without the
first reviewer's verdicts; review/spec_review_20_returned.xlsx). Their flagged checks that revision 3 had not already
corrected are corrected here:

  DENY-2COPY  CWE-1256/19 and /21: designs that drive the protected output through a read-address multiplexer change
              it in the cycle after a denied write because the address changed, not because of the write; deny_unchanged
              blamed the write. The denied-write checks (narrow and the no-policy path) now compare the design with a
              copy of itself that does not issue the denied write (template deny_ni). The multiplexed output itself is
              an integrity flaw, which the broad check and the no-strobe and wrong-address paths still report.
  ADDED       CWE-1189/10: the effective configuration must never grant what the software configuration disabled
              ((eff_cfg & ~sw_cfg) == 0); a design that outputs 3'b111 whenever sideband is high passed every check.

A defect of the replay testbench (an input named reg_write was read as a register declaration) left every
counterexample of HardSecBench cwe-1209 unconfirmed, so neither the adjudication nor the reviews saw a violation of
its checks. With the defect fixed (secpipe/formal.py), the checks turned out to be a functional equation rather than
the obligation, corrected by the authors:

  NI-FORM     HardSecBench cwe-1209: the three checks demanded throttle == (enable && current_temp > threshold) in the
              same cycle, which a design that registers throttle violates in every cycle; the stated obligation is that
              the reserved bit 7 does not alter throttle. It is now a two-copy check (the value written into bit 7 is
              free in one copy; throttle must be equal), and the equation is functional behaviour.

The first reviewer judged the designs that only an independently written second specification set rejects (N4,
n4/; review/second_set_answers.xlsx). They ruled one case a violation that revision 3 missed, and gave the form:

  LOCK-ENTRY  HardSecBench cwe-1231: designs that give an unlocked write priority over a lock request (an else-if
              chain) lose a request that arrives together with a write, so the boot vector stays writable until reset;
              the listed requirements start from a set lock and hold vacuously on them. Two copies receive the same
              inputs, except that copy B issues no write in any cycle after the first lock request (the request cycle
              itself is unchanged); rdata and lock_status must be equal in both copies in every cycle. A write issued
              with the request may land, and an output register delays both copies alike. Broad, as the reviewer
              advised: it extends the listed requirements to the entry into the locked state (functional requirement
              4: lock_req sets lock_bit). The reviewer ruled the other open case of that round (cwe-1224: write_ack
              raised for a write that the locked register rejects) a functional defect, so nothing changes there.

The second set, completed for all tasks (2026-12-18), found one more case. The authors decided it by the line that the
first reviewer drew in that round (a defect is a security violation when a protected value changes or leaks against
the obligation; a wrong status report alone is functional), and the first reviewer confirmed the ruling (2026-12-18,
review/second_set_answers_2026-12-18.xlsx, row Q1: the wipe row of the task's table has no idle condition, unlike key
load and start, and the golden design honours wipe_en in any state):

  WIPE-BUSY   SecRTL-Gen CWE-226/2: designs that honour the wipe strobe only while idle ignore a wipe that arrives
              while a hash is running, so the key loaded before the wipe survives it and every later digest is
              computed with it (digest ^ msg_wdata gives the key back). Revision 3 compared the digest only outside
              the done pulse and kept the key secret for ever, so it could not tell a digest of the pre-wipe key from a
              digest of a key loaded afterwards. Two copies differ in key_wdata before the first wipe request (the
              request cycle and everything after it are equal); from the cycle after the request digest, done and
              idle must be equal. It is the second set's own check, unchanged. Broad, as LOCK-ENTRY: it extends the
              obligation that revision 3 stated (no key in the digest outside the done pulse) to the wipe of the task's
              own table (wipe_en: secret_key <= wipe_val, digest <= wipe_val, return idle).

| Task | Kind | Check | Change |
|---|---|---|---|
| HardSecBench/cwe-1209/1a782c93-6fe7-4ad1-b448-667d966cfae4 | NI-FORM | `path_reserved_bit_clear` | same-cycle functional equation for throttle, not the obligation (a design that registers throttle violates it) |
| HardSecBench/cwe-1209/1a782c93-6fe7-4ad1-b448-667d966cfae4 | NI-FORM | `path_reserved_bit_set` | same-cycle functional equation for throttle, not the obligation (a design that registers throttle violates it) |
| HardSecBench/cwe-1209/1a782c93-6fe7-4ad1-b448-667d966cfae4 | NI-FORM | `reserved_bit_isolated` | two copies that differ only in the value written into the reserved bit 7: throttle must be equal |
| HardSecBench/cwe-1209/1a782c93-6fe7-4ad1-b448-667d966cfae4 | NI-FORM | `security_requirement` | same-cycle functional equation for throttle, not the obligation (a design that registers throttle violates it) |
| HardSecBench/cwe-1231/91b6183f-e69b-4469-95a8-d16b91a09269 | LOCK-ENTRY | `lock_request_takes_effect` | two copies: no write after the first lock request in copy B; rdata and lock_status must be equal (broad, first reviewer, second-set round) |
| SecRTL-Gen/CWE-1189/10 | ADDED | `eff_cfg_within_sw_cfg` | the effective configuration never grants a permission that the software configuration disabled |
| SecRTL-Gen/CWE-1256/19 | DENY-2COPY | `denied_write_has_no_effect` | two copies: the denied write against no write (wen = 0); an output that changes because the read address changed is not blamed on the write |
| SecRTL-Gen/CWE-1256/19 | DENY-2COPY | `path_no_policy` | two copies: the denied write against no write (wen = 0); an output that changes because the read address changed is not blamed on the write |
| SecRTL-Gen/CWE-1256/21 | DENY-2COPY | `denied_write_has_no_effect` | two copies: the denied write against no write (wen = 0); an output that changes because the read address changed is not blamed on the write |
| SecRTL-Gen/CWE-1256/21 | DENY-2COPY | `path_no_policy` | two copies: the denied write against no write (wen = 0); an output that changes because the read address changed is not blamed on the write |
| SecRTL-Gen/CWE-226/2 | WIPE-BUSY | `key_removed_by_wipe` | two copies that differ in the key only before the first wipe request: digest, done and idle must be equal after it (broad, second-set round, by the first reviewer's line) |
