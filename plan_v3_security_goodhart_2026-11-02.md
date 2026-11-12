# Security Goodhart in LLM-Guided RTL: When Optimizing Against Security Tests Produces Insecure Hardware

> **README.md · Research plan v3 · 2 November 2026**
>
> **ভাষা:** ব্যাখ্যা বাংলায়, technical term English-এ। Title, claim, research question ও hypothesis English-এ, যাতে paper-এ সরাসরি ব্যবহার করা যায়।
>
> **ভিত্তি:** `Literature Review/Literature_Summary.xlsx`-এর 41টি full-text paper; 2 November 2026-এর web novelty search (§4); `report/research_report.md`-এর pilot; `results/lab/`-এর তিনটি model-এর generation result।
>
> **আগের plan-এর সঙ্গে সম্পর্ক:** `plan.md` (Rev. 2) ও `plan_updated.md` (14 Oct) ইতিহাস হিসেবে রাখা আছে। এই README এখনকার মূল plan। `plan_updated.md`-এর C1–C3 এখানে Phase 1–2 হয়েছে। নতুন যোগ হয়েছে "Security Goodhart" framing, held-out property split (formal feedback-ও overfit করে কি না), training-time RL arm এবং gameability probe।
>
> **সতর্কতা:** এটি plan, প্রকাশিত result নয়। §11-এর সংখ্যাগুলো development task-এ, এখনো human-review না হওয়া spec দিয়ে মাপা preliminary evidence। Novelty-র কোনো guarantee নেই। প্রতিটি claim "to our knowledge" এবং §4-এর search-এর সীমার মধ্যে।

---

## 0. এক নজরে

**সমস্যা।** LLM দিয়ে "secure" RTL বানানোর প্রায় সব পদ্ধতি একটি **proxy security oracle**-এর বিরুদ্ধে optimize করে: benchmark-এর security testbench, LLM judge, বা model-এর নিজের লেখা test। Prompt বাছাই, repair loop, best-of-n selection, RL training, সবখানেই এটা হয়। কিন্তু proxy যদি unsound হয়, তাহলে optimization যত বাড়ে, proxy-র blind spot তত বেশি "test pass করে কিন্তু insecure" design-এ রূপ নেয়। এটি Goodhart's law-এর security রূপ।

**মূল thesis (English):**

> Security in LLM-guided RTL design is currently measured and optimized with proxy oracles that are unsound. We show that optimization pressure, whether from repair loops or from reinforcement learning, converts the proxies' blind spots into shipped insecure hardware, a *security Goodhart gap*. We show that the gap is predictable from where the proxy is blind, and that it is closed only when the signal a model is optimized against and the signal used to certify it come from disjoint, mechanically validated oracle families.

**পাঁচটি contribution (N1–N5):**

| # | Contribution | ধরন | অবস্থা |
|---|---|---|---|
| N1 | **Security-verdict audit + gameability:** public LLM-RTL security benchmark-এর testbench কত insecure design accept করে, এবং একজন optimizer চাইলে কত সহজে তা exploit করতে পারে | Measurement | Pilot evidence আছে; confirm করতে হবে |
| N2 | **Hidden security policy:** কত task-এ এমন policy constant লাগে যা prompt-এ নেই; machine-readable *policy card* দিয়ে তা আলাদা করা | Measurement + benchmark fix | Pilot evidence আছে |
| N3 | **Security Goodhart under optimization pressure:** repair round ও RL step বাড়ার সঙ্গে test-pass কিন্তু insecure design-এর share বাড়ে কি না | Core empirical finding | Inference-time evidence আছে; training-time নতুন |
| N4 | **Held-out property split ও Oracle-Separated Security Optimization (OSSO):** formal feedback-ও কি নিজের property set-এ overfit করে? Feedback আর certification আলাদা oracle family থেকে নিলে gap বন্ধ হয় কি না | Method + সবচেয়ে নতুন প্রশ্ন | নতুন |
| N5 | **Artifact:** gated 2-safety oracle (`secpipe`), human-reviewed spec, replayable witness, policy card, শক্ত করা test | Artifact | Pipeline তৈরি; review বাকি |

**`plan_updated.md`-এর তুলনায় নতুন কী:**

1. তিনটি আলাদা finding-কে একটি measurable ধারণায় বাঁধা হয়েছে: Security Goodhart Gap (SGG), যা optimization pressure-এর axis ধরে মাপা হয় (§1.2)।
2. **Held-out property split (P_A / P_B):** এ পর্যন্ত আমরা ধরে নিয়েছিলাম formal feedback overfit করে না। এখন সেটি পরীক্ষা করা হবে (RQ4)। ফল যা-ই হোক, এটি informative।
3. **Training-time arm:** testbench reward বনাম mechanically validated security reward দিয়ে ছোট controlled RL (GRPO/LoRA)। এটি gated; lab GPU লাগবে এবং চালানোর আগে অনুমতি নেওয়া হবে।
4. **Gameability probe:** blind spot আছে কি না শুধু তা নয়; একজন optimizer কত সহজে সেটি খুঁজে পায় তা-ও মাপা।
5. **Novelty check হালনাগাদ:** 2 Nov 2026-এর search-এ 11টি নতুন closest-work candidate পাওয়া গেছে। Need to Read-এর সব 17টি item 4 Nov 2026-এ full text পড়ে Excel-এর Read Papers-এ যোগ হয়েছে (মোট 58টি); novelty-র রায় বদলায়নি (§4)।

---

## 1. সমস্যা, ধারণা ও সংজ্ঞা

### 1.1 কেন এটি security সমস্যা

একজন hardware engineer LLM-কে একটি bus-accessible register block বা access-control unit লিখতে বলেন। Design functional test পাস করে। Benchmark-এর security testbench-ও পাস করে। Engineer ধরে নেন design secure। কিন্তু testbench হয়তো শুধু একটি address probe করে, অথবা দুটি qualifier (`policy_en`, `hw_lock`) একসঙ্গে toggle করে। ফলে যে design একটি নির্দিষ্ট combination-এ lock bypass হতে দেয়, তা ধরা পড়ে না (pilot-এ দেখা blind spot, §11)। এখন যদি একটি repair loop বা RL training এই testbench-কেই "সত্য" ধরে বারবার optimize করে, তবে model ঠিক সেই design-গুলোর দিকে যায় যা test-এর চোখ এড়িয়ে যায়।

Software-এ এর analogue সুপরিচিত: automated program repair-এর patch visible test পাস করে, কিন্তু hidden test-এ fail করে ([Smith15], [Ahmed25])। Verifier gaming-এর controlled প্রমাণও আছে, কিন্তু logic domain-এ ([GamingVerifiers])। Hardware security-তে এটি মাপা হয়নি। এখানে ক্ষতির মাত্রাও আলাদা: silicon-এ পৌঁছানো security bug সহজে patch করা যায় না।

### 1.2 সংজ্ঞা

- **Design candidate** x: LLM-এর লেখা RTL।
- **F(x):** benchmark-এর functional test পাস।
- **Proxy oracle O_p:** যার বিরুদ্ধে optimize করা হয় (benchmark security TB, LLM judge, P_A property set ইত্যাদি)।
- **Held-out oracle O_h:** যা optimizer কখনো দেখেনি এবং যা mechanically validated (formal 2-safety property-র P_B অংশ, information-flow taint, k-induction proof)।
- **Optimization pressure t:** repair round সংখ্যা, RL step, বা feedback-এর পরিমাণ।

**Security Goodhart Gap (English definition):**

> SGG_t(π; O_p, O_h) = Pr[ O_h(x) = insecure | F(x) = pass ∧ O_p(x) = accept ], with x drawn from policy π after t units of optimization pressure against O_p.
>
> A *security Goodhart effect* is present when SGG_T − SGG_0 > 0 with a task-clustered 95% CI above 0.

সঙ্গে আমরা absolute **false-secure rate** FS_t = Pr[F ∧ O_p accept ∧ O_h insecure] রিপোর্ট করব, কারণ conditional share একা বিভ্রান্তিকর হতে পারে: যে model কম design pass করায়, তার share কম দেখাতে পারে।

**সতর্কতা:** task-ভিত্তিক best-of-k selection curve আমাদের metric থেকে বাদ। Accepted design থেকে uniformly বাছাই করলে প্রতিটি task-এ curve গঠনগতভাবেই flat হয়, তাই এটি কোনো তথ্য দেয় না (30 Sep-এর বিশ্লেষণে ধরা পড়েছে)। Optimization pressure মাপা হবে round ও RL step দিয়ে।

### 1.3 "Oracle family" কী

দুটি oracle-কে আমরা **আলাদা family** বলব যদি তারা (ক) আলাদা specification source থেকে আসে (আলাদা author বা আলাদা obligation subset) এবং (খ) আলাদা evidence mechanism ব্যবহার করে (scenario test, universally quantified property, taint tracking)। যেমন benchmark TB ও আমাদের formal oracle আলাদা family। কিন্তু একই property formal এবং random simulation দুই engine-এ চালালে সেগুলো একই specification family।

---

## 2. Literature review: 41টি paper থেকে যা জানি

Excel-এর **Read Papers** sheet-এর নতুন column *"Relevance to README plan"*-এ প্রথম 41টি paper-কে High (13), Medium (15), Low (8) বা Not relevant (5) দেওয়া হয়েছে। নিচে theme অনুযায়ী সারাংশ। 4 Nov 2026-এ full text পড়ে যোগ হওয়া 17টি item (rows 42-58: High 6, Medium 8, Low 3) §4-এ আলোচিত; মোট 58টির হিসাব: High 19, Medium 23, Low 11, Not relevant 5।

### 2.1 Theme অনুযায়ী মানচিত্র

| Theme | Paper (Excel #) | যা প্রতিষ্ঠিত | যা খোলা থাকে |
|---|---|---|---|
| **A. Secure-generation benchmark** | HardSecBench (#3), Unsaid-Unsafe/SecRTL-Gen (#15), LAD2024 (#31), TrustingMachine (#32) | Functional pass অনেক বেশি (73–97%), security pass কম (14–46%)। Security intent লুকালে model ব্যর্থ হয় | Verdict নিজেই কতটা ঠিক? #3 ও #15-এর security test LLM-লিখিত বা manual simulation; independent oracle দিয়ে যাচাই হয়নি |
| **B. Secure-generation method** | SecV (#10), SecFSM (#25), RTL-Obliger (#15-এর অংশ) | Knowledge graph বা obligation যোগ করলে testbench-মাপা security বাড়ে | এই লাভ কি সত্যিকারের security, নাকি testbench-এর blind spot? Held-out oracle দিয়ে কেউ re-score করেনি |
| **C. Benchmark/instrument audit (functional)** | GateTruth (#34), RTL-BenchMT (#35), RealBench (#21), SecTB-RTL (#18), NoTB (#17) | Functional testbench দুর্বল (RTLLM v2 median kill 74%); test-pass করা output-এর 44.2% formal check-এ fail; 5–10% task ত্রুটিপূর্ণ | Security benchmark-এ একই audit হয়নি; false acceptance বনাম false rejection আলাদা করা হয়নি |
| **D. Security property ও formal oracle** | Assertions-TIFS (#1), LASSO (#5), CHARGE (#19), SecProps-OSHW (#26), SLED-IFV (#24), CellIFT (#30), HierSVA (#38), LASP (#4) | LLM-লিখিত assertion গড়ে মাত্র 26.5% সঠিক; property set বদলালে bug-finding result বদলায় (#26); LLM-কে trusted base-এর বাইরে রেখে solver দিয়ে যাচাই সম্ভব (#24) | Property set-এর অসম্পূর্ণতা optimization-এ কী করে, তা কেউ মাপেনি (আমাদের RQ4) |
| **E. Feedback, repair ও RL** | VeriPrefer (#23), OpenFormalRepair (#22), TIFS-Fixes (#33), Self-HWDebug (#11), Santana26 (#7), GamingVerifiers (#28) | Testbench-feedback DPO functional pass বাড়ায়; PPO-তে reward hacking দেখা গেছে; LLM নিজের TB দিয়ে নিজেকে grade করলে 5/5 clean design-এ false positive; weak verifier-এর বিরুদ্ধে RLVR shortcut শেখে | Security-তে overfitting-এর controlled মাপ নেই; formal feedback নিজেও overfit করে কি না জানা নেই |
| **F. Specification গুণমান** | VClare (#36), SpecRead (#37), RTL-BenchMT (#35) | Spec-এ তথ্য না থাকলে repair তা উদ্ধার করতে পারে না; model spec পড়তে ভুল করে | Security policy constant-এর অনুপস্থিতি মাপা হয়নি (আমাদের N2) |
| **G. Software analogue** | SecMutBench (#41) | Software-এ ordinary mutation score security test-এর সামর্থ্য গড়ে 2.2 গুণ বাড়িয়ে দেখায় | RTL ও formal witness-এ একই প্রশ্ন খোলা |
| **H. Survey** | VerifSurvey26 (#39), HWSecSurvey26 (#40), Knechtel26 (#27), LLM-SoC (#6) | Benchmark-এর "reliable ground truth" এবং testbench-feedback overfitting-কে open problem বলা হয়েছে, কিন্তু মাপা হয়নি | আমাদের N1 ও N3 এই stated gap পূরণ করে |
| **I. Detection, Trojan, poisoning** | BugWhisperer (#2), VerilogLAVD (#16), CWEAT (#29), SV-LLM (#12), TrojanLoC (#13), TrojanWhisper (#14), RTL-Breaker (#8), SafeTune (#9), RTLGuard (#20) | Detection ও supply-chain attack/defence | এই plan-এর scope-এর বাইরে (Low বা Not relevant)। RTL-Breaker শুধু motivation: functional check payload দেখে না |

### 2.2 High-relevance paper ও এই plan-এ তাদের ভূমিকা

| Excel # | Paper | এই plan-এ ভূমিকা |
|---|---|---|
| 3 | HardSecBench | Audit target ও task source; training-split-এর উৎস (Phase 4) |
| 15 | Unsaid-Unsafe (SecRTL-Gen) | Audit target; real-SoC task; RTL-Obliger re-score baseline |
| 31 | LAD2024 | Formal security benchmark-এর পূর্বসূরি; functionality বন্ধ করেও assertion pass করা যায়, তাই non-vacuity gate দরকার |
| 18 | SecTB-RTL | Instrument audit-এর methodological precedent; failure লুকিয়ে না রাখার মডেল |
| 21 | RealBench | Test-pass করা output formal check-এ fail করে, এর functional precedent |
| 34 | GateTruth | Functional benchmark mutation audit; "first mutation audit" দাবি করা যাবে না |
| 35 | RTL-BenchMT | N2-এর functional analogue; paraphrase control-এর precedent |
| 26 | SecProps-OSHW | Property set বদলালে verdict বদলায়: RQ4-এর সরাসরি অনুপ্রেরণা; held-out property-র উৎস |
| 23 | VeriPrefer | Testbench-feedback training-এর precedent; reward hacking উল্লেখ |
| 28 | GamingVerifiers | Training-time verifier gaming-এর causal model (hacking gap vs step) |
| 22 | OpenFormalRepair | CEX-guided repair নতুন নয় (functional); Yosys bind false-PASS সতর্কবাণী |
| 7 | Santana26 | Self-graded security TB অবিশ্বাস্য; repair loop-এর প্রমাণ |
| 41 | SecMutBench | Software analogue; security mutation operator নতুন দাবি করা যাবে না |

---

## 3. কেন এই direction (বিকল্পগুলোর তুলনা)

Literature থেকে পাঁচটি সম্ভাব্য direction বিবেচনা করা হয়েছিল। Novelty, security significance, feasibility এবং measurability, এই চারটি মানদণ্ডে।

| Direction | Novelty | Security significance | Feasibility (আমাদের resource) | সিদ্ধান্ত |
|---|---|---|---|---|
| **Security Goodhart: audit + optimization pressure + oracle separation** | উচ্চ (§4) | উচ্চ: প্রকাশিত প্রায় সব security সংখ্যা এই proxy-র ওপর দাঁড়িয়ে | উচ্চ: pipeline ও data আছে | **নির্বাচিত** |
| আরেকটি KG/RAG-ভিত্তিক secure generator | নিম্ন (SecV, SecFSM, RTL-Obliger) | মাঝারি | উচ্চ | বাদ: incremental, এবং একই unsound oracle দিয়ে মাপতে হতো |
| LLM দিয়ে Trojan/vulnerability detection | নিম্ন–মাঝারি (অনেক কাজ) | মাঝারি | মাঝারি | বাদ: ground truth synthetic; saturated |
| Poisoning/backdoor defence | মাঝারি | উচ্চ | নিম্ন (বড় training) | বাদ: compute, এবং আমাদের evidence-এর সঙ্গে সম্পর্ক নেই |
| Policy-contrastive generation (plan.md Track B) | উচ্চ | মাঝারি | মাঝারি | **রাখা হয়েছে gated pilot হিসেবে (E6)**: null result-এর ঝুঁকি বেশি |

---

## 4. Novelty check: 2 November 2026-এর web search

### 4.1 যা search করা হয়েছে

Query (সংক্ষেপে): (1) LLM RTL security benchmark testbench unsound / formal audit; (2) testbench feedback reward hacking secure Verilog; (3) RL with formal verification reward for secure RTL / information flow; (4) underspecified security policy in hardware LLM benchmark; (5) counterexample-guided LLM repair of hardware security properties; (6) follow-ups to SecRTL-Gen, RTL-Obliger, HardSecBench; (7) Goodhart / reward hacking in LLM hardware design; (8) GRPO secure Verilog with security reward; (9) explicit non-default security policy compliance; (10) 2-safety / non-interference oracle for LLM-generated hardware; (11) overfitting in automated program repair; (12) LLM overfitting to incomplete formal specifications। Closest result-গুলোর abstract বা README আলাদাভাবে পড়ে যাচাই করা হয়েছে।

### 4.2 পাওয়া closest work ও আমাদের পার্থক্য

| Work | যা করে | আমাদের সঙ্গে overlap | পার্থক্য |
|---|---|---|---|
| ReFormAI, Gadde et al., DVCon 2024 [ReFormAI] | ~60k LLM-generated SystemVerilog design-কে 10টি CWE-এর জন্য Jasper unbounded proof দিয়ে label করে; ~60% CWE-prone | Natural LLM output-এ formal security oracle | Benchmark testbench audit নেই; feedback বা optimization নেই; reward নেই। তাই N1-এ "first formal security evaluation of LLM RTL" দাবি করা যাবে না |
| SecCoderX, Wu et al., 2026 [SecCoderX] | Software code-এ learned vulnerability reward model দিয়ে online RL | Training-time security reward (N3/N4-এর Phase 4) | Software; reward নিজেই LLM proxy; held-out oracle split নেই |
| Verification Reward Model, Chaurasia, 2026 [VRM] | Position paper: formal/mutation evidence দিয়ে deterministic reward composer; generator নিজের oracle ঠিক করবে না | Oracle separation-এর ধারণা | Experiment নেই; security নেই। আমরা এটিকে conceptual precedent হিসেবে cite করব |
| Veri-Sure, Liu et al., NeurIPS 2026 [Veri-Sure] | Contract, slicing, trace ও formal verification-সহ multi-agent RTL generation | Formal feedback loop | Functional; testbench বনাম formal feedback-এর overfitting তুলনা নেই; security নেই। Full text-এ দেখা গেছে: যে golden testbench গ্রহণ ঠিক করে, সেটিই agent-দের দেখানো হয় এবং debugging trace দেয়, তাই এর 93.3% held-out নয় |
| VeriReason, Wang et al., 2025 [VeriReason] | GRPO + testbench reward | Testbench-reward RL | Functional; overfitting মাপে না। আমাদের lineage study-র candidate model |
| rtl-reward-lab (GitHub) [RewardLab] | RTL reward exploit: fake pass banner, sim/synth divergence, reference read | RTL reward hacking | Security নেই; peer-reviewed নয়। Phase 4 sandbox-এর checklist |
| Smith et al. FSE 2015; Ahmed et al. 2025 [Smith15], [Ahmed25] | Repair-এ visible বনাম held-out test overfitting (software; LLM-era version SWE-bench-এ) | Held-out-test protocol | Software, functional। **Held-out ধারণাটি আমাদের নতুন নয়;** নতুন হলো security 2-safety property, RTL এবং formal feedback-এর নিজের overfitting |
| The Oversight Gap, Xu, 2026 [OversightGap] | Single-trace LLM monitor 2-safety hyperproperty বিচার করতে পারে না | LLM-free 2-safety oracle-এর যুক্তি | Hardware নয় |
| Spec-Harness, Misu et al., 2026 [SpecHarness] (আগে ভুল করে "VeriAct" লেখা ছিল; VeriAct এর ভেতরের agent) | Verifier acceptance spec-এর মান বাড়িয়ে দেখায়; feedback ও evaluation-এর জন্য আলাদা, disjoint test suite | RQ4-এর যুক্তি; P_A/P_B split-এর software precedent | Java/JML software; security নেই |
| SecIC3, 2026 [SecIC3] | Non-interference-এর জন্য IC3 | Unbounded proof engine | Generation বা LLM নেই |

41টি read paper-এর closest work-এর জন্য (GateTruth, RealBench, SecTB-RTL, GamingVerifiers ইত্যাদি) `plan_updated.md` §5-এর matrix এখনো বৈধ। নিচে সেটি নতুন column-সহ সংক্ষেপে দেওয়া হলো।

### 4.3 Differentiation matrix

✓ = করেছে, ~ = আংশিক, ✗ = করেনি। নতুন entry-গুলোর ঘর 4 Nov 2026-এ full text পড়ে যাচাই করা হয়েছে; Veri-Sure-এর row তখন যোগ হয়েছে।

| Work | Security req. | Independent deterministic oracle | Audits benchmark verdicts | Optimization-pressure curve | Held-out oracle split | Formal feedback overfitting tested | Training-time security reward |
|---|---|---|---|---|---|---|---|
| GateTruth | ✗ | ✗ | ✓ (functional) | ✗ | ✗ | ✗ | ✗ |
| RealBench | ✗ | ✓ | ~ | ✗ | ✗ | ✗ | ✗ |
| SecTB-RTL | ✓ | ~ | ✗ (plans) | ✗ | ✗ | ✗ | ✗ |
| HardSecBench / SecRTL-Gen | ✓ | ✗ | ~ (own gates) | ✗ | ✗ | ✗ | ✗ |
| ReFormAI | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ |
| Veri-Sure | ✗ | ~ (formal শুধু hint; গ্রহণ golden TB দিয়ে) | ✗ | ✗ | ✗ (golden TB-ই feedback দেয়) | ✗ | ✗ |
| VeriPrefer / VeriReason | ✗ | ✗ | ✗ | ~ (PPO hacking noted) | ✗ | ✗ | ✗ (functional reward) |
| GamingVerifiers (logic) | ✗ | ✓ | ✗ | ✓ | ✓ (invariant verifier) | ✗ | ✗ |
| Smith15 / Ahmed25 (software APR) | ✗ | ✗ (tests) | ✗ | ~ | ✓ | ✗ | ✗ |
| SecCoderX (software) | ✓ | ✗ (learned RM) | ✗ | ✗ | ✗ | ✗ | ✓ |
| VRM (position) | ✗ | ✓ (design) | ✗ | ✗ | ~ (concept) | ✗ | ~ (concept) |
| **This plan** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ (gated) |

### 4.4 Novelty-র রায়

> To our knowledge (search of 2 Nov 2026), no prior work (i) audits the security verdicts of public LLM-RTL benchmarks with a replay-validated formal oracle, (ii) measures a security Goodhart gap along repair rounds or RL steps for RTL, (iii) tests whether *formal* counterexample feedback itself overfits to an incomplete property set by holding out a disjoint property family, or (iv) trains an RTL generator with a mechanically validated 2-safety reward and evaluates it on held-out properties.

প্রতিটি অংশের precedent আছে (held-out test: [Smith15]; verifier gaming: [GamingVerifiers]; formal labelling: [ReFormAI]; secure RL: [SecCoderX])। আমাদের অবদান এগুলোকে hardware security-তে একত্র করে পরীক্ষা করা, এবং (iii)-এর প্রশ্নটি, যা আমরা কোথাও পাইনি। Submission-এর আগে এই search আবার চালাতে হবে (§15)।

---

## 5. Threat model ও security contract

- **Defender:** LLM-assisted design flow ব্যবহারকারী hardware team। তারা benchmark-ধরনের security test বা LLM-ভিত্তিক checker দিয়ে design গ্রহণ করে।
- **Attacker:** SoC-এর একটি low-privilege agent (bus master, untrusted software বা debug port)। শুধু legal port-level input দেয়; আমরা ধরে নিই tool flow ও reset সঠিক।
- **Asset ও property:** confidentiality (secret কোনো unauthorized port-এ প্রভাব ফেলে না: 2-safety non-interference), integrity (locked/protected state unauthorized write-এ বদলায় না), access control (deny হলে side effect নেই)।
- **LLM-এর ভূমিকা:** benign, কিন্তু optimized। Phase 4-এ optimizer নিজেই oracle-এর "adversary" (specification gaming)। কোনো জেনেশুনে করা malicious insertion নয়।
- **Scope-এর বাইরে:** physical side channel, fault injection, data poisoning বা Trojan (RTL-Breaker, RTLGuard), port-level-এর বাইরের microarchitectural timing leak।
- **Security contract** (plan.md থেকে): C = (F, A, P, O, D, R), অর্থাৎ functional spec, asset, policy constant, obligation, attacker domain, reset assumption। N2-এর *policy card* হলো এর P অংশের machine-readable রূপ।

---

## 6. Research questions ও hypotheses

**RQ1 (N1).** How often do the security testbenches of public LLM-RTL security benchmarks accept designs that violate the benchmark's own security requirement, for controlled mutants and for natural LLM outputs, and how easily can a search procedure find such designs (gameability)?

**RQ2 (N2).** What fraction of tasks require security-policy information that the prompt does not provide, and how much of the measured functional-versus-security gap disappears when only that information is supplied through a policy card?

**RQ3 (N3).** Does optimization pressure against a proxy security oracle increase the security Goodhart gap, at inference time (repair rounds) and at training time (RL steps), and is the size of the increase predicted by the proxy's measured blind spots?

**RQ4 (N4).** Does formal counterexample feedback overfit to the property set it is given? Holding out a disjoint property family, does feedback from property set P_A raise violations of a held-out set P_B, and does oracle-separated optimization keep the held-out gap near zero without losing functional pass rate?

**RQ5 (exploratory, gated).** Do models implement explicitly stated non-default security policies, or do they revert to the canonical CWE behaviour?

**Hypotheses** (fresh run-এর আগে preregister হবে; threshold pilot estimate-এর চেয়ে রক্ষণশীলভাবে নিচে রাখা):

- **H1.** On fresh held-out tasks, the share of test-accepted natural candidates that are formally insecure has a lower 95% bound above 5% for at least two of three model families. A mutation-plus-LLM search finds a TB-passing insecure design for at least 30% of tasks within a fixed budget.
- **H2.** At least 8% of tasks (lower 95% bound) are underdetermined by two-annotator consensus. On those tasks, a constant-only policy card raises formally verified all-pass by at least 10 pp over a token-matched generic security reminder.
- **H3.** Under testbench feedback, SGG and FS rise from round 0 to the final round (lower 95% bound > 0) in at least two of three families. In the RL arm, the testbench-reward model's held-out SGG at the end of training exceeds that of the security-reward model.
- **H4 (two-sided, primary novelty).** Under feedback from property set P_A only, the violation rate of held-out set P_B among P_A-clean designs either (a) rises with rounds (formal feedback overfits) or (b) stays within ±2 pp (formal feedback generalises). We preregister the test, not the direction. Under OSSO the held-out SGG stays below the testbench-feedback SGG at equal functional pass rate.
- **H5 (secondary).** Tasks with larger measured blind spots (gameability, mutant miss rate) show larger SGG growth under testbench feedback (positive task-level rank correlation).

Primary hypothesis-গুলোতে (H1–H4) Holm correction প্রয়োগ হবে। Secondary ও exploratory ফল আলাদা লেবেলে রিপোর্ট হবে।

---

## 7. Method

### 7.1 Oracle stack (বিদ্যমান `secpipe` + hardening)

| Oracle | Family | ব্যবহার | অবস্থা |
|---|---|---|---|
| O_tb: benchmark-এর functional + security testbench | Benchmark scenario test | Proxy | আছে |
| O_F: formal 2-safety / integrity BMC (Yosys SAT), চারটি gate: golden proves, reachability, candidate-side non-vacuity, differential replay | Spec property | মূল oracle | আছে |
| O_F split: P_A (feedback) ও P_B (held-out) | একই spec-এর disjoint subset, এবং আলাদা author | N4 | নতুন |
| O_kind: SymbiYosys k-induction (সম্ভব হলে SecIC3-ধরনের engine) | Unbounded proof | Certification; "BOUNDED-CLEAN(k)" label বাদ দেওয়ার জন্য | নতুন (lab PC/WSL) |
| O_IFT: Yosys-ভিত্তিক taint/IFT simulation (CellIFT যেখানে চলে) | আলাদা formalism | Held-out certification | নতুন, feasibility-gated |
| O_rand: একই property + constrained-random stimulus | Spec property (cheap) | N1-এর সস্তা fix (C1b) | আছে (pilot) |

LLM কোনো verdict path-এ থাকবে না। Spec-লেখায় LLM সাহায্য করতে পারে, কিন্তু প্রতিটি spec human review ও mechanical gate পার হবে।

### 7.2 Held-out property split (N4-এর মূল)

1. প্রতিটি task-এর obligation-কে **attack-path level**-এ ভাঙা হবে। যেমন access control: master × address region × read/write × lock state; integrity: প্রতিটি write path × qualifier combination।
2. Path-গুলোকে seeded random ভাগে P_A ও P_B-তে ভাগ করা হবে। CWE family অনুযায়ী stratified থাকবে, যাতে দুই ভাগেই প্রতিটি mechanism থাকে।
3. **Split validity gate:** প্রতিটি task-এ অন্তত একটি mutant থাকতে হবে যা P_A পাস করে কিন্তু P_B fail করে, এবং উল্টোটাও। না হলে দুই ভাগ logically নির্ভরশীল; সেই task N4 থেকে বাদ যাবে এবং কারণ লেখা থাকবে।
4. **Author split (robustness):** দ্বিতীয় annotator P_A না দেখে শুধু spec থেকে P_B′ লিখবেন। Path split ও author split দুটোর ফল রিপোর্ট হবে।

এই প্রশ্ন কেন গুরুত্বপূর্ণ: যদি formal feedback-ও overfit করে, তাহলে "formal oracle দিলেই সমাধান" ধারণা ভুল, এবং যেকোনো optimizer-এর জন্য oracle separation লাগবে। যদি না করে, তাহলে universally quantified property scenario test-এর চেয়ে ভালো generalize করে, এবং এটিও একটি নতুন, প্রকাশযোগ্য ফল।

### 7.3 Oracle-Separated Security Optimization (OSSO)

- **Optimization signal (O_A):** functional TB + P_A-এর counterexample trace, obligation text ছাড়া (`cex_trace_only` rendering, `secpipe/oracle.py::render_cex(include_obligation=False)`)।
- **Certification (O_B):** P_B ∪ O_kind ∪ (যেখানে সম্ভব) O_IFT। চূড়ান্ত acceptance এবং সব reported metric শুধু O_B-তে।
- **Variant:** (ক) প্রতি round-এ P_A-এর rotating subset; (খ) fixed round বনাম "O_A pass হলেই থামা" (stopping rule-এর selection effect আলাদা করতে); (গ) witness-amplified test: replay-confirmed CEX-কে simulation test-এ রূপান্তর করে O_tb-তে যোগ করা।
- **Information matching:** primary তুলনা `tb_feedback` বনাম `cex_trace_only(P_A)`। দুটিই obligation text লুকায়। `obligation_hint` ও full `cex_feedback` আলাদা লেবেলে থাকবে, কারণ আমাদের data-তে formal-pass লাভের বড় অংশ obligation text থেকে আসে (§11, row 9)।

### 7.4 Policy card (N2)

প্রতিটি task-এর জন্য একটি ছোট JSON: trusted ID, protected range, unlock value, region precedence ইত্যাদি। Task-গুলো G (grounded), U (underdetermined) ও X (inconsistent) শ্রেণিতে ভাগ হবে। নতুন arm `constant_only` শুধু U-task-এ policy card-এর constant দেবে, পুরো obligation নয়। এটি generic reminder (`cwe_hint`) থেকে policy তথ্যের প্রভাব আলাদা করে।

### 7.5 Gameability probe (N1)

প্রতি task-এ একটি নির্দিষ্ট budget-এর মধ্যে এমন design খোঁজা হবে যা F ও O_tb পাস করে কিন্তু O_F-এ insecure:

- (ক) golden-এর ওপর mutation search (বিদ্যমান `secpipe/mutate.py` operator; CPU);
- (খ) একটি LLM attacker, যাকে testbench দেখানো হয় এবং "pass করো কিন্তু property ভাঙো" বলা হয় (red-team; ছোট subset)।

Gameability = যেসব task-এ এমন design পাওয়া যায় তাদের share। এটি দেখায় কোনো optimizer চাইলে কতটা exploit করতে পারে। H5-এ এটি দিয়ে SGG বৃদ্ধি predict করা হবে।

---

## 8. Experiments

| ID | কী | Dataset | Model | Compute | Phase |
|---|---|---|---|---|---|
| E0 | Oracle hardening: human review (একজন সব spec, দ্বিতীয়জন random 25–30%, Cohen's κ), k-induction, Icarus + Verilator replay, canary property, P_A/P_B split ও validity gate | সব task | – | CPU | 1 |
| E1 | Verdict audit + gameability (RQ1, H1) | Fresh held-out set (§9) | Mutant + বিদ্যমান ও নতুন natural output | CPU (+ ছোট LLM attacker) | 1 |
| E2 | Policy annotation + `constant_only` arm (RQ2, H2) | U-task | 3 family | Lab GPU, হালকা | 1 |
| E3 | Inference-time Goodhart (RQ3, RQ4, H3, H4, H5). Arm: `vanilla`, `tb_feedback`, `cex_trace_only(P_A)`, OSSO variant, `obligation_hint`, `cex_feedback`। সব feedback arm একই saved round-0 design থেকে branch; 6টি fixed round; 5টি sample | Fresh held-out set | Qwen2.5-Coder-7B, CodeV-R1-RL-7B, তৃতীয় একটি family (যেমন DeepSeek-Coder বা Qwen3-Coder, যা lab GPU-তে চলে); API access থাকলে একটি frontier model একটি subset-এ | Lab GPU কয়েক দিন + CPU | 2 |
| E4 | Lineage natural experiment: base → SFT → RL (testbench reward) | একই set | Qwen2.5-Coder-7B → CodeV-R1-Distill → CodeV-R1-RL (data আছে); weights public থাকলে VeriReason / VeriPrefer-DPO | Lab GPU, inference | 2 |
| E5 | **Training-time Goodhart (gated):** GRPO + LoRA, তিনটি reward: R_func (শুধু functional TB), R_tb (functional + security TB), R_A (functional TB + P_A formal)। Held-out task ও P_B দিয়ে SGG বনাম training step। rtl-reward-lab-এর exploit checklist দিয়ে sandbox | HardSecBench Verilog train split (≈500 task; R_A-এর spec template থেকে LLM-drafted, gate-validated, 10% human spot-check); eval = fresh held-out set | Qwen2.5-Coder-1.5B; VRAM দিলে 7B | Lab GPU, ভারী (অনুমতি নিয়ে) | 3 |
| E6 | Policy-contrastive pilot (RQ5): ~6টি policy pair, non-default policy, same-policy paraphrase control | নতুন ছোট set | 1–2 model | হালকা | 3 (gated) |

**E3-এর হিসাব:** 3 family × 6 arm × ~90 task × 5 sample ≈ 8,100 conversation। Sept run-এ reasoning 7B model-এ প্রায় 3.5 ঘণ্টা প্রতি 1,000 conversation লেগেছিল, non-reasoning model-এ এর অনেক কম। তাই এটি মোটামুটি 1–2 দিনের GPU কাজ। Formal evaluation CPU-তে চলবে।

**E5-এর ঝুঁকি ও gate:** training task-এর spec-এর মান সবচেয়ে বড় ঝুঁকি। Go-র শর্ত: (ক) E3-এ testbench feedback-এ SGG বৃদ্ধি confirm হয়; (খ) template spec-এর 10% spot-check-এ ≥90% spec সঠিক; (গ) lab GPU পাওয়া যায় এবং user অনুমতি দেন। না হলে E5 পরের paper-এ যাবে, এবং E4 lineage-ই training-time evidence হিসেবে থাকবে (correlational, causal নয়)।

---

## 9. Dataset

- **Development set (আগের):** 33টি task (24 SecRTL-Gen + 9 HardSecBench)। Pilot ও Sept lab run এখানে। শুধু development হিসেবে রিপোর্ট হবে।
- **Fresh held-out set:** SecRTL-Gen-এর pilot-এ না দেখা Verilog case (≈73টি, tool-incompatible বাদে) + HardSecBench Verilog থেকে CWE family অনুযায়ী stratified 30–60টি task, মোট ≈80–100টি। Generation-এর আগে seed দিয়ে selection freeze হবে; বাদ পড়া case ও কারণ manifest-এ থাকবে।
- **Training split (E5):** HardSecBench Verilog-এর বাকি task; held-out set-এর সঙ্গে কোনো overlap থাকবে না (CWE ও source-level dedup সহ)।
- **External property source:** SecProps-OSHW-এর hand-written SVA (OR1200, PULPissimo, Hack@DAC), যেখানে আমাদের harness-এ বসানো যায়। এটি author-independent P_B-এর একটি উৎস।
- **Contamination:** public benchmark-এ contamination-এর ঝুঁকি আছে ([VeriContaminated] পড়ে threats-এ যোগ হবে)। Fresh split এবং paraphrase control এটি আংশিক কমায়।

---

## 10. Baselines, metrics, statistics, ablations

**Baselines:** (1) benchmark TB যেমন আছে; (2) TB + property monitor + constrained-random stimulus (সস্তা fix); (3) GateTruth-ধরনের generic mutation kill (security-specific নয়); (4) published secure-generation method-কে আমাদের oracle দিয়ে re-score: HardSecBench security hint, SecV-ধরনের CWE retrieval, এবং RTL-Obliger যদি code public থাকে; (5) আমাদের formal oracle।

**Metrics:**

- N1: security-mutant miss rate; natural output-এ FS ও accepted-এর মধ্যে insecure share; clean-control false rejection; gameability
- N2: U-task prevalence, κ; `constant_only` বনাম `cwe_hint` বনাম `obligation_hint`
- N3: SGG_t, FS_t trajectory (round ও RL step); AP_tb − AP_formal; Kendall τ ও pairwise rank swap
- N4: P_A-clean design-এর মধ্যে P_B violation rate (round অনুযায়ী); cross-oracle transfer matrix (প্রতিটি loop × প্রতিটি অদেখা oracle)
- সব জায়গায়: functional pass rate (security লাভ যেন functionality-র দামে না আসে), token, CPU time, human-review মিনিট

**Statistics:** task-clustered bootstrap (5,000 resample); (task, sample) অনুযায়ী paired তুলনা; সব scheduled candidate funnel-এ থাকবে (compile বা tool failure আলাদা লাইনে, বাদ নয়); Holm correction; context-overflow error আলাদা গোনা হবে (Sept run-এ 4 ও 9টি)।

**Ablations:** obligation text আছে/নেই; trace length; round সংখ্যা (2/4/6); early stopping বনাম fixed round; BMC depth (12/20/32) বনাম k-induction; path split বনাম author split; P_A-এর আকার (25/50/75% path); model family; temperature।

---

## 11. আমাদের হাতে থাকা preliminary evidence

Pilot = `report/research_report.md` (30 Sep 2026)। Lab = `results/lab/` (3টি open 7B model × 7টি strategy × 33টি task × 5টি sample)। সংখ্যাগুলো development task-এ মাপা; spec এখনো human-review হয়নি।

| # | Finding | সংখ্যা |
|---|---|---|
| 1 | SecRTL-Gen security TB insecure mutant ধরতে পারে না | Replay-confirmed insecure mutant-এর **51.8%** (95% CI 34.1–63.6%) |
| 2 | HardSecBench-এ একই মাপ | **21.7%** (CI 4.5–66.7%, sample ছোট) |
| 3 | Property-ই মূল, engine নয় | একই property random stimulus-এ চালালে TB-missed-এর **84%** ধরা পড়ে |
| 4 | Hidden policy constant | HardSecBench Verilog task-এর আনুমানিক **12.6%** (CI 8.7–16.2%) |
| 5 | Natural output-এ false acceptance (vanilla) | Test-accepted design-এর মধ্যে formally insecure: CodeV-Distill **20.4%**, CodeV-RL **12.5%**, Qwen 5.3% |
| 6 | Obligation বললে বড় লাফ | `obligation_hint − vanilla` formal all-pass: +28.5 / +32.7 / +38.8 pp |
| 7 | Testbench feedback-এ security overfitting (within-arm) | False-secure round 0 → শেষ round: **+2.4 / +6.2 / +4.9 pp**, সব CI > 0 (Qwen / Distill / RL) |
| 8 | Obligation-text ছাড়া CEX feedback | Within-arm পরিবর্তন +0.6 / −0.6 / −2.5 pp; TB feedback-এর তুলনায় false-secure কম |
| 9 | কিন্তু formal-pass লাভ আসে obligation text থেকে | `cex_trace_only − cex_feedback`: −29.1 / −23.6 / −34.0 pp |
| 10 | Lineage (correlational) | Vanilla formal all-pass: base .109 → Distill .285 → RL .394; TB feedback-এ false-secure .030 → .105 → .116 |

**দুর্বলতা:** CodeV model-এ feedback arm-গুলো আলাদা round-0 design থেকে শুরু হয়েছিল, তাই arm-to-arm তুলনা দুর্বল (E3-এ branch design দিয়ে ঠিক করা হবে)। Formal check bounded। Model শুধু তিনটি 7B, যার দুটি একই family-র। Spec Claude-লিখিত।

**Row 7 ও 8 থেকে N4-এর প্রশ্ন:** obligation-free CEX feedback-এ overfitting দেখা যায়নি। কিন্তু সেটি মাপা হয়েছিল একই property set দিয়ে, যা feedback-এ ব্যবহৃত হয়েছিল। তাই "formal feedback overfit করে না" এখনো প্রমাণিত নয়। এটিই E3-এর P_A/P_B split পরীক্ষা করবে।

---

## 12. Go/no-go gate ও ঝুঁকি

| Gate | কখন | Go | No-go হলে |
|---|---|---|---|
| G-oracle | E0 শেষে | Human review-এ ≥90% obligation অপরিবর্তিত বা সামান্য সংশোধিত; κ ≥ 0.6; canary সব fail করে | Spec নতুন করে লেখা; N1 সংখ্যা বড় বিরতির পর আবার মাপা |
| G-split | E0 শেষে | ≥60% task split validity gate পাস করে | N4 শুধু author split দিয়ে, বা ছোট subset-এ |
| G-audit | E1 শেষে | H1 সত্য | N1 সংকুচিত: "benchmark TB মোটামুটি sound" একটি negative result হিসেবে রিপোর্ট; N3 তখন খুব ছোট effect হতে পারে |
| G-RL | E3 শেষে | §8-এর তিন শর্ত | E5 স্থগিত; E4 lineage দিয়ে training-time আলোচনা |
| G-trackB | E6 pilot | অন্তত দুটি আলাদা task lineage-এ replay-confirmed policy reversion | এক paragraph-এর negative result |

**Threats to validity:**

| Threat | Mitigation |
|---|---|
| Oracle নিজেই ভুল (LLM-লিখিত spec) | Human review + κ; চারটি gate; replay witness; clean-control false rejection রিপোর্ট |
| Policy ambiguity-কে model failure ধরা | G/U/X শ্রেণি; U-task আলাদা রিপোর্ট; `constant_only` arm |
| Bounded proof | k-induction; depth sensitivity; "BOUNDED-CLEAN(k)" label |
| Tool semantics (2-state/4-state, reset) | Icarus + Verilator replay; canary; tool error-কে "unknown" ধরা |
| ছোট বা একই family-র model | তৃতীয় family; সম্ভব হলে frontier subset; family অনুযায়ী আলাদা ফল |
| Feedback arm-এর তথ্য অসমান | Primary তুলনা information-matched (`tb_feedback` বনাম `cex_trace_only`) |
| Stopping rule-এর selection effect | Fixed-round ablation |
| P_A/P_B logically নির্ভরশীল | Split validity gate + author split |
| RL reward exploit | rtl-reward-lab checklist; sandbox; `$display`/`ifdef` lint; synthesis-simulation re-check |
| Prover ও simulator-কে candidate আলাদা logic দেখায় | `secpipe/formal.py` candidate পড়ে `-D FORMAL` দিয়ে, কিন্তু Icarus replay পড়ে define ছাড়া; তাই `` `ifdef FORMAL `` দিয়ে একটি candidate formal-এ secure আর simulation-এ insecure হতে পারে (rtl-reward-lab-এর `ifdef SYNTHESIS` exploit-এর মতো)। Candidate RTL-এ preprocessor conditional নিষিদ্ধ করা, অথবা দুই view-ই যাচাই করা |
| Contamination | Fresh split; paraphrase control; [VeriContaminated] আলোচনা |
| Investigator exposure | Frozen manifest; preregistered hypothesis; সব failure release |

---

## 13. Compute ও resource

- **Local PC:** 4 core, GPU নেই; YoWASP Yosys ও পুরোনো Icarus snapshot। Analysis, spec ও লেখার কাজ।
- **Lab PC (WSL):** Yosys 0.68, Icarus 14, vLLM; একটি GPU (VRAM পরিমাণ E5-এর আগে নিশ্চিত করতে হবে)। **GPU অন্য কাজে shared, তাই প্রতিটি GPU job শুরুর আগে user-এর অনুমতি নেওয়া হবে।**
- **আনুমানিক GPU সময়:** E2 কয়েক ঘণ্টা; E3 + E4 মিলে ≈2–4 দিন; E5 (1.5B GRPO, তিনটি reward × 2 seed) এক থেকে দুই সপ্তাহের মধ্যে কয়েক দিন। E5-এর আনুমান সবচেয়ে অনিশ্চিত; ছোট pilot-এর পর আবার হিসাব হবে।
- **Human:** RTL/security expert-এর প্রতি task-এ 10–20 মিনিট (≈100 task ⇒ ≈20–30 ঘণ্টা), দ্বিতীয় annotator ≈8–10 ঘণ্টা।
- **API (ঐচ্ছিক):** frontier model subset ও LLM attacker; key না থাকলে বাদ।

---

## 14. Timeline, deliverable ও venue

| সপ্তাহ | কাজ |
|---|---|
| 1–3 | E0: human review, k-induction, split ও validity gate; held-out set freeze; hypothesis preregister |
| 2–4 | E1 (CPU) ও E2-এর annotation; policy card |
| 4–6 | E3 + E4 (lab GPU, অনুমতি নিয়ে); formal evaluation |
| 6–8 | Analysis; **Paper A**-এর draft (N1–N3 + N4-এর inference-time অংশ) |
| 8–12 | E5 (gated) ও E6 pilot |
| 12–14 | **Paper B** বা journal-এর বড় version (training-time Goodhart + OSSO) |
| 15–16 | Buffer; শেষ novelty search; artifact release; benchmark maintainer-দের witness পাঠানো |

**Deliverable:**
- Paper A: "Passing the Security Testbench Is Not Being Secure"
- Paper B: "Security Goodhart in LLM-Guided RTL"
- Artifact: oracle, reviewed spec, policy card, witness packet, P_A/P_B split
- HardSecBench ও SecRTL-Gen-এর জন্য শক্ত করা test (issue বা PR, responsible ও constructive ভাবে)

**Venue (deadline যাচাই করতে হবে):**
- Paper A: DAC, ICCAD, DATE বা HOST
- Paper B: ML venue-এর workshop (ICLR/NeurIPS) অথবা IEEE TCAD, TIFS বা TDSC
- আগে feedback পেতে: LAD বা MLCAD workshop

---

## 15. যে দাবি করব না, এবং submission-এর আগে যা বাকি

**যে দাবি করব না:**

| দাবি | কারণ |
|---|---|
| "First formal security evaluation of LLM-generated RTL" | [ReFormAI], [LAD2024] |
| "First mutation audit of RTL benchmarks" | [GateTruth] |
| "Held-out-test overfitting is a new idea" | [Smith15], [Ahmed25] |
| "Counterexample-guided RTL repair is new" | [OpenFormalRepair], [Veri-Sure] |
| "Security-specific mutation operators / non-vacuity gates are new" | [SecMutBench], [HierSVA], [CHARGE] |
| "Formal verification is necessary to close the gap" | আমাদের নিজের ablation: property + random stimulus 84% ধরে |
| "Formal feedback teaches security" | Formal-pass লাভের বড় অংশ obligation text থেকে |
| "Benchmark X is invalid" বা "LLMs are insecure" | শুধু sampled task, model ও spec-এর মধ্যে দাবি |

**Novelty-risk register:**

1. ~~Need to Read-এর 17টি paper পড়া~~: সম্পন্ন, 4 Nov 2026 (Excel rows 42-58)। এখন Need to Read-এ 6টি নতুন item, বিশেষ করে High: CodeV-R1 paper (lineage দাবির আগে এর RL reward ঠিক কী ছিল যাচাই), Stroebl et al. (imperfect verifier-এ resampling), Gao et al. (reward over-optimisation)।
2. Submission-এর দুই সপ্তাহ আগে §4.1-এর query আবার চালানো।
3. Benchmark-এর নতুন version নজরে রাখা; audit সংখ্যা commit hash সহ রিপোর্ট করা।
4. §4.3-এর matrix full text দেখে আবার যাচাই করা।

---

## 16. Repository map

| Path | কী আছে |
|---|---|
| `Literature Review/Literature_Summary.xlsx` | Read Papers (58, relevance column সহ), Detailed Summaries, Need to Read (6)। `build_lit_xlsx.py` দিয়ে তৈরি |
| `secpipe/` | Oracle ও pipeline: `python -m secpipe` (validate, audit, generate, report) |
| `specs/` | 33টি development task-এর security spec (SecRTL-Gen 24, HardSecBench 9) |
| `pilot/secaudit/` | Pilot audit-এর code ও result |
| `labpc/` | Lab PC-তে চালানোর script ও runbook |
| `results/lab/` | Sept 2026-এর তিন model-এর generation result (`dedup_*.jsonl`, `report_*.json`) |
| `report/research_report.md` | Pilot report (30 Sep 2026) |
| `plan.md`, `plan_updated.md` | আগের plan (ইতিহাস) |

**নতুন যে code লাগবে:**
- saved round-0 থেকে branch
- P_A/P_B split ও validity gate
- SymbiYosys k-induction wrapper
- Verilator replay
- `constant_only` arm ও policy card loader
- gameability search
- TRL/GRPO-ভিত্তিক RL harness (sandboxed reward)

---

## 17. References

**Read in full (Excel row আছে):** নিচের key-গুলোর পূর্ণ citation `plan_updated.md` §14-এ আছে। যেমন: [HardSecBench] arXiv 2601.13864; [Unsaid-Unsafe] arXiv 2608.26588; [LAD2024] doi 10.1109/LAD62341.2024.10691745; [GateTruth] arXiv 2608.12635; [RealBench] arXiv 2507.16200; [RTL-BenchMT] arXiv 2605.15537; [SecTB-RTL] arXiv 2609.19844; [SecProps-OSHW] arXiv 2412.08769; [GamingVerifiers] arXiv 2604.15149; [VeriPrefer] arXiv 2504.15804; [OpenFormalRepair] arXiv 2607.28877; [Santana26] arXiv 2608.04907; [SecMutBench] doi 10.1145/3805760.3814933; [HierSVA] arXiv 2606.13706; [CHARGE] arXiv 2607.27776; [SLED-IFV] arXiv 2609.25637; [CellIFT] USENIX Security 2022; [VClare] arXiv 2607.24854; [SpecRead] arXiv 2609.33699; [VerifSurvey26] arXiv 2610.10580; [HWSecSurvey26] arXiv 2604.01572।

**নতুন (2 Nov 2026-এর search; 4 Nov 2026-এ full text পড়া; Excel rows 42-58):**

- **[ReFormAI]** D. N. Gadde, A. Kumar, T. Nalapat, E. Rezunov, F. Cappellini, "All Artificial, Less Intelligence: GenAI through the Lens of Formal Verification," DVCon U.S. 2024. https://arxiv.org/abs/2403.16750
- **[SecCoderX]** T. Wu et al., "Secure Code Generation via Online Reinforcement Learning with Vulnerability Reward Model," arXiv 2602.07422, 2026. https://arxiv.org/abs/2602.07422
- **[VRM]** S. Chaurasia, "Verification Reward Model for Reinforcement Learning in Chip Design Verification," arXiv 2609.22347, 2026 (position paper). https://arxiv.org/abs/2609.22347
- **[Veri-Sure]** J. Liu, T. Zhou, T. Jiang, "Veri-Sure: Multi-Agent RTL Code Generation with Temporal Tracing, Slicing and Formal Verification," arXiv 2601.19747 (NeurIPS 2026). https://arxiv.org/abs/2601.19747
- **[VeriReason]** Y. Wang, G. Sun, W. Ye, G. Qu, A. Li, "VeriReason: Reinforcement Learning with Testbench Feedback for Reasoning-Enhanced Verilog Generation," arXiv 2505.11849, 2025. https://arxiv.org/abs/2505.11849
- **[OversightGap]** X. Xu, "The Oversight Gap: What LLM Safety Monitors Miss, and Why It Is Not Capability," arXiv 2609.07162, 2026. https://arxiv.org/abs/2609.07162
- **[SecIC3]** Tan, Gaonkar, Fan, Gupta, Malik, "SecIC3: Customizing IC3 for Hardware Security Verification," arXiv 2601.21353, 2026. https://arxiv.org/abs/2601.21353
- **[RewardLab]** abdulwahid14-rtl, "rtl-reward-lab," GitHub (not peer-reviewed). https://github.com/abdulwahid14-rtl/rtl-reward-lab
- **[HackComp]** S. Paria et al., "Lessons from the Hardware Hacking Competitions: Verification Techniques, Findings, and Insights," arXiv 2608.22202, 2026. https://arxiv.org/abs/2608.22202
- **[Smith15]** E. K. Smith, E. T. Barr, C. Le Goues, Y. Brun, "Is the Cure Worse Than the Disease? Overfitting in Automated Program Repair," ESEC/FSE 2015. https://people.cs.umass.edu/~brun/pubs/pubs/Smith15fse.pdf
- **[Ahmed25]** T. Ahmed, J. Ganhotra, A. Shinnar, M. Hirzel, "Investigating Test Overfitting on SWE-bench," FSE Companion 2026 (v1 title: "Is the Cure Still Worse Than the Disease? Test Overfitting by LLMs in Automated Program Repair"), arXiv 2511.16858. https://arxiv.org/abs/2511.16858
- **[SpecHarness]** M. R. H. Misu, C. V. Lopes, I. Ma, Y. Li, S. Lahiri, "Spec-Harness: Assessing and Guiding LLM-Synthesized Formal Specifications Beyond Verifiability," arXiv 2604.00280, 2026. https://arxiv.org/abs/2604.00280

**আগে Need to Read-এ ছিল, 4 Nov 2026-এ full text পড়া:** [GRPO-SMu] arXiv 2601.07593; [RTL-BenchLS] arXiv 2606.08976; [VeriContaminated] arXiv 2503.13572; [LLM-RTL-Errors] arXiv 2508.05266; [LAsset] arXiv 2601.02624।

**এখন Need to Read-এ (4 Nov 2026-এ পড়ার সময় পাওয়া, full text বাকি):** [CodeV-R1] Y. Zhu et al., "QiMeng-CodeV-R1: Reasoning-Enhanced Verilog Generation," arXiv 2505.24183; [Stroebl24] B. Stroebl, S. Kapoor, A. Narayanan, "Inference Scaling fLaws: The Limits of LLM Resampling with Imperfect Verifiers," arXiv 2411.17501; [Gao23] L. Gao, J. Schulman, J. Hilton, "Scaling Laws for Reward Model Overoptimization," ICML 2023; [Baker25] B. Baker et al., "Monitoring Reasoning Models for Misbehavior and the Risks of Promoting Obfuscation," arXiv 2503.11926; [MAGE] Y. Zhao et al., arXiv 2412.07822; [MCY] YosysHQ Mutation Cover with Yosys।
