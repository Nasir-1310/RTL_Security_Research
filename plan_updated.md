# Passing the Security Testbench Is Not Being Secure: Blind Spots, Hidden Policies, and Feedback Overfitting in LLM-Generated RTL

> **plan_updated.md** · 14 October 2026 · `plan.md` (Revision 2)-এর পরের সংস্করণ
>
> **ভাষা:** ব্যাখ্যা বাংলায়; title, novelty claim, research question ও hypothesis English-এ, যাতে paper-এ সরাসরি ব্যবহার করা যায়।
>
> **ভিত্তি:** `Literature Review/Literature_Summary.xlsx`-এর 41টি full-text paper, `report/research_report.md`-এর pilot, এবং `results/lab/`-এর তিনটি model-এর generation result।
>
> **অবস্থা:** এটি research plan, প্রকাশিত result নয়। §2-এর সংখ্যাগুলো preliminary: development task-এ, LLM-লিখিত (এখনো human-review হয়নি এমন) spec দিয়ে মাপা। Paper-এ দাবি করার আগে §7-এর confirmatory study-তে fresh held-out task-এ আবার মাপতে হবে।

---

## 0. plan.md থেকে কী বদলেছে

| বিষয় | plan.md (Revision 2) | plan_updated.md |
|---|---|---|
| কেন্দ্রীয় প্রশ্ন | দুটি valid policy-তে generation (policy-contrastive, Track B) | Security verdict কতটা বিশ্বাসযোগ্য: তিনটি measurable failure mode |
| বিদ্যমান result | "exploratory", confirmatory কাজে ব্যবহার হবে না | Preliminary evidence হিসেবে কেন্দ্রে; fresh held-out set-এ confirm করা হবে |
| Feedback overfitting (আগের D2) | দ্বিতীয় স্থানে, কারণ "data নেই" | মূল contribution C3; data আছে |
| Track B | মূল technical core | 1–2 সপ্তাহের gated pilot (C4, optional) |
| Human review | প্রতি task-এ দুজন independent reviewer | একজন expert সব spec দেখবেন; দ্বিতীয়জন random 25–30% দেখবেন, agreement (Cohen's κ) report হবে |
| Scale | সর্বোচ্চ 4,140 candidate + প্রতিটি policy-র reference design | বিদ্যমান pipeline-এ ~80–100 fresh task, 3 model family |
| Literature | GateTruth, SpecRead, HierSVA শুধু abstract/section পর্যায়ে | 8টি নতুন paper full text পড়া; differentiation matrix §5-এ |

কেন বদলানো হলো: Track B এখনো একটি নতুন ধারণা, কিন্তু এর payoff অনিশ্চিত এবং খরচ সবচেয়ে বেশি। আমাদের নিজেদের data-তে security obligation স্পষ্ট করে বললে model অনেক ভালো করে (§2, row 7), তাই সহজ policy pair-এ Track B-এর ফল "model যা বলা হয় তা-ই করে" ধরনের null হওয়ার ঝুঁকি আছে। অন্যদিকে আমাদের হাতে তিনটি result আছে, যেগুলোর সরাসরি prior work 41টি paper পড়ে ও targeted search করে খুঁজে পাইনি। তাই paper-এর কেন্দ্র এখন সেই তিনটি result।

---

## 1. এক নজরে

### 1.1 Working abstract (English, draft; numbers are preliminary)

> Security benchmarks for LLM-generated RTL decide whether a design is "secure" by running simulation testbenches. We ask whether those verdicts can be trusted. We audit the security testbenches of two public benchmarks, HardSecBench and SecRTL-Gen, with a deterministic, specification-driven 2-safety oracle: no LLM sits in the verdict path, and every "insecure" verdict is backed by a counterexample that replays in an independent simulator while the benchmark's own golden design passes the same stimulus. We find three measurable failure modes. First, security testbenches accept functionally correct designs that violate the benchmark's own security requirement: 52% of such security mutants in a SecRTL-Gen sample, and 12–20% of the test-accepted designs produced by two RTL-specialised LLMs. Second, roughly one in eight HardSecBench Verilog tasks needs a security-policy constant that the prompt never states, so part of the measured "security awareness" is the ability to guess a hidden policy; stating the missing obligation raises formally verified all-pass rates by 28–39 points. Third, when models repair their designs using testbench feedback, the share of test-passing but insecure designs grows from round to round in all three models we tested, and testbench-based scoring overrates such methods; counterexample feedback that does not reveal the obligation shows no such growth. We release the oracle, replayable witnesses, and strengthened tests.

### 1.2 Contributions (English)

- **C1 — Security-verdict audit.** The first independent audit, to our knowledge, of the security verdicts of public LLM-RTL security benchmarks, using replay-confirmed formal witnesses, for both controlled security mutants and naturally generated LLM outputs, plus a taxonomy of the testbench blind spots behind the misses.
- **C2 — Hidden security policies.** A measurement of how many benchmark tasks need security-policy information that the prompt never provides, and how much of the reported functional-versus-security gap disappears once only that information is supplied.
- **C3 — Security overfitting under testbench feedback.** Controlled evidence that testbench-guided repair loops increase test-passing but insecure RTL, measured with a held-out cross-oracle protocol, in which each loop is scored by the oracle it never saw.
- **C4 (optional, gated) — Policy tracking.** Whether models implement explicit, non-default security policies or revert to the canonical CWE behaviour. Reported only if the pilot in §8 succeeds.
- **A1 — Artifact (not a standalone novelty claim).** The gated oracle (`secpipe`), human-reviewed obligation specs, replayable witness packets, and stronger tests contributed back to the benchmark maintainers.

---

## 2. আমাদের হাতে থাকা preliminary evidence

Pilot = `report/research_report.md` (30 Sep 2026)। Lab = `results/lab/` (3টি open 7B model × 7টি strategy × 33টি task × 5টি sample; temperature 0.6; সর্বোচ্চ 4টি repair round)। Lab-এর paired সংখ্যা task-clustered bootstrap 95% CI সহ; within-arm ও trace-only তুলনাগুলো 14 October 2026-এ একই `secpipe/metrics.py` logic দিয়ে নতুন করে হিসাব করা।

| # | Finding | সংখ্যা | উৎস |
|---|---|---|---|
| 1 | SecRTL-Gen security testbench insecure mutant ধরতে পারে না | Functionally পাস করা, replay-confirmed 112টি insecure mutant-এর 58টি security TB pass করে: **51.8%** (95% CI 34.1–63.6%); 22টি case-এর 11টিতে অন্তত একটি miss | Pilot §6.1 |
| 2 | HardSecBench-এ একই মাপ | 23টির মধ্যে 5টি: **21.7%** (CI 4.5–66.7%, sample ছোট) | Pilot §6.1 |
| 3 | Blind-spot pattern | (a) qualifier একসঙ্গে toggle করা (CWE-1262/8-এ `policy_en` ও `hw_lock` একই test-এ); (b) একটিমাত্র address probe (CWE-1189/21); (c) write isolation-এর জন্য শুধু read test (CWE-1189/13) | Pilot §6.2 |
| 4 | Property-ই মূল, formal engine নয় | একই property random stimulus দিয়ে চালালে TB-missed 58টির 49টি (**84%**) ধরা পড়ে; বাকিগুলোর জন্য exhaustive (formal) search লাগে | Pilot §6.3 |
| 5 | Hidden policy constant | HardSecBench Verilog task-এর আনুমানিক **12.6%** (CI 8.7–16.2%)-এ এমন security constant লাগে যা prompt-এ নেই (heuristic 157/704 flagged; 30টির manual check-এ 17টি সত্যিই অজানা)। SecRTL-Gen CWE-1189/13-এ শুধু ঠিক `fab_id == 2'b11`-কে trust করা design দুটো suite-ই pass করে | Pilot §6.4 |
| 6 | Natural output-এ false acceptance | Vanilla prompt-এ test-accepted design-এর মধ্যে formally insecure: CodeV-R1-Distill **20.4%**, CodeV-R1-RL **12.5%**, Qwen2.5-Coder 5.3% | Lab |
| 7 | Obligation বললে বড় লাফ | `obligation_hint − vanilla` formal all-pass: **+28.5** [15.2, 42.4], **+32.7** [17.0, 47.9], **+38.8** [24.2, 53.3] pp (Qwen, Distill, RL) | Lab paired |
| 8 | Testbench feedback-এ security overfitting (within-arm) | Round 0 থেকে শেষ round পর্যন্ত false-secure-এর পরিবর্তন: **+2.4** [0.6, 4.8], **+6.2** [1.8, 11.7], **+4.9** [1.8, 8.5] pp; শেষে test-accepted design-এর 13.2%, 16.3%, 16.1% formally insecure | Lab, 14 Oct হিসাব |
| 9 | Obligation-text ছাড়া counterexample feedback | Within-arm পরিবর্তন +0.6 [0.0, 1.8], −0.6 [−4.2, 2.5], −2.5 [−5.6, 0.0] pp; TB feedback-এর তুলনায় paired false-secure −1.8 [−4.2, 0.0], **−7.5** [−14.0, −1.8], **−6.8** [−10.7, −3.1] pp; test-accepted-এর মধ্যে insecure 8.0%, 6.2%, 8.0% | Lab, 14 Oct হিসাব |
| 10 | কিন্তু formal-pass লাভের উৎস obligation text | `cex_trace_only − cex_feedback` formal all-pass: −29.1, −23.6, −34.0 pp; trace-only TB feedback-এর চেয়ে বেশি formal all-pass দেয় না (−5.5, −2.5, −9.9 pp) | Lab |
| 11 | Testbench scoring কোন strategy-কে বেশি ফোলায় | AP_tb − AP_formal: TB feedback +2.4 / +11.1 / +11.6; cwe_hint −0.6 / +6.6 / +7.3; vanilla +0.6 / +4.2 / +4.2; cex_feedback −1.2 / −4.3 / −3.6 pp | Lab |
| 12 | Ranking stability | Kendall τ (AP_tb বনাম AP_formal ranking) 0.90, 0.81, 0.81; অন্তত একটি swap: CodeV-Distill-এ TB অনুযায়ী `tb_feedback` (0.642) > `obligation_hint` (0.594), কিন্তু formal অনুযায়ী 0.531 < 0.612 | Lab |

**এই evidence-এর দুর্বলতা (confirmatory study-তে ঠিক করতে হবে):**

1. Obligation spec আগের একটি session-এ Claude লিখেছে; কোনো human expert এখনো review করেননি।
2. 33টি task development-এর সময় দেখা; এগুলো fresh test set নয়।
3. Formal check bounded (12–20 cycle), unbounded proof নয়।
4. শুধু তিনটি 7B open model; দুটি একই family-র (CodeV-R1)।
5. CodeV model-এ `tb_feedback` ও `cex_*` arm আলাদা round-0 design থেকে শুরু হয়েছে (প্রায় 160 pair-এর 0–1টিতে একই design)। Within-arm তুলনা (row 8–9) এতে প্রভাবিত হয় না, কিন্তু arm-to-arm তুলনা হয়।
6. `cex_feedback` natural-language obligation দেখায়, তাই এটি information-matched নয়। সৎ তুলনা হলো `tb_feedback` বনাম `cex_trace_only`।
7. HardSecBench self-check পুরোনো Windows Icarus snapshot-এ চালানো; golden failure সংখ্যা upper bound।

---

## 3. Novelty claims, citation সহ

প্রতিটি claim-এ চারটি অংশ: (ক) paper-এ বসানোর মতো English claim; (খ) prior work কী করেছে এবং আমাদের পার্থক্য কোথায়; (গ) এখনকার evidence; (ঘ) confirm করতে কী লাগবে এবং কী হলে claim বাতিল হবে। Citation key-গুলোর পূর্ণ তালিকা §14-এ।

English claim-গুলো target wording: §7-এর confirmatory study-তে ফল মিললে তবেই এই ভাষায় paper-এ যাবে। না মিললে "বাতিল হবে যদি" অংশ অনুযায়ী claim সংকুচিত হবে। "To our knowledge" কথাটি রাখতে হবে, কারণ search সম্পূর্ণ নয় (§12)।

### C1 — Security verdicts of LLM-RTL benchmarks are not sound, and we can measure by how much

**Claim (English):**

> To our knowledge, this is the first independent audit of the security verdicts produced by public LLM-RTL security benchmarks. Using a deterministic, specification-driven 2-safety oracle in which every "insecure" verdict is a counterexample replayed in an independent simulator against the benchmark's own golden design, we quantify how often the benchmarks' security testbenches accept functionally correct but insecure designs, both for controlled security mutants and for naturally generated LLM outputs, and we characterise the recurring testbench blind spots that cause these misses.

**Prior work ও আমাদের পার্থক্য:**

- **Generic benchmark audit আছে, কিন্তু security নয়।** [GateTruth] RTLLM v2.0-এর functional testbench mutation দিয়ে audit করেছে (46টির 33টি design 95% kill floor-এর নিচে), কিন্তু এটি simulation-only, কোনো security requirement বা formal oracle নেই, এবং শুধু golden-এর mutant দেখে, LLM output নয়। [RealBench] দেখিয়েছে test-pass করা functional RTL-এর 44.2% formal equivalence-এ fail করে, কিন্তু সেটিও functional। [RTL-BenchMT] flawed case খোঁজে শুধু সেখানে যেখানে সব model fail করে (false rejection); test ভুল design pass করালে (false acceptance) তা দেখে না।
- **Security benchmark নিজেরা নিজেদের test যাচাই করেছে আংশিকভাবে।** [HardSecBench] ≥50% mutation gate ব্যবহার করে (গড় 70.2%), যা অনেক insecure variant-কে pass করার সুযোগ রাখে। [Unsaid-Unsafe] (SecRTL-Gen) প্রতিটি security testbench manually review করেছে এবং 95.8% line coverage দেখিয়েছে; authors নিজেরাই testbench-কে "approximation" বলেছেন। কেউই independent oracle দিয়ে insecure design-এর acceptance মাপেনি।
- **Instrument audit আছে, কিন্তু অন্য instrument-এর।** [SecTB-RTL] AI-generated verification plan audit করে (1,860টির মাত্র 9টি plan production validation পাস করেছে); এটি benchmark-এর security verdict বা generated RTL audit করে না।
- **Formal security oracle আছে, কিন্তু design যাচাইয়ে, verdict audit-এ নয়।** [LAD2024] দেখিয়েছে functionality বন্ধ করলেও security assertion pass করতে পারে; [CHARGE] benchmark-এর তিনটি reference property-তেই ভুল পেয়েছে; [SecProps-OSHW] দেখিয়েছে property set বদলালে bug-finding result বদলায়; [SLED-IFV] ও [CellIFT] information-flow যাচাই করে। এরা কেউ benchmark-এর পাস/ফেল verdict-কে প্রশ্ন করেনি।
- **Software-এ analogue আছে।** [SecMutBench] দেখিয়েছে LLM-লিখিত Python security test-এর mutation score security সামর্থ্যকে গড়ে 2.2 গুণ বাড়িয়ে দেখায়। আমরা একই প্রশ্ন RTL benchmark testbench-এ formal witness দিয়ে করছি।
- **Survey দুটি সমস্যাটিকে খোলা বলেছে।** [HWSecSurvey26] benchmark-এর "reliable ground truth and rigorous artifact validation"-কে open research question (RQ3) বলেছে; [VerifSurvey26] বলেছে tool acceptance মানেই verification correctness নয়। দুটির কেউই মাপেনি।

**এখনকার evidence:** §2 row 1–4 ও 6।

**Confirm করতে যা লাগবে:** human-reviewed spec (§7.1); fresh held-out task (§7.2); যেখানে সম্ভব unbounded proof; mutant miss rate এবং natural output-এ false-secure rate দুটোই task-clustered CI সহ; blind-spot taxonomy-র frequency; clean control-এ false rejection rate (pilot-এ 18/170 F∧secure mutant security TB fail করেছিল, কারণ TB deny signal চায়)।

**Claim বাতিল হবে যদি:** fresh set-এ natural output-এর function-qualified false-secure share-এর upper 95% bound 5%-এর নিচে থাকে, অথবা human review-এর পরে অধিকাংশ "violation" আমাদের spec-এর ভুল প্রমাণিত হয়।

**Practical sub-claim C1b (English):**

> Checking a universally quantified security property with constrained-random stimulus recovers most testbench misses (84% in our pilot); exhaustive formal search is needed only for the rare qualifier combinations that remain. Benchmark maintainers can therefore close most of the gap cheaply by checking the property rather than fixed scenarios.

এটি "formal সবসময় দরকার" দাবির উল্টো, এবং সেটিই এর শক্তি: আমরা নিজেদের method-এর সীমা দেখাচ্ছি।

### C2 — Hidden security policies: part of what security benchmarks measure is policy guessing

**Claim (English):**

> We show that implicit-obligation security benchmarks are partly underdetermined: a measurable share of tasks require deployment-specific policy constants (trusted identities, protected address ranges, unlock values) that the prompt never states. A functionally correct and secure design that chooses a different but reasonable policy is therefore scored as a security failure. We estimate the prevalence of such tasks, separate obligations that a model can reasonably infer from those it cannot, and show that supplying only the missing policy information explains most of the measured security gap.

**Prior work ও আমাদের পার্থক্য:**

- **Functional benchmark-এ একই ধরনের সমস্যা দেখা গেছে।** [RTL-BenchMT] দেখিয়েছে functional benchmark task-এর প্রায় 5–10% ত্রুটিপূর্ণ, যার একটি বড় কারণ description-এ testbench-এর প্রয়োজনীয় detail না থাকা। [VClare] দেখিয়েছে spec-এ তথ্য অনুপস্থিত থাকলে automated repair তা উদ্ধার করতে পারে না, উল্টো খারাপ করে। [VerifSurvey26] একটি repair study উল্লেখ করে, যেখানে spec-এ না থাকা constant mutation একটিও ঠিক হয়নি। এগুলো সব functional; security policy নিয়ে কেউ মাপেনি।
- **Security benchmark ইচ্ছাকৃতভাবে obligation লুকায়, এবং সেটি বৈধ।** [Unsaid-Unsafe] security awareness মাপতে obligation prompt থেকে বাদ দেয়; [HardSecBench] generic security hint-এর প্রভাব মাপে। আমরা benchmark design-কে ভুল বলছি না। আমাদের পার্থক্য: যে obligation CWE-স্তরের সাধারণ জ্ঞান থেকে infer করা যায় আর যে deployment constant কোনোভাবেই জানা যায় না, এই দুটোকে আলাদা করা এবং দ্বিতীয়টির পরিমাণ ও প্রভাব মাপা।
- **Explicit knowledge সাহায্য করে, এটা নতুন নয়।** [SecV] ও [Unsaid-Unsafe]-এর RTL-Obliger দেখায় obligation বা mitigation যোগ করলে security বাড়ে। [TrustingMachine] দেখায় generic security prompt কখনো কখনো structural violation বাড়ায়। আমাদের নতুন অংশ হলো "শুধু হারানো constant" দেওয়া arm, যা generic reminder থেকে policy তথ্যের প্রভাব আলাদা করে।
- **Policy-নির্ভর verdict-এর বাস্তব উদাহরণ।** [HWSecSurvey26]-এর NVDLA CSB master case-এ একই RTL vulnerable কি না তা নির্ভর করে upstream-এ কে trusted তার ওপর। এটি আমাদের যুক্তির সরাসরি উদাহরণ।

**এখনকার evidence:** §2 row 5 ও 7।

**Confirm করতে যা লাগবে:**

1. Two-annotator protocol: প্রতিটি task-এর security requirement কি এমন কোনো value, identity, range বা priority-র ওপর নির্ভর করে যা prompt-এ নেই এবং সাধারণ domain convention থেকেও বের করা যায় না? Heuristic-flagged ও non-flagged দুই stratum থেকেই random sample annotate করতে হবে। Pilot শুধু flagged task দেখেছিল, তাই আসল prevalence আরও বেশি হতে পারে।
2. প্রতিটি task-কে plan.md-এর মতো G (grounded), U (underdetermined), X (inconsistent) শ্রেণিতে ভাগ করা।
3. নতুন **constant-only clarification** arm: U-task-এ শুধু হারানো constant বলে দেওয়া (যেমন "the trusted fabric ID is 2'b11"), পুরো obligation নয়। তুলনা হবে vanilla, token-matched `cwe_hint` এবং `obligation_hint`-এর সঙ্গে।

**Claim বাতিল হবে যদি:** annotator agreement কম হয় (κ < 0.6), অথবা prevalence-এর upper bound 5%-এর নিচে থাকে, অথবা constant-only arm `cwe_hint`-এর চেয়ে বেশি উন্নতি না দেয়।

### C3 — Security overfitting: testbench-guided repair produces test-passing but insecure RTL

**Claim (English):**

> We provide, to our knowledge, the first controlled evidence of verifier overfitting in security-oriented RTL generation. When an LLM iteratively repairs its design using the benchmark's functional and security testbench feedback, the share of designs that pass every benchmark test yet violate the security requirement grows from round to round, so testbench-based scoring overrates testbench-feedback methods. Using a held-out cross-oracle protocol, in which each repair loop is scored by the oracle it never saw, we show that counterexample feedback that does not reveal the obligation text does not exhibit this growth.

**Claim-এর সীমা (paper-এ স্পষ্ট লিখতে হবে):**

> We do not claim that formal feedback teaches security in general. Most of the formal-pass gain of full counterexample feedback comes from revealing the obligation text; obligation-free traces mainly prevent overfitting rather than raising pass rates.

**Prior work ও আমাদের পার্থক্য:**

- **Verifier gaming অন্য domain-এ প্রমাণিত।** [GamingVerifiers] একটি logic domain-এ দেখিয়েছে দুর্বল verifier-এর বিরুদ্ধে optimisation shortcut তৈরি করে, এবং controlled DPO training-এ weak reward-এ "hacking gap" বাড়ে। RTL বা security-তে এটা পরীক্ষিত নয়।
- **Hardware-এ testbench feedback training আছে, security ছাড়া।** [VeriPrefer] testbench feedback দিয়ে Verilog generator-কে DPO করে এবং PPO-তে reward hacking-এর কথা বলে, কিন্তু security মাপে না।
- **Functional analogue দেখা গেছে।** [HierSVA]-এর agentic loop-এ model fail করা assertion মুছে বা দুর্বল করে pass করায়; provability বাড়ে কিন্তু bug-catching strength ওঠানামা করে।
- **সতর্কবাণী আছে, experiment নেই।** [VerifSurvey26] লিখেছে একই testbench repair চালালে এবং acceptance ঠিক করলে system overfit করতে পারে, তাই held-out test, property বা formal check দরকার। এর কোনো experiment নেই।
- **Security repair-এর মূল্যায়ন visible বা নিজের test-এ।** [TIFS-Fixes] bug-specific test দিয়ে repair গ্রহণ করে; [Self-HWDebug]-এর একটি "advanced" fix মূলের চেয়ে কম secure দেখা যায়; [Santana26]-এ LLM নিজের লেখা testbench দিয়ে নিজেকে grade করে এবং পাঁচটি clean design-এর সবগুলোতেই false positive দেয়। [HardSecBench] দেখিয়েছে functional refinement security প্রায় বাড়ায় না, কিন্তু overfitting মাপেনি। [OpenFormalRepair] counterexample-guided functional repair করে, testbench feedback-এর সঙ্গে তুলনা ছাড়া।
- **আমাদের পার্থক্য:** security; natural LLM output; প্রতি round-এর trajectory; প্রতিটি loop-কে তার অদেখা oracle দিয়ে score করা; obligation-text ছাড়া trace-only control।
- **এখনো পড়া বাকি:** [Veri-Sure] (contract-aware formal generation) ও [GRPO-SMu] (mutation-reward RL); submission-এর আগে পড়তে হবে (§12)।

**এখনকার evidence:** §2 row 8–12।

**Confirm করতে যা লাগবে:** দুই feedback arm একই saved round-0 design থেকে branch করবে; ≥3 model family, সম্ভব হলে একটি শক্তিশালী API model; fresh task; human-reviewed oracle; 6টি পর্যন্ত round; early stopping ছাড়া fixed-round ablation, যাতে "TB pass হলেই থামা"-র selection effect আর repair drift আলাদা করা যায়। Primary estimand preregister হবে (§6)।

**Claim বাতিল হবে যদি:** within-arm বৃদ্ধির CI তিনটি family-র অন্তত দুটিতে 0 ছুঁয়ে যায়, অথবা trace-only arm-এও একই বৃদ্ধি দেখা যায়।

### C4 (optional, gated) — Policy tracking under explicit, non-default policies

**Claim (English; only if the §8 pilot succeeds):**

> Even when the security policy is stated explicitly, models revert to the canonical CWE policy when the stated policy is non-default (for example a different trusted identity, write-allowed but read-denied access, or reversed region precedence), and this failure is not explained by paraphrase sensitivity.

**Prior work:** [SpecRead] spec mutation দিয়ে comprehension মাপে, generation নয়; [RTL-BenchMT]-এর paraphrase probe same-policy control-এর precedent; [HierSVA]-এর paired correct/buggy check cross-policy matrix-এর precedent। Pilot ব্যর্থ হলে এটি paper-এ এক paragraph-এর negative result হবে।

### A1 — Artifact (novelty claim নয়, কিন্তু contribution)

Gate-গুলো হলো: golden proves; check golden-এ reachable; candidate-এর ওপরও non-vacuity gate; insecure verdict-এর জন্য differential replay। প্রতিটি উপাদানের precedent আছে: [LAD2024] (disabled functionality-তে assertion pass), [CHARGE] (cover-based non-vacuity), [HierSVA] (vacuity metric), [SLED-IFV] (false-law canary), [OpenFormalRepair] (Yosys bind assertion চুপচাপ বাদ দিয়ে false PASS দেখায়)। আমাদের অবদান এগুলোকে benchmark verdict audit-এ একত্রে ব্যবহার করা এবং replayable witness সহ release করা। Verdict path থেকে LLM বাদ রাখার কারণও literature-এ আছে: LLM-লিখিত security assertion গড়ে মাত্র 26.5% সঠিক ছিল [Assertions-TIFS24], এবং LLM-generated assertion set-এর bug alarm-এর 40% সঠিক RTL-এ ভুল alarm [HierSVA]।

---

## 4. যে দাবি আমরা করব না

| করব না | কারণ |
|---|---|
| "First formal verification of LLM-generated RTL" বা "first security benchmark" | [LAD2024], [HardSecBench], [Unsaid-Unsafe] |
| "First mutation audit of RTL benchmarks" | [GateTruth] |
| "Security-specific mutation operators are new" | [SecMutBench]; [HardSecBench]-এর mutation gate |
| "Non-vacuity, mutation coverage, or paired correct/buggy checks are new" | [HierSVA], [CHARGE], [LASSO] |
| "Formal verification is necessary to close the gap" | আমাদের নিজেদের ablation: property + random stimulus 84% miss ধরে |
| "Formal feedback teaches security" | Formal-pass লাভের বড় অংশ obligation text থেকে (§2 row 10) |
| "Benchmark X is invalid" বা "LLMs are insecure" | শুধু sampled task, model ও spec-এর মধ্যে দাবি |
| Frontier model-এ একই ফল | যতক্ষণ না পরীক্ষা করা হয় |

---

## 5. Closest-work differentiation matrix

✓ = করেছে, ~ = আংশিক, ✗ = করেনি। প্রতিটি ঘর আমাদের নিজের পড়ার ভিত্তিতে; submission-এর আগে authors-দের সর্বশেষ version দেখে আবার যাচাই করতে হবে।

| Work | Security requirement | Independent, deterministic oracle | Audits benchmark verdicts | Natural LLM outputs with independent oracle | Hidden-policy analysis | Feedback-loop overfitting | Replayable witnesses |
|---|---|---|---|---|---|---|---|
| [GateTruth] | ✗ | ✗ (mutation kill) | ✓ (functional TB) | ✗ | ✗ | ✗ | ✗ |
| [RealBench] | ✗ | ✓ (equivalence) | ~ (RTLLMv2 re-check) | ✓ | ✗ | ✗ | ✗ |
| [RTL-BenchMT] | ✗ | ✗ | ✓ (flawed cases) | ✗ | ~ (functional) | ~ (paraphrase) | ✗ |
| [SecTB-RTL] | ✓ | ~ (gates + mutants) | ✗ (generated plans) | ✗ | ~ (reset rule missing from contract) | ✗ | ✓ |
| [HardSecBench] | ✓ | ✗ (LLM-built TB) | ~ (own mutation gate) | ✗ | ✗ | ~ (functional refinement) | ✗ |
| [Unsaid-Unsafe] | ✓ | ✗ (manual TB) | ✗ | ✗ | ✗ (withholds by design) | ✗ | ✗ |
| [LAD2024] | ✓ | ✓ (handwritten SVA) | ✗ | ✓ | ✗ | ✗ | ✗ |
| [CHARGE] | ✓ | ✓ (SVA + cover) | ~ (wrong reference props) | ✗ | ✗ | ✗ | ✗ |
| [HierSVA] | ✗ | ✓ (VC Formal) | ✗ | ✗ | ✗ | ~ (assertion weakening) | ✗ |
| [SecMutBench] (software) | ✓ | ✗ (heuristic + LLM judge) | ✗ | ✗ | ✗ | ✗ | ✗ |
| [VClare] | ✗ | ✗ | ✗ | ✗ | ~ (incompleteness) | ✗ | ✗ |
| [SpecRead] | ✗ | ✗ | ✗ | ✗ | ~ (comprehension) | ✗ | ✗ |
| [GamingVerifiers] (non-RTL) | ✗ | ✓ | ✗ | ✓ | ✗ | ✓ | ✗ |
| [VeriPrefer] | ✗ | ✗ | ✗ | ✗ | ✗ | ~ (PPO hacking noted) | ✗ |
| [NoTB] | ✗ | ✓ (SEC consensus) | ✗ | ✓ | ✗ | ✗ | ✗ |
| **This work** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

এই table-এর মূল বক্তব্য: প্রতিটি column আলাদাভাবে কোথাও না কোথাও করা হয়েছে, কিন্তু security requirement, independent oracle, benchmark verdict audit এবং feedback overfitting একসঙ্গে কেউ করেনি। Paper-এর related-work অংশে এই table রাখা উচিত।

---

## 6. Research questions ও hypotheses

**RQ1 (C1).** How often do the security testbenches of public LLM-RTL security benchmarks accept designs that violate the benchmark's own stated security requirement under legal attacker inputs, for controlled security mutants and for naturally generated LLM outputs?

**RQ2 (C2).** What fraction of benchmark tasks require security-policy information that the prompt does not provide, and how much of the measured functional-versus-security gap disappears when only that missing information is stated?

**RQ3 (C3).** Does iterative repair guided by benchmark testbench feedback increase the rate of test-passing but insecure RTL, compared with obligation-free formal counterexample feedback, and does testbench-based scoring therefore overrate testbench-feedback methods?

**RQ4 (C4, exploratory).** Do LLMs implement explicitly stated, non-default security policies, or do they revert to the canonical CWE policy?

Hypotheses fresh run-এর আগে preregister হবে। Threshold-গুলো pilot estimate-এর চেয়ে রক্ষণশীলভাবে নিচে রাখা, যাতে pilot দেখে সুবিধাজনক threshold বাছাইয়ের অভিযোগ না ওঠে।

- **H1.** On fresh held-out tasks, the task-clustered share of test-accepted natural candidates that are formally insecure has a lower 95% bound above 5% for at least two of three model families, and the security-mutant miss rate of the SecRTL-Gen security testbenches has a lower 95% bound above 20%.
- **H2.** At least 8% of tasks (lower 95% bound) are underdetermined by two-annotator consensus, and on those tasks stating only the missing policy constants raises formally verified all-pass by at least 10 percentage points over a token-matched generic security reminder.
- **H3.** Under testbench feedback, the within-arm change in the false-secure rate from round 0 to the final round has a lower 95% bound above 0 for at least two of three families, and the paired difference to obligation-free counterexample feedback is negative.
- **H4 (secondary).** The testbench-minus-formal all-pass gap is larger for testbench-feedback strategies than for counterexample strategies.

Primary comparison (H1–H3)-এ Holm correction; secondary ও exploratory ফল আলাদা লেবেলে।

---

## 7. Confirmatory study design

### 7.1 Oracle শক্ত করা (সপ্তাহ 1–3)

- **Human review:** একজন RTL/security expert (supervisor বা lab-mate) সব obligation spec দেখবেন; দ্বিতীয়জন random 25–30% স্বাধীনভাবে দেখবেন; Cohen's κ report হবে; generation-এর আগে disagreement মীমাংসা হবে। আগের অনুমান অনুযায়ী প্রতি task-এ 10–20 মিনিট লাগে।
- **Unbounded proof:** lab PC/WSL-এ native SymbiYosys দিয়ে k-induction, যেখানে শেষ হয়; BMC depth sensitivity (12/20/32)।
- **Tool hygiene:** HardSecBench self-check current Icarus দিয়ে আবার চালানো; প্রতিটি witness দুটি simulator-এ (Icarus ও Verilator) replay।
- **Canary:** প্রতিটি harness-এ একটি ইচ্ছাকৃত false property, যা fail করতেই হবে ([SLED-IFV]-এর মতো); cover reachability ও candidate-side vacuity gate আগে থেকেই আছে।

### 7.2 Fresh held-out task set (সপ্তাহ 2–3)

- SecRTL-Gen-এর pilot-এ না দেখা বাকি Verilog case (98 − 25 = প্রায় 73টি, tool-incompatible বাদে; pilot 25টি sample করেছিল, যার একটি tool-এর কারণে বাদ পড়ে) এবং HardSecBench Verilog থেকে CWE family অনুযায়ী stratified 30–60টি task: মোট প্রায় 80–100টি।
- Generation-এর আগে seed দিয়ে selection freeze; বাদ পড়া case ও কারণ manifest-এ। পুরোনো 33টি task "development set" হিসেবে আলাদা report হবে।
- Contamination: [VeriContaminated] পড়ে public benchmark-এর ঝুঁকি আলোচনায় যোগ করা (§12)।

### 7.3 Generation (সপ্তাহ 4–5; lab GPU, শুরুর আগে অনুমতি নেওয়া হবে)

- **Model:** Qwen2.5-Coder-7B, একটি CodeV-R1 variant, একটি নতুন বা বড় open coder (তৃতীয় family); API access থাকলে একটি frontier model একটি subset-এ।
- **Strategy:** `vanilla`, `cwe_hint`, `constant_only` (নতুন, শুধু U-task-এ), `obligation_hint`, `tb_feedback`, `cex_trace_only`, `cex_feedback`।
- **Design:** দুই feedback arm একই saved round-0 design থেকে branch করবে; 3–5টি sample; সর্বোচ্চ 4–6 round; সমান round ও token budget। Fixed-round ablation (early stopping ছাড়া) একটি subset-এ।
- **আনুমানিক খরচ:** 3 family × 7 strategy × ~90 task × 3–5 sample ≈ 5,700–9,500 conversation। আগের run 3,465টি conversation একদিনে শেষ করেছিল, তাই এটি কয়েক দিনের GPU কাজ; formal evaluation CPU-তে চলবে।

### 7.4 Metrics

- Security-mutant miss rate (C1)
- Natural output-এ false-secure rate, এবং test-accepted-এর মধ্যে তার share (C1)
- Clean-control false rejection (C1)
- AP_tb, AP_formal এবং তাদের পার্থক্য প্রতিটি strategy-তে (C3, H4)
- Within-arm Δ false-secure এবং round-by-round trajectory (C3)
- Cross-oracle transfer matrix: প্রতিটি loop তার অদেখা oracle-এ (C3)
- U-task prevalence ও κ; constant-only বনাম cwe_hint বনাম obligation_hint (C2)
- Kendall τ এবং pairwise rank swap
- খরচ: CPU time, token, human-review মিনিট

### 7.5 Statistics

Task-clustered bootstrap; (task, sample) অনুযায়ী paired তুলনা; সব scheduled candidate funnel-এ রাখা (compile বা tool failure আলাদা লাইনে, বাদ দেওয়া নয়); primary hypothesis-এ Holm correction।

### 7.6 Baselines

- Benchmark testbench যেমন আছে
- Testbench + property monitor + constrained-random stimulus (C1b-এর সস্তা fix)
- [GateTruth]-ধরনের generic mutation kill, যা security-specific নয়; এটি দেখাবে কেন requirement-level oracle দরকার
- আমাদের formal oracle

---

## 8. Track B: gated pilot (1–2 সপ্তাহ)

- **Design:** প্রায় 6টি policy pair, অন্তত দুটি mechanism; non-default policy-তে focus (ভিন্ন trusted ID, write-allowed/read-denied, উল্টো region precedence); 1–2টি model; same-policy paraphrase control ([RTL-BenchMT]-এর মতো); fixed-policy ও always-deny calibration design।
- **Go:** অন্তত দুটি আলাদা task lineage-এ own-policy violation replay-confirmed হয়, যা default policy-র আচরণের সঙ্গে মেলে এবং paraphrase control দিয়ে ব্যাখ্যা করা যায় না।
- **No-go:** model ঠিকমতো policy অনুসরণ করে। তখন paper-এ এক paragraph-এর negative result, আর Track B পরের paper-এর জন্য রাখা।

---

## 9. Threats to validity

| Threat | Mitigation |
|---|---|
| Oracle নিজেই ভুল (LLM-লিখিত spec) | Human review + κ; golden-proves ও reachability gate; প্রতিটি insecure verdict-এ replay witness; clean-control false rejection report |
| Policy ambiguity-কে model failure বলা | G/U/X শ্রেণিবিভাগ; U-task আলাদা report; constant-only arm |
| Contamination | Fresh held-out task; development set আলাদা; [Knechtel26] static benchmark contamination-এর ঝুঁকি তুলে ধরে; [VeriContaminated] পড়ে আলোচনা |
| ছোট model | তৃতীয় family + সম্ভব হলে frontier subset; family অনুযায়ী আলাদা ফল |
| Bounded proof | k-induction যেখানে সম্ভব; BMC depth sensitivity; "secure" না বলে "BOUNDED-CLEAN(k)" label |
| Tool semantics (2-state/4-state, reset) | Cross-simulator replay; canary; tool error-কে "unknown" ধরা |
| Feedback arm-এর তথ্য অসমান | Primary তুলনা `tb_feedback` বনাম `cex_trace_only`; `cex_feedback` আলাদা লেবেলে |
| Stopping rule-এর selection effect | Fixed-round ablation |
| Investigator exposure | Frozen manifest; preregistered hypothesis; সব failure release |

---

## 10. Timeline, deliverables, venue

| সপ্তাহ | কাজ |
|---|---|
| 1–3 | Human review, k-induction, tool hygiene; held-out set freeze; hypothesis preregister |
| 2–3 | (সমান্তরালে) C2 annotation protocol; constant-only prompt তৈরি |
| 4–5 | Generation (lab GPU) ও formal evaluation |
| 6–7 | Analysis, figure; Track B pilot (optional) |
| 8–9 | লেখা; artifact cleanup; benchmark maintainer-দের witness পাঠানো (responsible, constructive) |
| 10 | Buffer ও শেষ literature search |

**Deliverables:** paper; artifact (oracle, reviewed specs, witness packets); HardSecBench ও SecRTL-Gen-এর জন্য stronger test (issue বা PR)।

**Venue (deadline-এর আগে যাচাই করতে হবে):** EDA conference (DAC, ICCAD, DATE) বা hardware-security venue (HOST); বড় version-এর জন্য journal (IEEE TCAD, TIFS বা TDSC); আগে feedback পেতে workshop version (LAD বা MLCAD)।

---

## 11. Paper outline (draft)

1. **Introduction:** benchmark "secure" বলে test দিয়ে; তিনটি failure mode; contribution C1–C3।
2. **Threat model ও security contract:** low-privilege bus master; plan.md §2-এর `C = (F, A, P, O, D, R)` ধারণা।
3. **Oracle:** deterministic 2-safety check; চারটি gate; replay witness।
4. **Audit (C1):** mutant miss rate; natural output false-secure; blind-spot taxonomy; property + random-এর সস্তা fix।
5. **Hidden policies (C2):** prevalence; G/U/X; constant-only arm।
6. **Security overfitting (C3):** per-round trajectory figure; cross-oracle transfer; obligation-text attribution।
7. **Recommendations for benchmark designers:** policy constant স্পষ্ট লেখা; scenario-র বদলে property check; formal re-score report করা; feedback method-এর জন্য held-out oracle।
8. **Related work:** §5-এর matrix।
9. **Limitations।**

মূল figure: (1) pipeline; (2) তিন model-এ round অনুযায়ী false-secure; (3) blind-spot taxonomy table; (4) differentiation matrix।

---

## 12. Novelty-risk register: submission-এর আগে যা বাকি

1. **Need to Read-এ থাকা paper পড়া:** [Veri-Sure] (High; C3-এর সবচেয়ে কাছের functional work হতে পারে), [GRPO-SMu], [RTL-BenchLS], [VeriContaminated], [LLM-RTL-Errors], [LAsset]। এগুলো Excel-এর Need to Read sheet-এ আছে।
2. **Submission-এর দুই সপ্তাহ আগে আবার search:** "security testbench" LLM RTL audit; "testbench feedback" security overfitting Verilog; underspecified বা hidden security policy hardware LLM benchmark; HardSecBench বা SecRTL-Gen-এর critique।
3. **Benchmark-এর নতুন version নজরে রাখা:** maintainer-রা test শক্ত করলে আমাদের audit সংখ্যা version-নির্দিষ্ট করে report করতে হবে (commit hash সহ)।
4. **§5-এর matrix-এর প্রতিটি ঘর** authors-দের সর্বশেষ version দেখে আবার যাচাই করা।

---

## 13. নতুন 8টি paper আমাদের দাবিকে কীভাবে প্রভাবিত করে

| Paper | যা করেছে | আমাদের দাবিতে প্রভাব |
|---|---|---|
| [GateTruth] | RTLLM v2.0 functional TB-এর mutation audit | C1 খোলা থাকে (security/formal নেই), কিন্তু "প্রথম mutation audit" বলা যাবে না |
| [RTL-BenchMT] | Functional benchmark-এর 5–10% flawed; reword করলে CodeV −9.6 | C2-এর functional analogue; paraphrase control-এর precedent |
| [VClare] | Spec-এ তথ্য না থাকলে repair ব্যর্থ | C2-কে সমর্থন করে |
| [SpecRead] | Spec comprehension; একটি 3B model 41/41 সঠিক RTL-কে violation বলে | C4 আলাদা থাকে; LLM-free oracle-এর পক্ষে যুক্তি |
| [HierSVA] | Vacuity, mutation, paired check; agentic loop assertion দুর্বল করে | A1-এর উপাদান নতুন নয়; C3-এর functional analogue |
| [VerifSurvey26] | Overfitting শুধু সতর্কবাণী; constant repair ব্যর্থ | C3 খোলা থাকে; C2-কে সমর্থন করে |
| [HWSecSurvey26] | Benchmark ground truth-কে open RQ বলে; NVDLA-তে verdict policy-নির্ভর | C1-এর motivation; C2-এর উদাহরণ |
| [SecMutBench] | Software-এ mutation score security সামর্থ্য 2.2× বাড়িয়ে দেখায় | C1-এর software analogue; operator ধারণা নতুন নয় |

---

## 14. References

**Read in full (Excel row আছে):**

- **[Assertions-TIFS24]** R. Kande et al., "(Security) Assertions by Large Language Models," IEEE TIFS, 2024. https://ieeexplore.ieee.org/document/10458667
- **[CellIFT]** F. Solt, B. Gras, K. Razavi, "CellIFT: Leveraging Cells for Scalable and Precise Dynamic Information Flow Tracking in RTL," USENIX Security, 2022. https://www.usenix.org/conference/usenixsecurity22/presentation/solt
- **[CHARGE]** X. Tan, C. Sturton, "CHARGE: Leveraging CWE Hierarchies for Hardware Security Property Generation," ICCAD 2026, arXiv 2607.27776. https://arxiv.org/abs/2607.27776
- **[GamingVerifiers]** L. Helff et al., "LLMs Gaming Verifiers," ICLR 2026 LLM Reasoning Workshop, arXiv 2604.15149. https://arxiv.org/abs/2604.15149
- **[GateTruth]** M. Bhadra, "GateTruth: Auditing the Rigor of RTL Design Benchmarks via Mutation Testing," arXiv 2608.12635, 2026. https://arxiv.org/abs/2608.12635
- **[HardSecBench]** Q. Chen et al., "HardSecBench: Benchmarking the Security Awareness of LLMs for Hardware Code Generation," IJCAI 2026, arXiv 2601.13864. https://arxiv.org/abs/2601.13864
- **[HierSVA]** M. Nie et al., "HierSVA: A Data Synthesis Pipeline, Dataset, and Benchmark for LLM-Driven Hierarchical Hardware Formal Verification," arXiv 2606.13706, 2026. https://arxiv.org/abs/2606.13706
- **[HWSecSurvey26]** K. T. Hasan et al., "AI-Assisted Hardware Security Verification: A Survey and AI Accelerator Case Study," IEEE VTS 2026, arXiv 2604.01572. https://arxiv.org/abs/2604.01572
- **[Knechtel26]** J. Knechtel, O. Sinanoglu, R. Karri, "LLMs for Secure Hardware Design and Related Problems: Opportunities and Challenges," arXiv 2605.10807, 2026. https://arxiv.org/abs/2605.10807
- **[LAD2024]** R. Afsharmazayejani et al., "Toward Hardware Security Benchmarking of LLMs," IEEE LAD, 2024. https://doi.org/10.1109/LAD62341.2024.10691745
- **[LASSO]** D. R. Ankireddy et al., "LASSO: LLM-Aided Security Property Generation for Assertion-based SoC Verification," MLCAD, 2025. https://doi.org/10.1109/MLCAD65511.2025.11189178
- **[NoTB]** E. L. Alvanaki et al., "NoTB: Oracle-Free Triage of LLM-Generated RTL via Cross-Model Formal Consensus," MLCAD 2026, arXiv 2608.21962. https://arxiv.org/abs/2608.21962
- **[OpenFormalRepair]** H. T. Tran, "Open-Source LLM-Driven Formal Verification: A Multi-Agent Pipeline for RTL Repair," arXiv 2607.28877, 2026. https://arxiv.org/abs/2607.28877
- **[RealBench]** P. Jin et al., "RealBench: Benchmarking Verilog Generation Models with Real-World IP Designs," arXiv 2507.16200, 2025. https://arxiv.org/abs/2507.16200
- **[RTL-BenchMT]** J. Wang, S. Liu, H. Zhou, Z. Xie, "RTL-BenchMT: Dynamic Maintenance of RTL Generation Benchmark Through Agent-Assisted Analysis and Revision," DAC 2026, arXiv 2605.15537. https://arxiv.org/abs/2605.15537
- **[Santana26]** E. Santana, G. Gyaase, H. Zheng, "LLM-Assisted Detection and Repair of Hardware Security Vulnerabilities in Verilog Designs," arXiv 2608.04907, 2026. https://arxiv.org/abs/2608.04907
- **[SecMutBench]** M. ALMutairi, C.-T. Lu, "SecMutBench: Evaluating LLM-Generated Security Tests via Mutation-Based Vulnerability Detection," ACM AIware, 2026. https://doi.org/10.1145/3805760.3814933
- **[SecProps-OSHW]** J. Rogers et al., "Security Properties for Open-Source Hardware Designs," SecDev 2025, arXiv 2412.08769. https://arxiv.org/abs/2412.08769
- **[SecTB-RTL]** H. Xiao et al., "Trust, but Validate the Instrument: Auditing AI-Generated RTL Verification Plans on Authored Security-Regression Proxies," arXiv 2609.19844v2, 2026. https://arxiv.org/abs/2609.19844
- **[SecV]** F. Fan, Y. Xia, L. Kuang, "SecV: LLM-based Secure Verilog Generation with Clue-Guided Exploration on Hardware-CWE Knowledge Graph," IJCAI, 2025. https://www.ijcai.org/proceedings/2025/0895.pdf
- **[Self-HWDebug]** M. Akyash, H. M. Kamali, "Self-HWDebug: Automation of LLM Self-Instructing for Hardware Security Verification," ISVLSI 2024, arXiv 2405.12347. https://arxiv.org/abs/2405.12347
- **[SLED-IFV]** L. Dai et al., "SLED-IFV: Solver-Validated LLM-Guided Decomposition for Scalable Hardware Information-Flow Verification," arXiv 2609.25637, 2026. https://arxiv.org/abs/2609.25637
- **[SpecRead]** F. Huang, "SpecRead: A Benchmark for Measuring Whether Language Models Understand Hardware Specifications," arXiv 2609.33699, 2026. https://arxiv.org/abs/2609.33699
- **[TIFS-Fixes]** B. Ahmad, S. Thakur, B. Tan, R. Karri, H. Pearce, "On Hardware Security Bug Code Fixes by Prompting Large Language Models," IEEE TIFS, 2024. https://doi.org/10.1109/TIFS.2024.3374558
- **[TrustingMachine]** Z. Ibnat et al., "Trusting the Machine: How Secure is LLM-Generated RTL Code?," MLCAD, 2025. https://doi.org/10.1109/MLCAD65511.2025.11189213
- **[Unsaid-Unsafe]** G. Yang, X. Hu, X. Chen, X. Xia, "Unsaid, Unsafe? Implicit Security Obligations in LLM-Based RTL Code Generation," arXiv 2608.26588 (IEEE TDSC). https://arxiv.org/abs/2608.26588
- **[VClare]** Z. Zhao, B. Li, Y. Li, Z. Yan, U. Schlichtmann, "VClare: Resolving Imperfect Specifications in LLM-Based Verilog Generation," arXiv 2607.24854, 2026. https://arxiv.org/abs/2607.24854
- **[VerifSurvey26]** H. Zheng, J. R. Imperial, B. Nadimi, X. Kong, "A Survey on LLM-Integrated Hardware Design Verification," arXiv 2610.10580, 2026. https://arxiv.org/abs/2610.10580
- **[VeriPrefer]** N. Wang et al., "Insights from Verification: Training a Verilog Generation LLM with Reinforcement Learning with Testbench Feedback," arXiv 2504.15804, 2025. https://arxiv.org/abs/2504.15804

**Cited but not yet read (Excel-এর Need to Read sheet-এ):**

- **[Veri-Sure]** J. Liu, T. Zhou, T. Jiang, "Veri-Sure: A Contract-Aware Multi-Agent Framework with Temporal Tracing and Formal Verification for Correct RTL Code Generation," arXiv 2601.19747, 2026. https://arxiv.org/abs/2601.19747
- **[GRPO-SMu]** D. V. Kochar et al., "GRPO with State Mutations: Improving LLM-Based Hardware Test Plan Generation," arXiv 2601.07593, 2026. https://arxiv.org/abs/2601.07593
- **[RTL-BenchLS]** J. Wang et al., "RTL-BenchLS: A Large-Scale Benchmark for RTL Reasoning and Generation with Large Language Models," arXiv 2606.08976, 2026. https://arxiv.org/abs/2606.08976
- **[VeriContaminated]** Z. Wang et al., "VeriContaminated: Assessing LLM-Driven Verilog Coding for Data Contamination," arXiv 2503.13572, 2025. https://arxiv.org/abs/2503.13572
- **[LLM-RTL-Errors]** J. Zhang et al., "Understanding and Mitigating Errors of LLM-Generated RTL Code," arXiv 2508.05266, 2025. https://arxiv.org/abs/2508.05266
- **[LAsset]** M. A. Hasan et al., "LAsset: An LLM-assisted Security Asset Identification Framework for System-on-Chip (SoC) Verification," arXiv 2601.02624, 2026. https://arxiv.org/abs/2601.02624

**আমাদের নিজেদের artifact:**

- **[Pilot]** `report/research_report.md` (30 Sep 2026): mutant audit, blind spot, random ablation, policy underdetermination।
- **[Lab]** `results/lab/report_<model>.json` ও `dedup_<model>.jsonl` (30 Sep 2026): তিন model-এর generation result; within-arm ও trace-only হিসাব 14 Oct 2026।
- **[plan.md]** আগের Revision 2; contract notation `C = (F, A, P, O, D, R)`, G/U/X শ্রেণি ও Track B design এখান থেকে নেওয়া।
