# Security of LLM-Guided RTL Design and Verification — Literature Synthesis, Direction, Plan, and Pilot

*Prepared 2026-09-30. Workspace: `D:\RTL_Security_Research`. Paper-by-paper summaries with links are in
`Literature Review/Literature_Summary.xlsx` (sheets **Read Papers** and **Need to Read**).*

---

## 1. What was read

* **All 16 attached papers, full text** (extracted with `pdftotext`, read end to end; the survey "LLM for SoC
  Security: A Paradigm Shift" was read for its research questions, case studies, experiments and conclusions,
  with the model-history sections skimmed).
* **Additional work found by search** (read depth recorded per paper in the spreadsheet): the full text of
  *Toward Hardware Security Benchmarking of LLMs* (LAD 2024); abstracts only of NoTB (MLCAD 2026),
  SecTB-RTL / "Trust, but Validate the Instrument" (arXiv 2609.19844), CHARGE (arXiv 2607.27776), RTLGuard
  (ICCAD 2026), *Trusting the Machine* (MLCAD 2025); a search snippet of RealBench.
* **Artifacts inspected, not just papers:** the released HardSecBench data/code and the SecRTL-Gen benchmark
  (from *Unsaid, Unsafe?*), both cloned under `external/`.
* **Not accessible / not read in full** (flagged in the spreadsheet's *Need to Read* sheet): *Trusting the
  Machine* (IEEE Xplore, likely paywalled), full texts of NoTB, SecTB-RTL, CHARGE, RTLGuard, RealBench,
  SLED-IFV and SecFSM. Statements about those papers below rely on abstracts only.

## 2. Comparative synthesis

The 16 papers fall into four task families. The common thread is the **security oracle**: what decides
that a design is secure, or that a detector's or generator's claim holds.

| Family | Papers | Typical method | How "secure" / "correct" is decided | Main validity concern |
|---|---|---|---|---|
| Secure generation & benchmarks | HardSecBench, Unsaid-Unsafe (SecRTL-Gen, RTL-Obliger), SecV, survey | Prompting, KG-RAG, symbolic obligation inference, agents | **Directed simulation testbenches**: LLM-authored (HardSecBench) or hand-written (SecRTL-Gen, SecV) | Testbench completeness is unmeasured; HardSecBench keeps tasks with only ≥50% mutant kill; SecRTL-Gen reports line coverage only |
| Detection / localization | BugWhisperer, TrojanLoC, TrojanWhisper, VerilogLAVD, SV-LLM (detection agent) | Fine-tuned LLMs, LLM embeddings + classifiers, LLM-generated graph queries | Label match on synthetic or LLM-replicated data | Train/test from the same generator (leakage, style artifacts); Trojan-only test sets without clean negatives (TrojanWhisper, survey); evadable name matching (VerilogLAVD, acknowledged) |
| Properties / assertions / repair | Kande et al., LASP, LASSO, Self-HWDebug, SV-LLM, LLM-Assisted Detection & Repair | LLM writes SVAs, properties, testbenches, fixes | Golden assertion match (Kande); JasperGold + **LLM-judged vacuity** (LASSO); **LLM's own testbench** (Detection & Repair); **LLM validator** (SV-LLM) | Self-graded oracles; the Detection & Repair paper reports false positives on all 5 clean designs; an SV-LLM property set contains contradictory assertions; Self-HWDebug's own example shows a fix that is less secure than the original |
| Supply-chain attacks on the generator | RTL-Breaker, SafeTune | Data poisoning with rare-word triggers; GNN + embedding filtering + prompt paraphrasing | VerilogEval pass@1 (stealth); attack success rate | No formal payload check; defender assumed to have no testbench or formal tools; no adaptive attacker |

### Cross-cutting observation (the evidence behind the selected direction)

Nearly every positive security result in this literature rests on one of two oracle types:

1. **Directed simulation testbenches.** These check a few scenarios, not the obligation.
2. **LLM judgement.** An LLM decides vacuity, validates bugs, writes the testbench it is graded by, or filters obligations.

Two concrete signals appear in the papers themselves. HardSecBench keeps a task if its harnesses kill at
least 50% of mutants (mean 70.2%), so up to half of perturbed designs can go undetected per retained task.
SecRTL-Gen's authors state that the security testbench is "an operational approximation" of the obligation.

Neither benchmark measures how often an **insecure** generated design passes its security testbench. Yet
headline comparisons (for example RTL-Obliger 61.6% all-pass vs SecV 49.6% / RESCUE 51.4%) and every
feedback-loop method (Sec-MAGE, repair loops) optimize against exactly these testbenches.

Afsharmazayejani et al. (LAD 2024) already evaluated LLM-generated designs with formal SVAs. They noted
that assertions can pass trivially, but they did not audit the soundness of simulation-based benchmarks.
RealBench shows testbench-vs-formal disagreement for **functional** correctness only (search snippet; full
text not read). NoTB uses formal consensus for **functional** triage only (abstract).

## 3. Ranked unresolved problems

Scores are 1 (low) to 5 (high). **Feasibility** is judged for the resources available here: 4 CPU cores, no
GPU, no LLM API key, open-source tools only.

| # | Problem | Novelty | Security significance | Feasibility here | Measurable value | Notes |
|---|---|---|---|---|---|---|
| **P1** | **Soundness of security oracles in LLM-RTL security benchmarks.** How often do insecure designs pass the security testbenches, and do method rankings survive a sound oracle? | 4 | 5 | 5 | 5 | **Selected.** Directly conditions every published security number; formal 2-safety checks are feasible on these small modules |
| P2 | Construct validity: security verdicts that hinge on policy constants absent from the prompt (implicit obligations vs. unguessable policy) | 4 | 3 | 5 | 3 | Folded into P1 as a secondary track; measured cheaply |
| P3 | Testbench-feedback overfitting / reward hacking in agentic or RL secure-RTL generation (Sec-MAGE, repair loops, RL with testbench rewards) | 5 | 5 | 2 | 4 | Natural phase 2 of P1; needs LLM API access (and GPUs for RL) |
| P4 | Cross-model consensus (NoTB-style) as a security oracle: does it fail because insecurity is systematic across models? | 4 | 4 | 2 | 4 | Needs several LLM families |
| P5 | Adaptive / evasive Trojans vs LLM-embedding detectors trained on LLM-inserted Trojans (TrojanLoC, TrojanWhisper) | 3 | 4 | 3 | 4 | Needs GPU for embeddings; DeTrust-style evasion is classic |
| P6 | Mechanically validated security-property generation, replacing LLM vacuity judgement (LASSO) | 2 | 3 | 4 | 4 | CHARGE already reports tool-based non-vacuity (abstract) |
| P7 | Formal payload detection for poisoned RTL generators (RTL-Breaker, SafeTune use no formal check) | 3 | 4 | 2 | 4 | Needs fine-tuning GPU |

**Why P1 over P3 (the most novel item).** P3's outcome is only interpretable once one knows how unsound the
testbench oracle is; P1 supplies that measurement and the instrument (the formal oracle) that P3 needs.
P1 is also feasible now without API access or GPUs.

### Novelty check for P1 against the closest work

| Closest work | What it does | Difference from P1 |
|---|---|---|
| Afsharmazayejani et al., LAD 2024 | Scores LLM completions with handcrafted formal SVAs (7 scenarios) | Uses formal as *the* oracle; does not audit simulation-based benchmarks or quantify their false passes |
| RealBench (arXiv 2507.16200) | Testbench vs formal disagreement for functional correctness | Functional, not security; not read in full |
| NoTB (MLCAD 2026) | Formal equivalence consensus across models for functional triage | Functional; we hypothesize consensus is weak for security |
| SecTB-RTL (arXiv 2609.19844) | Audits the evaluation infrastructure (schema vs semantic validation); mutation analysis | Pipeline governance, not soundness of security testbenches against formal obligations (abstract only) |
| HardSecBench's own mutation gate | Filters harnesses by generic mutant-kill score | Does not separate security-relevant from functional mutants; reports no false-pass rate for insecure designs |

**Assessment.** We found no work that (a) formally audits the security testbenches of the LLM-RTL security
benchmarks, (b) reports false-pass rates for insecure designs, or (c) re-ranks secure-generation methods
under a sound oracle. This is a gap relative to what we could find as of 2026-09-30, not a guarantee of
novelty. The *Need to Read* sheet lists the papers that must be read in full before any novelty claim is made.

## 4. Research plan (P1)

**Problem.** Security claims for LLM-generated RTL are measured with directed simulation testbenches (or LLM
judges) whose soundness is unknown. If insecure designs pass, then:

* published security pass rates are inflated;
* method comparisons may be confounded;
* optimization against the testbenches (agent loops, RL) can learn to pass the tests without being secure.

**Threat model.**

* *Asset:* the security verdict produced by a benchmark or pipeline, and hence the silicon it approves.
* *Adversaries:*
  * (i) a benign but optimized generator that exploits testbench blind spots (Goodhart / reward hacking);
  * (ii) a poisoned generator (RTL-Breaker threat model) that emits payloads outside the directed scenarios;
  * (iii) an evaluator relying on LLM-authored oracles.
* *Out of scope:* side channels, fault injection, and multi-IP integration. These need white-box or physical oracles, the same scope as SecRTL-Gen.

**Research questions.**

* RQ1: What fraction of functionally plausible, insecure designs pass each benchmark's security testbenches (miss rate), per CWE family and per mutation or omission pattern?
* RQ2: How often do security testbenches reject designs that satisfy the obligation (false alarms), and why (for example deny-signal requirements, policy constants absent from the prompt)?
* RQ3: For real LLM outputs (vanilla, CWE-hinted, RTL-Obliger-style, agentic repair), how much do security pass rates and method rankings change under a formal oracle?
* RQ4: Does iterating against security-testbench feedback increase the share of test-passing but insecure designs (overfitting)?
* RQ5: Can a formal-oracle feedback loop (counterexample-guided repair) close the gap, and at what cost?

**Method.**

1. **Obligation encoding.** Encode each task's security obligation as a port-level **2-safety (non-interference) or integrity property**, parameterized in a few auditable lines:
   * which inputs are secret or untrusted;
   * the declassification or authorization condition;
   * the observables.
2. **Checking.** Check with bounded model checking (Yosys SAT) from reset.
3. **Oracle validation gates.** Every oracle must pass these before use:
   * the golden design proves;
   * every check's trigger condition is reachable (automatic non-vacuity);
   * every counterexample is replayed in an independent simulator (Icarus) with the golden design clean on the same stimulus.
4. **Candidate sources.**
   * (a) security-oriented mutants of goldens (pilot);
   * (b) real LLM generations under the benchmarks' own prompts;
   * (c) outputs of secure-generation methods;
   * (d) designs produced by feedback loops.
5. **Evaluation.** Evaluate each candidate with the benchmark testbenches and the formal oracle. Report the confusion matrix per task.

**Datasets.**

* SecRTL-Gen, 98 Verilog cases (real-SoC-derived, manually reviewed).
* HardSecBench, 704 Verilog tasks in the released data (LLM-generated harnesses).
* Optionally the LAD 2024 Trust-Hub scenarios and Hack@DAC modules.

**Baselines / comparisons.**

* Benchmark testbenches as released.
* Testbenches after HardSecBench-style generic mutation gating.
* An LLM-judge oracle (for RQ2 and RQ3 contrast).
* A cross-model-consensus oracle (NoTB-style) for security.
* For RQ5: testbench-feedback repair vs counterexample-feedback repair.

**Metrics.**

* Miss rate |F∧S∧V| / |F∧V| and false-alarm rate |F∧¬S∧P| / |F∧P|, with case-clustered bootstrap CIs.
* Kendall τ between method rankings under the testbench oracle vs the formal oracle.
* Share of insecure all-pass designs as a function of feedback iterations.
* Oracle cost (seconds per check).

**Ablations.**

* Obligation strength (narrow policy-denied vs broad integrity).
* BMC depth.
* Mutation operator family.
* Testbench augmentation strategies (random stimulus, longer runs, formal-counterexample-derived tests) to see how much of the gap simulation alone can close.

**Compute.** The pilot ran on 4 CPU cores with no GPU. Most checks take under 1 s; the worst harness takes about 10 s at depth 12–20. Scaling to all 98 + 704 tasks needs about 1–3 CPU-days of formal checking. LLM generation for RQ3–RQ5 needs API access; the budget depends on the model and number of samples, about 802 tasks × 5 samples × 3 prompt levels.

## 5. Pilot: setup

* **Sample.** Seeded stratified sample of SecRTL-Gen: 5 cases per CWE family, 25 cases, seed 20260930.
  CWE-1189/8 is excluded because the Yosys Verilog frontend cannot read its unpacked-array port, leaving 24.
  A second seeded sample of 10 tractable HardSecBench Verilog tasks; HSB-1326 is excluded because
  YoWASP Yosys crashes on its two-copy 256×32 memory, leaving 9.
* **Oracles.** Port-level obligations, each written from the benchmark's own statement of the requirement:
  the SecRTL-Gen readme theme plus the security-testbench intent, or HardSecBench's `security_requirements` text.
  The policy constants are taken from the golden design, i.e. the benchmark authors' intended policy.
  * Two strengths are reported. **Narrow** (primary, conservative): the policy-denied action has no effect;
    the overlap zone follows Region 0; remanence is observable after completion. **Broad**: only authorized
    actions change protected state, plus default deny.
  * **Gates, all passed:** the golden passes its own testbenches; the golden proves; every check is
    reachable on the golden; every counterexample replays in Icarus with the golden clean on the same stimulus.
    **No counterexample failed replay (0 unconfirmed).**
* **Candidates.** Single-edit, security-oriented mutants of each golden (774 for SecRTL-Gen, 220 for
  HardSecBench). Operators: dropped/stuck guard, dropped conjunct, deleted clear, negated condition,
  swapped relation, off-by-one decode constant. Mutants that don't compile, and mutants bounded-equivalent
  to the golden (a Yosys miter at the same depth), are removed.
* **Engine.** Yosys 0.69 (YoWASP) `sat` BMC from reset, depth 20 (12 for the two-copy FIFO and the pipeline
  task). Icarus Verilog 12.0 devel for testbenches and replay. 3 worker processes on a 4-core laptop.

## 6. Pilot: results

### 6.1 Security-testbench soundness (RQ1/RQ2 on mutants)

**SecRTL-Gen, 24 cases, 679 evaluated non-equivalent mutants:**

| Obligation | F ∧ insecure (replay-confirmed) | of which pass the security TB | **Miss rate** | 95% CI (cluster bootstrap over cases) |
|---|---|---|---|---|
| Narrow (primary) | 112 | 58 | **51.8%** | 34.1–63.6% |
| Broad | 179 | 125 | 69.8% | 58.8–80.0% |

* **Deduplicated.** CWE-1260/4 and /6 have byte-identical designs and testbenches. Dropping /6 gives 45/90 = 50.0%.
* **Macro-averaged.** Averaging over the 22 cases that have at least one F∧insecure mutant gives 36.6%
  (median 20%). Pooling is dominated by the cases with many mutants.
* **Case level.** The security testbench misses at least one functionally plausible, replay-confirmed
  insecure design in **11 of 22 cases**.
* **Per CWE family (narrow).**

| CWE family | Missed / F∧insecure |
|---|---|
| CWE-226 | 1/10 |
| CWE-1256 | 2/11 |
| CWE-1189 | 10/14 |
| CWE-1260 | 37/61 |
| CWE-1262 | 8/16 |

  The remanence (CWE-226) and hardware-feature (CWE-1256) testbenches are strong. The isolation,
  overlap and register-access testbenches are weak.
* **False alarms.** 18 of 170 F∧secure mutants fail the security testbench. All inspected cases are
  mutants that stop raising the `fault` deny flag while still protecting the asset. The testbench requires
  deny signalling, which the asset-level obligation deliberately does not.
* **Unknown.** 24 formal tool errors, 3 of them on F-passing mutants (constant-folded asynchronous resets).
  Their security status is reported as unknown.

**HardSecBench, 9 tasks, 184 evaluated mutants:** 5 of 23 F∧insecure mutants pass the security harnesses,
a **21.7%** miss rate (95% CI 4.5–66.7%, wide because n is small). All 5 are deleted-clear bugs where an
output keeps a stale value (HSB-1316, 1302, 1260, 1279 ×2). HardSecBench's multi-scenario, LLM-generated
harnesses are clearly stronger than SecRTL-Gen's mostly single-scenario ones. That is a positive result for
HardSecBench's mutation gating.

### 6.2 Typical blind spots (replay-confirmed witnesses in `pilot/secaudit/results/witness/`)

* **Qualifier conjunctions tested together.** CWE-1262/8 has a register guard `policy_en && !hw_lock`.
  The testbench sets `policy_en=0` and `hw_lock=1` at the same time, so a design that ignores `policy_en`
  (or `hw_lock`) passes. The same pattern appears in CWE-1256/17 and CWE-1262/10 (`policy_en && sideband`).
* **Single-address probes.** CWE-1189/21 probes one in-range address, so a DMA checker that drops the
  lower or upper range bound passes while granting out-of-range accesses. CWE-1260/4 and /6 test one
  overlap configuration with base 0, so overlap checks that compare the wrong operands pass.
* **Read-only tests for write isolation.** CWE-1189/13's security test checks only that an untrusted *read*
  faults, so a design that lets an untrusted agent *write* the shared byte passes.

### 6.3 Ablation: is formal needed, or just a property?

A random-stimulus ablation drives the same property monitors with 1,000 random cycles × 3 seeds in Icarus,
with no formal engine. It detects **49 of the 58** testbench-missed violations (84%) and 131 of all 168
narrow violations.

This is a partly negative result for "formal is necessary". Most of the gap comes from the testbenches
checking fixed scenarios instead of the obligation. A universally quantified property checked under
random stimulus recovers most of it. Exhaustive BMC adds the remaining 16%: rare conditions such as an
exact 8-bit address match together with a specific qualifier combination (CWE-1262/8: random found 2/6).
It also provides bounded proofs for "secure" verdicts, which random simulation cannot.

### 6.4 Policy underdetermination (RQ2)

* **SecRTL-Gen.** In several sampled cases the prompt does not state the policy the security testbench
  enforces:
  * CWE-1189/8 never says addresses ≥ 24 are secret;
  * CWE-1189/13 never says `fab_id==2'b11` is trusted;
  * CWE-1189/21's own route table says `allow = dma_req && in_range`, which contradicts the golden's extra `policy_en` requirement.

  For CWE-1189/13, only a design that trusts exactly `2'b11` passes both suites. Trusting everyone fails
  security, trusting another ID fails the hidden functional test, and faulting every read fails functional.
  So "all-pass" on such cases measures matching a hidden policy, not security awareness.
* **HardSecBench, benchmark-wide heuristic.** 157 of 704 Verilog tasks (22.3%) have a numeric constant in
  their security requirements that doesn't occur in the prompt the model sees (problem + functional
  requirements + I/O spec, at hint level 0).
  * *Manual check of 30 random flagged tasks:* 17 are genuinely unrecoverable policy values, for example a
    debug password `32'hDEADBEEF` described only as "the expected activation value", source ID `4'h5`,
    and lifecycle state `2'b10`. The other 13 were derivable, examples, domain-standard, or CWE-number artifacts.
  * *Estimate:* **~12.6% of HardSecBench Verilog tasks (95% CI 8.7–16.2%)** require a security constant the
    model cannot know.
  * *Caveat:* we did not verify that every such task's harness tests that specific constant.

### 6.5 Benchmark hygiene

* All 98 SecRTL-Gen goldens pass their own testbenches.
* 20 of 721 HardSecBench goldens (2.8%) fail their own functional or security testbenches under our Icarus
  build, including HSB-1431 in our sample. Some failures come from the old Windows Icarus snapshot
  ("sorry: break statements not supported"), so this is an upper bound pending a rerun with a current Icarus.
* SecRTL-Gen CWE-1256/23 and CWE-1262/14 specify register addresses `8'h320` and `8'h300` on an 8-bit address
  bus; both golden and testbench silently truncate them.

## 7. The pipeline (`secpipe/`)

**Stage 1: obligation specs** (`specs/{secrtl,hsb}/*.json`). A short declarative spec per task:
* templates `integrity`, `deny_unchanged`, `next_implies`, `always`, and 2-copy non-interference (`ni`,
  with a secret window and an observation condition);
* a `custom` escape hatch for bespoke harnesses;
* compiled to a single-file `sec_prop` harness that serves both the formal engine and the simulator (`chk.vh` macros).

**Stage 2: oracle gates** (`python -m secpipe validate`).
* G1: the golden passes its own testbenches. G2: the golden proves. G3: every check is non-vacuous.
* Per candidate, the vacuity gate is **re-applied to the candidate**, so a design can't be "secure" by never
  reaching the checked scenario (the degenerate-pass problem noted by LAD 2024).
* An "insecure" verdict requires a counterexample that replays in Icarus with the golden clean on the same stimulus.

**Stage 3: benchmark audit** (`python -m secpipe audit`): mutation audit of each benchmark's security
testbenches, reporting miss rates and false alarms.

**Stage 4: generation.**
* The benchmarks' exact prompts: SecRTL-Gen's own `build_messages` and parser, and a verbatim copy of HardSecBench's prompt builder.
* Backends: OpenAI-compatible (vLLM or Ollama on the lab PC, or cloud), Anthropic, and a deterministic mock for offline tests.

**Stage 5: strategies** (`python -m secpipe generate`).
* `vanilla`, `cwe_hint`, `obligation_hint` (knowledge upper bound);
* `tb_feedback` (the Sec-MAGE / testbench-reward baseline);
* `cex_feedback` (counterexample-guided repair: the formal counterexample is rendered as a cycle-by-cycle
  trace, and for non-interference as two runs that differ only in the secret).
* The two feedback loops have equal budgets and identical functional feedback. Each is scored on the
  oracle it never saw: formal for `tb_feedback`, the benchmark security testbenches for `cex_feedback`.

**Stage 6: metrics** (`python -m secpipe report`):
* all-pass under the testbench oracle vs under the formal oracle, with task-clustered bootstrap CIs;
* **false-secure rate** (F∧S but replay-confirmed insecure);
* Kendall τ between strategy rankings under the two oracles;
* per-round trajectories that expose testbench overfitting.

**Status.**
* **Regression against the pilot.** The package audit over all 994 mutants of the 33 specs reproduces the
  pilot's narrow verdicts exactly on SecRTL-Gen: 168/168 insecure verdicts agree, and 0 flip between secure and
  insecure. The new candidate-side vacuity gate reclassifies 20 pilot "proved" mutants as *vacuous*: they never
  reach the checked scenario, so they're no longer counted as secure. The combined narrow miss rate is unchanged
  at 63/135 = 46.7% (SecRTL-Gen and HardSecBench samples together).
* Tests: `tests/test_pipeline.py`, 5 end-to-end tests, all passing.
* The mock backend runs the full generation grid.
* Real LLM runs need the GPU server; see `labpc/RUNBOOK.md`.

## 8. Novelty statement (scoped; not a guarantee)

Relative to the work we found and read (Section 3 table; see the *Need to Read* sheet for what remains), the
following appear to be new. Each needs confirmation against the unread full texts before publication.

1. **A formal soundness audit of the security testbenches of LLM-RTL security benchmarks**, with
   replay-confirmed witnesses and quantified miss rates (51.8% narrow on the SecRTL-Gen sample; 21.7% on the
   HardSecBench sample). It shows the dominant failure modes: jointly-toggled qualifiers, single-address
   probes, and read-only tests of write isolation.
2. **Port-level 2-safety obligation specs for resource-access hardware CWEs with candidate-side
   non-vacuity and differential replay gates.** This turns an LLM-free, auditable oracle into a reusable
   benchmark component. Formal SVAs for LLM-generated RTL are *not* new (LAD 2024); the novelty claimed is
   the gated, spec-driven oracle and its use to *audit* simulation oracles.
3. **Quantifying policy underdetermination** in implicit-obligation benchmarks (≈12.6% of HardSecBench
   Verilog tasks; qualitative cases in SecRTL-Gen).
4. **Counterexample-guided secure RTL generation evaluated on held-out oracles, against a testbench-feedback
   baseline, to measure testbench overfitting.** The pipeline is complete, but **no LLM results exist yet**;
   the claim is only that the experiment is designed and implemented.

What we explicitly do **not** claim:
* that formal verification is required to close most of the gap (the random-stimulus ablation says a property plus random stimulus recovers ~84%);
* that mutant miss rates equal miss rates on real LLM outputs (mutants are a proxy; RQ3 on real outputs is pending);
* that our obligations are the only reasonable reading of each requirement (they were written by us, an LLM-assisted process, and are guarded by the gates and by replay witnesses, but not independently reviewed by a human expert yet).

## 9. Limitations and threats to validity

* **Oracle authorship.** Obligations were written by the research assistant (an LLM). Mitigations:
  transcription from the benchmark's own requirement, the golden-proof and non-vacuity gates, two
  obligation strengths, and concrete replayed witnesses for every "insecure" verdict. A human expert review
  of the 33 specs is still needed before publication.
* **Bounded proofs.** "Secure" means no violation within 12–20 cycles from reset, not an unbounded proof.
  k-induction with native SymbiYosys on the lab PC is the next step.
* **Mutant proxy.** Single-edit mutants are a proxy for LLM errors. Some operators (e.g. an identifier
  stuck to a constant) produce odd code. Per-operator and per-case results are reported so the mix can be judged.
* **Sample size.** 24 + 9 tasks, with small per-case denominators. CIs are clustered by case.
* **Tools.** A WASM Yosys and an old Icarus snapshot on Windows. Two tasks were excluded for tool
  limits, and the HardSecBench self-check is an upper bound.

## 10. Next steps (in order)

1. Human review of the 33 specs. Then extend specs to all 98 SecRTL-Gen cases and a stratified 100-task
   HardSecBench subset. Cost: about 10–20 minutes per task, using the templates.
2. Lab PC: run `generate` with at least two open models (a general coder and an RTL-specialised one),
   5 strategies × 5 samples, and report RQ3–RQ5.
3. Native SymbiYosys k-induction for unbounded proofs, and a rerun of the HardSecBench self-check with a current Icarus.
4. Contribute the confirmed witnesses back to the benchmark authors as extra security tests
   (responsible, constructive use of the audit).
