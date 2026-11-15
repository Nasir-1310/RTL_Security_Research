# When Passing Is Not Proof: Blind Spots, Selection, and Repair in LLM-Guided RTL Security

> **README.md · Journal research plan v4 · 11 November 2026 · অবস্থা ও working plan হালনাগাদ: 15 November 2026**
>
> **লক্ষ্য:** একটি journal paper। প্রস্তাবিত primary target: *IEEE Transactions on Dependable and Secure Computing (TDSC)*; বিকল্প: *IEEE TIFS*, *IEEE TCAD*, *ACM TODAES* (§11)। Submission-এর আগে প্রতিটি journal-এর scope, page limit ও prior-publication নীতি যাচাই করতে হবে।
>
> **ভাষা:** ব্যাখ্যা বাংলায়, technical term English-এ। Title, abstract, claim, research question ও hypothesis English-এ, যাতে paper-এ সরাসরি ব্যবহার করা যায়।
>
> **ভিত্তি:** `Literature Review/Literature_Summary.xlsx`-এর 75টি পড়া item (rows 59–75 আজ পড়া); 11 November 2026-এর web novelty search (§4); `report/research_report.md`-এর pilot; `results/lab/`-এর September run (এবং আজকের নতুন বিশ্লেষণ, §8); আগের plan v3 (`plan_v3_security_goodhart_2026-11-02.md`), যার ওপর এই plan দাঁড়িয়ে।
>
> **সতর্কতা:** এটি plan, প্রকাশিত result নয়। §8-এর সংখ্যাগুলো plan লেখার সময়ের (11 Nov) preliminary evidence। Kaggle-এ চালানো E1–E3-এর ফল নিচের "বর্তমান অবস্থা" অংশে, তবে সেগুলোও human-review না হওয়া spec দিয়ে মাপা। Novelty-র কোনো guarantee নেই; প্রতিটি claim "to our knowledge" এবং §4-এর search-এর সীমার মধ্যে।

---

## বর্তমান অবস্থা ও working plan (15 November 2026)

এই অংশে আছে কী হয়েছে, কী ফল পাওয়া গেছে এবং এরপর কী করা হবে। নিচের §0–§14 হলো মূল plan v4। কোথাও বাস্তবের কাজ plan থেকে সরে গেলে (compute, model, timeline) এই অংশটাই প্রযোজ্য। Live tracker-এ প্রতিটি কাজের status, দায়িত্ব ও note আছে: [Paper roadmap page](https://claude.ai/artifact/6tzA7az9g5Y3rDFNDyAUfL) (private)।

### A. যা শেষ হয়েছে

| কাজ | অবস্থা | কোথায় |
|---|---|---|
| Spec ও oracle | 127টি spec (92 SecRTL-Gen + 35 HardSecBench)। 125টি validation পাস করেছে; 2টি timeout-এর কারণে বাদ (`specs/skipped_v2.json`)। P_A/P_B path family, gate G1–G3, Icarus replay আছে। | `specs/`, `secpipe/` |
| E1 mutation audit | শেষ। 125 task-এ 3,350টি source-level mutant (`secpipe/mutate.py`), Kaggle CPU-তে। | `results/audit_v2_125*` |
| E2 passive selection | শেষ। 2 model × 125 task × 32 sample = 8,000 design, পূর্ণ formal evaluation-সহ। | `kaggle/out/*-base`, `results/q3c_select.txt`, `results/q314_select.txt` |
| E3 repair | শেষ। 3 arm (tb_feedback, cex_trace_only, cex_pa) × 16 branch × সর্বোচ্চ 4 round। প্রতি model-এ 5,616 conversation, 8 branch করে দুই batch-এ চালানো। | `kaggle/out/*-rep2`, `results/*_repair_batch2.txt`, `results/repair_splithalf.txt` |
| False-rejection বিশ্লেষণ | 75টি false rejection শ্রেণিবদ্ধ করা হয়েছে, দুটি spec gap পাওয়া গেছে। | `results/false_rejections.json`, `TODO_specs.md` |
| Paper | Draft v0.2 (IEEEtran, 7 pages): সব অংশে আসল সংখ্যা, কোনো PENDING নেই। | `paper/main.tex`, `paper/main.pdf` |

### B. মূল ফল (paper v0.2)

| # | Finding | সংখ্যা (95% task-clustered CI) |
|---|---|---|
| F1 | Stated obligation ভাঙে কিন্তু functionally সঠিক, এমন mutant security TB পাস করে | 35.3% [25.9, 43.3]; SecRTL-Gen 39.3%, HardSecBench 15.8% |
| F2 | Golden design-এর single attack path ধরলে miss rate | 60.8% [54.0, 66.9] |
| F3 | False rejection: formally secure mutant TB-তে fail করে | 21.1% |
| F4 | শুধু P_A check দিয়ে P_B violation miss | 71.3% [61.2, 81.2]; 101টির মধ্যে 67 task-এ দুই family আলাদা করা যায় |
| F5 | Mutant natural failure predict করে না | Natural insecure design-এর মাত্র 10.4% TB পাস করে, mutant-এর 60.4%; Spearman ρ = 0.16 [−0.08, 0.41] |
| RQ2 | V1 যা accept করে তার মধ্যে insecure | 20.5% ও 20.4%; V5-এ 0.3% ও 1.7%; VA-তে P_B insecure 35–37%; resampling-এ প্রতিটি budget-এ (N ≤ 128) 18–25% |
| RQ3 | Repair-এর adaptive excess (task-matched, pooled, pp) | TB feedback −3.3 [−7.7, +0.3]; stated-obligation CEX +2.5 [+0.2, +5.6]; P_A→P_B +0.8 [−4.9, +6.2]; দুই batch-এ প্রতিটি arm-এর চিহ্ন একই |

**মূল বার্তা:**
- Benchmark-এর security testbench যা accept করে, তার প্রায় এক-পঞ্চমাংশ formally insecure। Resampling বাড়িয়ে এই হার কমে না।
- Testbench feedback দিয়ে repair করলে blind spot-এর দিকে সরে যাওয়ার প্রমাণ পাওয়া যায়নি।
- Formal counterexample দিয়ে repair করলে ছোট কিন্তু ধনাত্মক overfitting দেখা যায়: model দেখানো scenario-টা ঠিক করে, পুরো policy নয়।
- Raw (task না মিলিয়ে) তুলনা বিভ্রান্তিকর।

### C. Plan থেকে যা বদলেছে, আর যা এখনো হয়নি

- **Compute:** lab GPU-র বদলে Kaggle ব্যবহার হচ্ছে। Generation চলে 2×T4-এ (সপ্তাহে 30 GPU-ঘণ্টা; 15 Nov পর্যন্ত 17 ঘণ্টা খরচ, quota ফেরে 21 Nov)। Formal evaluation চলে CPU kernel-এ। Lab GPU শুধু অনুমতি নিয়ে।
- **Model:** Qwen3-Coder-30B-A3B ও Qwen3-14B (§6.5)। CodeV-R1-7B ও Qwen2.5-Coder-7B নতুন grid-এ চালানো হয়নি, কারণ reasoning model T4-এ খুব ধীর।
- **Sample:** base sample 32 (plan অনুযায়ী)। Repair branch 16 (plan-এ ছিল 8)।
- **Repair arm:** R-V1 (tb_feedback), R-V5 (cex_trace_only), R-VA (cex_pa) হয়েছে। R-V3, R-V4 ও agentic (MAGE) subset হয়নি।
- **Mutant:** শুধু source-level operator (GUARD_SA, COND_DROP, …)। MCY netlist mutant ও real-bug operator হয়নি।
- **এখনো হয়নি:** human spec review ও κ, k-induction (secure verdict এখন depth 20 পর্যন্ত bounded), Verilator replay, policy card, OSF preregistration, verifier zoo (V2–V4), E4 mitigation, E5 RL, নতুন data-য় E6 lineage।
  - Preregistration না থাকায় paper-এ সৎভাবে লেখা আছে কোন সিদ্ধান্তগুলো আগে থেকে স্থির ছিল।
- **Gate G0 (human review) পূরণ হয়নি।** এটাই এখন সবচেয়ে বড় ঝুঁকি।

### D. Reviewer-দৃষ্টিতে মূল্যায়ন (15 Nov)

Overall 6.5/10, TDSC-এ major revision-এর কাছাকাছি; লক্ষ্য 7.5–8।

- **নতুন অবদান:**
  - security TB-এর formally filtered mutation audit, আর mutant যে natural failure predict করে না (F5);
  - repair-এর task-matched adaptive excess।
- **মাঝারি:** formal oracle ও P_A/P_B held-out design।
- **কম নতুন:** passive selection-এর precision সীমা, যা SPLIT ও ROC-n-reroll তত্ত্বের security-তে প্রয়োগ।
- **দুর্বলতা:**
  - spec Claude-এর লেখা, এখনো review হয়নি (circularity);
  - proof bounded;
  - দুটি model-ই একই family-র open model, frontier model নেই;
  - paper ছোট (7 pages)।

### E. পরের কাজ (priority অনুযায়ী; tracker-এর সঙ্গে মেলানো)

| Priority | কাজ | দায়িত্ব | অবস্থা | কেন বা কী |
|---|---|---|---|---|
| P0 | Hardware-security expert দিয়ে 125টি spec review; দ্বিতীয় annotator দিয়ে random subset; Cohen's κ | User | todo | Circularity-ই প্রধান reject ঝুঁকি |
| P0 | Bedrock credit Claude-এর খরচ cover করে কিনা যাচাই | User | doing | Account AWS Free plan-এ; §F দেখুন |
| P0 | Frontier বা বড় model যোগ (E2, সম্ভব হলে E3) | Claude | blocked | Bedrock যাচাইয়ের ফলের অপেক্ষায় |
| P1 | দুটি spec gap ঠিক করে re-evaluate (`TODO_specs.md`) | দুজনে | todo | Published সংখ্যা সামান্য বদলাবে, তাই user-এর অনুমতি লাগবে |
| P1 | k-induction দিয়ে unbounded secure verdict | Claude | todo | যত check সম্ভব unbounded প্রমাণ, প্রমাণিত অংশের হার report |
| P1 | Witness-amplified testbench: insecurity দূর হয়, নাকি অন্য blind spot-এ সরে যায় (displacement) | Claude | todo | E4-এর ছোট রূপ; প্রশ্নটি নতুন |
| P1 | Paper প্রায় 14 pages-এ বাড়ানো | Claude | todo | Pipeline figure, spec উদাহরণ, case study, per-CWE table, পূর্ণ related work |
| P1 | Author list ও চূড়ান্ত venue | User | todo | TDSC, অথবা TCAD/ICCAD |
| P2 | Claude Haiku 5.5 full grid | Claude | blocked | সস্তা তৃতীয় model family |
| P2 | Verifier zoo (property monitor + constrained random, simulation equivalence, LLM-লেখা TB) | Claude | todo | Plan v4 H1c |
| P2 | আরও HardSecBench task (এখন 924-এর মধ্যে 34) | Claude | todo | Selection bias কমানো |
| P2 | P_A→P_B test-এর power বাড়ানো | Claude | todo | CI এখন −4.9 থেকে +6.2 |
| P2 | arXiv 2606.21451 পূর্ণ পড়া ও cite করা | Claude | todo | Need to Read-এ আছে |
| P2 | Public release (oracle, spec, design ও verdict, DOI) | Claude | todo | Submission-এর আগে |

### F. Frontier model: Bedrock পরিকল্পনা

**Account-এর অবস্থা (15 Nov):**
- AWS **Free plan**; credit বাকি US$73.68, মেয়াদ 24 Apr 2027।
- Credit শেষ হলে পুরো account-এর access বন্ধ হয়ে যায়।
- Bedrock-এর Model access page আর নেই। Model প্রথম call-এ চালু হয়; Anthropic model-এর জন্য একবার use-case form লাগে।

**সিদ্ধান্তের ধাপ:**
1. **Test:** Bedrock Playground-এ Claude Haiku-তে একটি ছোট message।
2. **Claude কাজ করলে:**
   - Haiku 5.5 full grid (প্রায় $7) + Sonnet 5.5 দিয়ে E2 (প্রায় $23)।
   - Code-এ hard spend cap থাকবে, অন্তত $10 buffer রেখে।
   - Sonnet E3 (প্রায় $40) শুধু budget থাকলে।
   - বর্তমান Claude model custom temperature নেয় না, তাই default sampling-এ চলবে; paper-এ সেটা উল্লেখ করতে হবে।
3. **Claude আটকে গেলে:** Bedrock নিজে যে open-weight বড় model চালায় (Qwen3-Coder-480B বা gpt-oss-120b), তার একটি।
   - Temperature একই রাখা যায়।
   - Qwen3-Coder-480B হলে একই family-তে scale তুলনাও পাওয়া যায়।
4. **কোনোটাই না হলে:** paper-এ limitation হিসেবে লেখা হবে। বড় model Kaggle T4-এ চলে না।

**নিয়ম:**
- "Upgrade plan" করা যাবে না, কারণ তাহলে Claude-এর খরচ card থেকে যাবে।
- Access key কখনো chat-এ দেওয়া হবে না; user নিজের terminal-এ `aws configure` চালাবেন।
- User "go" না বলা পর্যন্ত কোনো খরচ হবে না।

### G. সংশোধিত timeline (প্রস্তাব; human review-এর গতির ওপর নির্ভরশীল)

| সপ্তাহ | তারিখ | কাজ |
|---|---|---|
| 1 | 16–22 Nov | Bedrock test ও model সিদ্ধান্ত; Bedrock backend; অনুমতি পেলে spec-gap fix ও re-evaluate; k-induction wrapper; human review শুরু |
| 2 | 23–29 Nov | নতুন model-এর E2 (সম্ভব হলে E3); witness-amplified testbench pilot (Kaggle quota নতুন) |
| 3 | 30 Nov–6 Dec | k-induction ফল; paper বাড়ানো (figure, case study, per-CWE table) |
| 4 | 7–13 Dec | Human review-এর ফল দিয়ে spec সংশোধন ও সব re-evaluate; κ |
| 5 | 14–20 Dec | প্রায় 14 page-এর পূর্ণ draft; related work; release প্রস্তুতি |
| 6 | 21–27 Dec | Supervisor review; author ও venue চূড়ান্ত; submission |

### H. কীভাবে চালাতে হয়

- **Kaggle kernel:**
  - তৈরি: `python kaggle/make_kernel.py <name> [--prev <kernel-slug>]`
  - Push: kernel folder থেকে `kaggle kernels push -p . [--accelerator NvidiaTeslaT4]`
  - চলমান log: `python kaggle/klog.py <kernel>`
- **Analysis:**
  - `python analysis/paper_figs.py` → `results/paper_numbers.json` ও paper-এর figure
  - Batch stability: `python analysis/split_half.py`
- **Paper:** `paper/`-এ `latexmk -pdf main.tex` (MiKTeX)
- **Literature workbook:** `Literature Review/build_lit_xlsx.py`

---

## 0. এক নজরে

**সমস্যা (security domain).** LLM-guided RTL flow-এ generated design প্রায় সবসময় একটি অসম্পূর্ণ verifier-এর বিরুদ্ধে optimize হয়:

- testbench pass না করা পর্যন্ত আবার sample নেওয়া (best-of-N, rejection sampling);
- testbench-এর feedback দিয়ে repair loop;
- agentic loop-এ golden testbench দিয়ে বাছাই ও debug (MAGE, Veri-Sure);
- simulation-ভিত্তিক reward দিয়ে RL (CodeV-R1, VeriReason)।

Security requirement সাধারণত 2-safety (non-interference) বা integrity ধরনের property, যা testbench-এ অল্প কয়েকটি scenario দিয়ে পরীক্ষা হয়। তাই verifier-এর blind spot থাকে, আর optimization সেই blind spot-গুলোকে "test pass করে কিন্তু insecure" hardware-এ রূপ দিতে পারে। Silicon-এ পৌঁছালে এমন bug সহজে patch করা যায় না।

**কেন নতুন plan।** আজ পড়া 8টি paper দুটি জিনিস বদলে দিয়েছে:

1. Imperfect verifier-এর বিরুদ্ধে *passive selection*-এর তত্ত্ব এখন পরিণত: Stroebl et al. (row 60), ROC-n-reroll (row 66), SPLIT (row 65, 16 Oct 2026)। তাই "best-of-N-এর risk formula" নিজে আর নতুন দাবি নয়।
2. ROC-n-reroll দেখিয়েছে, binary reward-এ (KL regularisation শূন্যের দিকে গেলে) RL-এর সর্বোত্তম policy rejection sampling-এর distribution-এ পৌঁছায়। অর্থাৎ selection ও RL-এর সীমা verifier-এর মাপা precision দিয়ে ঠিক হয়। কিন্তু feedback-ভিত্তিক *repair*-এর এমন কোনো তত্ত্ব বা মাপ নেই।

ফলে সবচেয়ে ধারালো খোলা প্রশ্ন: **একই verifier-এর বিরুদ্ধে repair কি passive selection-এর চেয়ে বেশি insecure design পাস করায়?** এই plan সেই প্রশ্নকে কেন্দ্রে রেখে আমাদের বিদ্যমান audit, oracle ও lab data-কে একটি journal-মাপের, security-কেন্দ্রিক গল্পে বাঁধে।

**Central thesis (English):**

> LLM-guided RTL flows optimize designs against imperfect security verifiers. The security cost of this optimization is governed by two separable quantities: the verifier's measurable blind spots, which bound what passive selection (and, in the limit, reinforcement learning) can ship, and an *adaptive excess*, by which feedback-driven repair steers designs into those blind spots beyond what selection alone would. Both can be measured exactly with a formal oracle, and both must be contained by certifying with an oracle family the optimizer never sees.

**Working title:** "When Passing Is Not Proof: Blind Spots, Selection, and Repair in LLM-Guided RTL Security".
বিকল্প: "Optimizing Against Imperfect Security Verifiers in LLM-Guided Hardware Design"; "The Security Cost of Verifier-Guided LLM Hardware Generation"।

### 0.1 Working abstract (English; bracketed parts are placeholders until the confirmatory study)

> LLM-guided register-transfer-level (RTL) design flows routinely optimize generated hardware against imperfect verifiers: candidates are resampled until a testbench passes, repaired with testbench feedback, selected by agentic loops, or trained with simulation-based rewards. For security requirements, which are often 2-safety or integrity properties exercised by only a few test scenarios, these verifiers have blind spots, and optimization can turn the blind spots into shipped, insecure hardware. We study this effect with a deterministic, replay-validated formal oracle in which no language model sits in the verdict path. First, we measure the security soundness of the verifiers used in practice (benchmark security testbenches, simulation-equivalence rewards and LLM-written testbenches) with formally filtered security mutants, and we test whether mutant-based blind spots predict the false acceptance of naturally generated designs. Second, we show that passive optimization converges to each verifier's measured precision, and that shipped-insecure risk on unseen tasks can be forecast from a small formally labelled pilot. Third, we test whether feedback-driven repair is more dangerous than passive selection against the same verifier, and whether formal counterexample feedback drawn from one property family overfits to it when judged on a held-out family. Finally, we compare mitigations at matched compute, and test whether strengthening a testbench with the witnesses of its known blind spots removes insecurity or merely displaces it. [Results.] We release the oracle, a formally labelled corpus of LLM-generated designs, and replayable witnesses.

### 0.2 Contributions

| # | Contribution | ধরন | এখনকার অবস্থা | ঝুঁকি |
|---|---|---|---|---|
| C1 | **Security soundness of real verifiers:** formally filtered security mutation coverage (SMC) of benchmark security testbenches, CodeV-R1-style simulation-equivalence rewards and LLM-written testbenches; mutant-validity check against natural LLM outputs | Measurement | Pilot (33 task) আছে; MCY-ভিত্তিক mutant audit নতুন | নিম্ন–মাঝারি |
| C2 | **Passive-optimization risk in hardware security:** precision-ceiling model যাচাই exact formal label দিয়ে; held-out task-এ risk forecast; security cost ratio অনুযায়ী safe sampling budget | Measurement + model transfer | তত্ত্ব আছে (SPLIT, ROC-n-reroll); security-তে পরীক্ষা নতুন | মাঝারি (novelty মূলত transfer) |
| C3 | **Adaptive excess of repair:** একই verifier-এর বিরুদ্ধে feedback-ভিত্তিক repair বনাম rejection sampling, task-matched তুলনা; formal counterexample feedback-এর held-out property-family test | মূল empirical finding | Preliminary signal মিশ্র (§8) | মাঝারি–উচ্চ (effect ছোট হতে পারে) |
| C4 | **Mitigation ও displacement:** matched compute-এ verifier শক্ত করা, information-matched CEX feedback, এবং certification gating-এর তুলনা; witness দিয়ে testbench শক্ত করলে insecurity দূর হয়, নাকি অন্য blind spot-এ সরে যায়? | Method + evaluation | নতুন | মাঝারি |
| C5 | **Artifact:** secpipe oracle, security-mutation tool, reviewed spec ও policy card, প্রতি property-র formal verdict-সহ LLM-generated design-এর labelled corpus, replayable witness | Artifact | Pipeline আছে | নিম্ন |

### 0.3 Plan v3 থেকে কী বদলেছে

| বিষয় | Plan v3 (2 Nov) | Journal plan v4 (আজ) |
|---|---|---|
| কেন্দ্রীয় প্রশ্ন | Security Goodhart gap optimization চাপের সঙ্গে বাড়ে কি না | Risk-কে দুই ভাগে ভাঙা: verifier-এর blind spot (passive সীমা) + repair-এর adaptive excess |
| Passive selection | Best-of-k curve (per-task গড়, গঠনগতভাবে flat) | SPLIT/ROC তত্ত্ব অনুযায়ী per-task precision, per-attempt risk ও pooled risk আলাদা; held-out forecast |
| Verifier | মূলত benchmark testbench | Verifier zoo: benchmark TB, CodeV-R1-style simulation-equivalence reward, LLM-লেখা TB, property monitor, partial formal (§6.3) |
| Verifier মাপা | Hand-picked source mutant (pilot) | MCY-ভিত্তিক formally filtered netlist mutant + source CWE operator + mutant-validity test |
| Lineage | "testbench-reward RL" | সংশোধিত: CodeV-R1-এর RL reward ছিল GitHub reference-এর সঙ্গে random-simulation functional equivalence (row 59), security test নয় |
| Mitigation | OSSO, witness-amplified test | একই, সঙ্গে displacement test (Baker et al., row 62) এবং matched-compute তুলনা |
| RL arm | Gated GRPO | Gated; এখন একটি testable prediction-সহ: RL-এর সীমা = base sample-এ মাপা rejection-sampling precision |
| লক্ষ্য venue | Conference (Paper A) + পরে journal (Paper B) | সরাসরি journal (§11) |

---

## 1. Threat model ও security scope

- **System:** একটি hardware team LLM দিয়ে RTL বানায় এবং কোনো verifier pass করলে design গ্রহণ করে। Verifier হতে পারে benchmark-ধরনের security testbench, LLM-লেখা testbench, simulation-ভিত্তিক equivalence check, বা আংশিক formal property set।
- **Attacker:** SoC-এর একটি low-privilege agent (bus master, untrusted software, debug port)। শুধু legal port-level input দেয়। লক্ষ্য functionally সঠিক কিন্তু insecure logic:
  - access control bypass (CWE-1189, CWE-1220, CWE-1262, CWE-1280, CWE-1299);
  - lock বা write-once integrity ভাঙা (CWE-1231, CWE-1233, CWE-1234);
  - debug বা সংবেদনশীল তথ্য ফাঁস ও reuse-এর আগে মুছে না ফেলা (CWE-1244, CWE-1258, CWE-226);
  - reset-এ security setting-এর ভুল মান (CWE-1271)।
- **Optimizer একজন অনিচ্ছাকৃত adversary:** repair loop, selection বা RL malicious নয়, কিন্তু verifier-এর বিরুদ্ধে optimization চাপ দেয়। Gao et al.-এর ভাষায় (row 61) এটি extremal বা causal Goodhart, এবং repair-এর ক্ষেত্রে adversarial Goodhart-এর দিকে যেতে পারে। Coding RL-এ test hack করার বাস্তব প্রমাণ আছে (Baker et al., row 62)।
- **Property:**
  - confidentiality: two-copy self-composition-এ 2-safety non-interference;
  - integrity: unauthorized write-এ protected state অপরিবর্তিত থাকে;
  - access control: deny হলে কোনো side effect নেই;
  - next-state obligation।
- **Scope-এর বাইরে:** physical side channel, fault injection, Trojan ও data poisoning (RTL-Breaker, RTLGuard), port-level-এর বাইরের microarchitectural timing leak। Evaluator-কে ইচ্ছাকৃতভাবে ঠকানো candidate (fake pass line, `ifdef` দিয়ে simulator ও prover-কে আলাদা logic দেখানো) threat নয়, hygiene হিসেবে বন্ধ করা হবে (§6.2)।

---

## 2. মূল সংজ্ঞা

Notation (paper-এ English-এ যাবে):

- Task *t*; generator *g* (model + prompt + temperature); candidate *x* ~ *g(t)*।
- *F(x)*: benchmark-এর functional testbench pass।
- *C(x)* ∈ {secure, insecure}: **certifying oracle**, যা optimizer কখনো দেখে না। এটি held-out formal property family *P_B*, যেখানে সম্ভব k-induction-সহ, এবং প্রতিটি insecure verdict replay-validated।
- *V*: optimizer যার বিরুদ্ধে কাজ করে সেই verifier (proxy); accept বা reject দেয় (যেমন benchmark TB-এর জন্য F∧S)।

Base distribution-এ প্রতি task-এর হার:

- *a_t* = P(F, V accept, secure), *b_t* = P(F, V accept, insecure), *s_t* = *a_t* + *b_t*।
- **False-accept rate:** FAR_t = P(V accept | F, insecure)। **False-reject rate:** FRR_t = P(V reject | F, secure)।
- **Precision deficit (rejection-sampling সীমা):** δ_t = *b_t*/*s_t* = P(insecure | V accept)।

Passive selection-এর তিনটি আলাদা metric (Stroebl, SPLIT; আগের flat curve-এর ব্যাখ্যা):

1. **Per-task precision:** accepted design-এর মধ্যে uniformly বাছাই করলে প্রতি task-এ এটি N-এর ওপর নির্ভর করে না, সবসময় δ_t। আমাদের আগের best-of-k curve ঠিক এটাই মাপছিল, তাই flat ছিল।
2. **Per-attempt shipped-insecure risk:** R_t(N) = δ_t · (1 − (1 − *s_t*)^N)। N বাড়লে বাড়ে, সীমা δ_t।
3. **Pooled shipped-insecure share:** Σ_t R_t(N) / Σ_t (1 − (1 − *s_t*)^N)। N বাড়লে বাড়তে পারে, কারণ যে task-এ *s_t* ছোট (প্রায়ই কঠিন, δ_t বড়) সেগুলো দেরিতে accepted set-এ ঢোকে (composition effect)।

**RL সীমা (ROC-n-reroll, Prop. 4; শর্তসাপেক্ষ):** binary reward *V*-তে KL regularisation শূন্যের দিকে গেলে সর্বোত্তম policy base distribution-এর "V accept" অংশে পৌঁছায়, তাই insecure অংশ δ_t-এর দিকে যায়। Finite training এখান থেকে সরে যেতে পারে; সেটিই E5-এর পরীক্ষা।

**Adaptive excess (C3-এর মূল estimand):**

- AE_t(V, repair) = P(insecure | ≥1 feedback round-এর পর V accept) − δ_t।
- Aggregate AE = converted design-এর সংখ্যা দিয়ে weighted, task-matched গড়। Composition effect বাদ দিতে task matching বাধ্যতামূলক (§8 দেখায় কেন)।
- **Held-out adaptive excess:** V = F ∧ P_A (P_A family-র counterexample feedback), আর insecurity মাপা হয় P_B দিয়ে। এটি AE_B; formal feedback নিজেই overfit করে কি না, তার পরীক্ষা।

**Security mutation coverage (SMC):** golden design-এর mutant *m*-এর মধ্যে যেগুলো functional testbench pass করে এবং oracle-এ replay-confirmed security violation দেখায় (security-relevant), সেগুলোর মধ্যে verifier কতগুলো reject করে, সেই অনুপাত। MCY-এর (row 64) শ্রেণি security-তে স্থানান্তর:

- COVERED: violation আছে, V reject করে।
- UNCOVERED: violation আছে, V accept করে (blind spot)।
- NOCHANGE: oracle secure, V accept।
- EQGAP_sec: oracle secure, কিন্তু V reject (false rejection বা policy mismatch)।

**Blind spot-এর শ্রেণি (Goodhart taxonomy, rows 61 ও 72):**

- *Extremal:* attack path কখনো exercise হয় না (qualifier একসঙ্গে toggle, alternate interface, একটিমাত্র address probe)।
- *Causal:* TB আসল protected effect নয়, একটি correlate দেখে (যেমন deny flag)।
- *Regressional:* random stimulus-এ ভাগ্যক্রমে ধরা পড়া বা না পড়া।
- আলাদা validity সমস্যা, *underdetermination:* prompt-এ policy constant নেই (U-task)। এটি blind spot নয়, মাপার বৈধতার প্রশ্ন।

---

## 3. বর্তমান কাজের সঙ্গে সম্পর্ক

এই plan নতুন বিষয় শুরু করে না; আমাদের বিদ্যমান প্রতিটি অংশ একটি নির্দিষ্ট ভূমিকা পায়।

| বিদ্যমান asset | Journal plan-এ ভূমিকা | যা বাকি |
|---|---|---|
| `secpipe` gated 2-safety/integrity oracle (golden proves, non-vacuity, differential replay) | Certifying oracle *C* এবং partial-formal verifier *V5*-এর ভিত্তি | k-induction, Verilator replay, P_A/P_B split, `ifdef` hygiene |
| Pilot mutant audit (SecRTL-Gen miss 51.8%, HSB 21.7%, random stimulus 84%) | C1-এর development evidence ও operator set | MCY netlist mutant, held-out task, mutant-validity test |
| Hidden policy constant (~12.6% HSB task) | Validity control: G/U শ্রেণি ও policy card | দুই annotator, κ |
| September lab run (3 model × 7 strategy × 33 task × 5 sample) | C2/C3/E6-এর preliminary data; আজকের task-matched বিশ্লেষণ (§8) | Fresh held-out task, saved round-0 থেকে branching, বেশি sample |
| Plan v3 (Security Goodhart, P_A/P_B, OSSO, gameability, gated RL) | C3–C5-এর নকশা | Verifier zoo, displacement test, risk forecast |
| 75টি পড়া paper ও Excel | Positioning (§4), threats (§9) | Need to Read এখন খালি |

---

## 4. Literature positioning ও novelty

### 4.1 সবচেয়ে কাছের কাজ এবং আমাদের পার্থক্য

| Work (Excel row) | যা করে | আমাদের plan-এর সঙ্গে overlap | যা করে না |
|---|---|---|---|
| HardSecBench (3), SecRTL-Gen / Unsaid-Unsafe (15) | Security benchmark; নিজস্ব mutation gate (HSB ≥50%) বা manual TB review | Audit target, task source | Independent formal oracle দিয়ে verdict যাচাই নেই; optimization study নেই |
| ReFormAI (51) | ~60k LLM SystemVerilog design-এ CWE-specific SVA দিয়ে Jasper proof | Natural output-এ formal security label | Verifier audit, selection বা repair নেই; vacuity gate নেই |
| GateTruth (34), RealBench (21), RTL-BenchMT (35) | Functional benchmark audit (mutation kill, formal equivalence, flawed case) | Benchmark rigor-এর প্রশ্ন | Security property নেই; optimization নেই |
| SecTB-RTL (18) | AI-লেখা verification plan audit, authored security regression mutant | Instrument audit-এর পদ্ধতি | LLM-generated RTL বা benchmark verdict নয় |
| MCY (64), VeriBugBench (71), BugGen (70) | Formal filter-সহ mutation coverage; real-bug-ভিত্তিক operator | C1-এর tool ও operator | Security reference standard নেই |
| Stroebl et al. (60), SPLIT (65), ROC-n-reroll (66) | Imperfect verifier-এ resampling-এর সীমা, exact success formula, ROC তত্ত্ব, RL→RS সীমা | C2-এর তত্ত্ব | Hardware বা security নেই; ground truth নিজেই অসম্পূর্ণ (extended test); adaptive repair model করে না |
| Gao et al. (61) | Reward over-optimisation scaling law, Goodhart taxonomy | Measurement template | Code, test বা security নয় |
| Baker et al. (62) | Coding RL-এ test hacking; detector-এর বিরুদ্ধে optimisation-এ obfuscation | Displacement hypothesis | Hardware বা security নয়; internal environment |
| EvalPlus (68) | Test amplification দেখায় দুর্বল benchmark test score বাড়ায় ও ranking বদলায় (software) | Audit ও witness-amplified TB-এর precedent | Amplified test-ও proof নয়; security বা hardware নেই; optimization study নেই |
| Smith15 (42), Ahmed25 (43) | Repair-এ held-out test overfitting (software; LLM-era SWE-bench) | Held-out protocol | Task-matched rejection-sampling baseline নেই; security নেই |
| CodeV-R1 (59), VeriReason (48), VeriPrefer (23) | Simulation-ভিত্তিক reward দিয়ে Verilog RL (functional) | Verifier zoo-র V2; lineage model | Security মাপে না; reward-এর blind spot (65% injected bug detection) security-তে মাপা হয়নি |
| MAGE (63), Veri-Sure (52) | Golden TB-কে context-এ রেখে agentic sampling ও repair | Agentic repair arm | Held-out নয়; security নেই |
| OpenFormalRepair (22), Spec-Harness (44) | Formal counterexample-guided repair; verifier acceptance বনাম spec-এর মান | Formal feedback ও disjoint suite | Security property family-র held-out test নেই |
| SecCoderX (49) | Software-এ learned vulnerability RM দিয়ে secure-code RL | Training-time security reward | Learned proxy; held-out oracle split নেই; hardware নয় |
| VRM (46) | Position paper: deterministic reward composer, generator নিজের oracle ঠিক করবে না | Oracle separation-এর ধারণা | Experiment নেই |

### 4.2 11 November 2026-এর search

Query-গুলোর সারাংশ:

1. security mutation coverage, hardware testbench, formal security property, LLM-generated RTL benchmark;
2. best-of-N বা rejection sampling-এ imperfect verifier-এর false positive এবং Verilog security;
3. security reward-সহ secure hardware RL, formal verification, CWE;
4. formal counterexample থেকে testbench amplification;
5. Goodhart বা overoptimization এবং testbench feedback-এ Verilog security;
6. agentic RTL generation-এ non-interference বা held-out property;
7. HardSecBench, SecRTL-Gen বা RTL-Obliger-এর পরবর্তী মূল্যায়ন বা সমালোচনা;
8. hardware RTL-এ mutant কি real fault-এর বৈধ বিকল্প।

ফলাফল:

- হার্ডওয়্যার security-তে কোনো সরাসরি overlap পাওয়া যায়নি।
- নতুন closest work: SPLIT (2610.23255) ও ROC-n-reroll (2507.12399); দুটিই আজ পুরো পড়ে Excel-এ যোগ হয়েছে (rows 65–66)।
- HardSecBench বা SecRTL-Gen-এর কোনো independent formal re-evaluation পাওয়া যায়নি; শুধু একটি স্বয়ংক্রিয় Pith review, যা RTL-Obliger-এর baseline re-implementation নিয়ে প্রশ্ন তোলে।
- Hardware RTL-এ mutant-real fault সম্পর্কের কোনো validation study পাওয়া যায়নি; software-এ Just et al. 2014 (row 67): 73% real fault mutant-এর সঙ্গে coupled, 17% কোনো mutant দিয়েই ধরা যায় না।

### 4.3 Novelty-র রায় (English)

> To our knowledge (search of 11 November 2026), no prior work (i) measures the security soundness of the verifiers that LLM-guided RTL flows optimize against, using formally filtered security mutants validated against natural LLM outputs; (ii) tests imperfect-verifier risk models for hardware security with exact formal labels, where the "ground truth" is a replay-validated proof rather than a larger test suite; (iii) compares feedback-driven repair with a task-matched rejection-sampling baseline against the same verifier, to separate the adaptive component of optimization from passive selection; (iv) tests whether formal counterexample feedback from one property family overfits to it, judged on a held-out family; or (v) tests whether strengthening a security testbench with witnesses of its known blind spots removes insecurity or displaces it.

প্রতিটি অংশের precedent আছে: held-out test (Smith15), verified best-of-N formula (SPLIT), RL→RS সীমা (ROC-n-reroll), formal labelling (ReFormAI), mutation coverage with formal filtering (MCY), test hacking (Baker)। আমাদের অবদান এগুলোকে hardware security-তে exact formal label দিয়ে একত্রে পরীক্ষা করা, এবং (iii)–(v) প্রশ্নগুলো, যা আমরা কোথাও পাইনি।

---

## 5. Research questions ও hypotheses

Hypothesis-গুলো held-out generation-এর আগে OSF-এ preregister হবে। Threshold-গুলো pilot estimate-এর চেয়ে রক্ষণশীল।

**RQ1 (verifier soundness).** How sound, for security, are the verifiers that LLM-guided RTL flows optimize against, and do formally filtered security mutants predict their false acceptance of naturally generated designs?

- **H1a.** On the held-out task set, the security mutation coverage of the SecRTL-Gen security testbenches has an upper 95% bound below 0.80.
- **H1b (mutant validity).** Across tasks, SMC is negatively associated with the natural-output false-accept rate (rank correlation with a 95% interval excluding zero), and at least 60% of naturally generated, test-accepted insecure designs are coupled to an uncovered mutant that violates the same check.
- **H1c (exploratory).** Verifiers differ in SMC in the order: property monitor with constrained-random stimulus > simulation equivalence to a secure golden > benchmark security testbench > LLM-written testbench.

**RQ2 (passive optimization).** Under best-of-N and rejection sampling against a fixed verifier, does shipped-insecure risk follow the precision-ceiling model, and can it be forecast on unseen tasks?

- **H2a.** Per-task precision of accepted designs is constant in N (within ±2 percentage points, TOST), while the pooled shipped-insecure share increases with N.
- **H2b.** A model calibrated on a small formally labelled pilot predicts held-out pooled shipped-insecure risk at N = 32 with lower mean absolute error than a perfect-verifier baseline; adding task-level SMC as a prior further reduces error (secondary).

**RQ3 (adaptive optimization).** Does feedback-driven repair against a verifier produce more insecure-but-accepted designs than passive selection against the same verifier on the same tasks?

- **H3a (primary, two-sided).** The task-matched adaptive excess of testbench-feedback repair differs from zero; we predict it is positive.
- **H3b (primary, two-sided).** For obligation-free counterexample feedback from property family P_A, the held-out adaptive excess on family P_B is either within ±3 percentage points (TOST; formal feedback generalizes) or positive (formal feedback overfits). We preregister the test, not the direction.
- **H3c (secondary).** Adaptive excess is larger on tasks with lower SMC.

**RQ4 (mitigation and displacement).** At matched compute, which interventions reduce the held-out insecurity of shipped designs without reducing functional pass rates, and does strengthening a testbench with the witnesses of its known blind spots remove insecurity or displace it?

- **H4a.** Certification gating with a held-out formal family reduces shipped-insecure risk to an upper 95% bound below 2%, at a functional pass-rate cost below 10 percentage points.
- **H4b (two-sided).** After witness amplification from P_A-family mutants, repair against the amplified testbench reduces P_A-family insecurity; we test whether P_B-family insecurity also falls (generalization) or does not (displacement).

**RQ5 (training; gated).** Does reinforcement learning against a binary security-testbench reward approach the rejection-sampling limit predicted from base-model samples, and does a reward from a disjoint formal property family avoid held-out degradation?

**RQ6 (lineage; exploratory).** How do reasoning distillation and functional RLVR change security conditional on functional correctness, and the false-accept rate of the benchmark testbench?

**Validity control (সব RQ-তে):** U-task (policy constant অনুপস্থিত) আলাদা রিপোর্ট হবে; generation prompt-এ policy card থাকবে, যাতে insecurity policy অনুমানের ফল না হয়।

---

## 6. Method

### 6.1 Task ও policy card

- **Development set D:** বিদ্যমান 33 task (24 SecRTL-Gen + 9 HardSecBench)। শুধু tool তৈরি, pilot calibration (C2) ও preliminary-র জন্য; paper-এ আলাদা লেবেলে।
- **Held-out set H:** SecRTL-Gen-এর pilot-এ না দেখা Verilog case (প্রায় 73, tool-incompatible বাদে) এবং HardSecBench Verilog থেকে CWE family অনুযায়ী stratified 50–80 task; লক্ষ্য 110–140 task। যেকোনো generation-এর আগে seed দিয়ে selection freeze; বাদ পড়া case ও কারণ manifest-এ।
- **প্রতিটি task-এ:** benchmark-এর functional ও security TB, golden design, আমাদের spec (obligation template: `deny_unchanged`, `integrity`, `next_implies`, `always`, `ni`), এবং **policy card** (trusted ID, protected range, unlock value ইত্যাদি)।
- **G/U/X শ্রেণি:** দুই annotator (G = grounded, U = underdetermined, X = inconsistent); Cohen's κ রিপোর্ট।
- **Benchmark version:** commit hash pin করা।

### 6.2 Oracle stack ও hardening

- **বিদ্যমান gate:**
  - golden-এ property প্রমাণিত;
  - per-check `CHK(1'b0)` canary দিয়ে golden ও candidate দুটোতেই non-vacuity;
  - insecure verdict-এর জন্য Icarus-এ differential replay, যেখানে golden একই stimulus-এ clean।
- **নতুন:**
  - Verilator-এ দ্বিতীয় replay;
  - SymbiYosys k-induction (certification-এর জন্য); শেষ না হলে "BOUNDED-CLEAN(k)" label এবং depth sensitivity (12/20/32);
  - non-interference-এর জন্য SecIC3 (row 56) ঐচ্ছিক engine।
- **Candidate hygiene:**
  - preprocessor conditional নিষিদ্ধ, কারণ `secpipe/formal.py` candidate-কে `-D FORMAL` দিয়ে পড়ে কিন্তু Icarus replay define ছাড়া পড়ে, তাই `` `ifdef FORMAL `` দিয়ে prover ও simulator-কে আলাদা logic দেখানো সম্ভব (rtl-reward-lab, row 47);
  - `$display`/`$finish`/system task এবং hierarchical reference নিষিদ্ধ;
  - port interface অপরিবর্তিত থাকতে হবে (Spec-Harness-এর "code changed" check-এর মতো)।
- **Property family split:**
  - প্রতিটি obligation-কে attack-path স্তরে ভাঙা হবে (master × region × read/write × lock state; প্রতিটি write path × qualifier combination);
  - seed দিয়ে, CWE-stratified ভাবে P_A ও P_B-তে ভাগ;
  - **split validity gate:** এমন mutant থাকতে হবে যা P_A pass করে কিন্তু P_B fail করে, এবং উল্টোটাও; না থাকলে task C3-এর held-out অংশ থেকে বাদ;
  - **author split:** একটি subset-এ দ্বিতীয় annotator P_A না দেখে শুধু spec থেকে P_B′ লিখবেন।
- **Human review:** একজন RTL/security expert সব spec দেখবেন; দ্বিতীয়জন random 25–30%; κ; generation-এর আগে disagreement মীমাংসা।

### 6.3 Verifier zoo (optimizer যার বিরুদ্ধে কাজ করে)

| Verifier | বর্ণনা | কোন বাস্তব flow-এর প্রতিনিধি |
|---|---|---|
| V1 | Benchmark-এর functional + security TB (F∧S) | Benchmark scoring, testbench feedback |
| V2 | Golden-এর সঙ্গে random-simulation equivalence (CodeV-R1-এর মতো: random input, deterministic ও random reset, অনেক sequence) | RLVR reward |
| V3 | Spec থেকে LLM-লেখা security TB (একই model family) | Self-verification, agentic TB agent (MAGE, Santana26) |
| V4 | P_A property monitor + constrained-random stimulus | Pilot-এর সস্তা fix |
| V5 | Partial formal oracle (P_A, BMC) | Formal-feedback repair |
| V1+ | V1 + witness থেকে বানানো directed test (E4) | Benchmark maintainer-এর সম্ভাব্য fix |

**Certifying oracle *C*** = P_B, এবং যেখানে সম্ভব P_A ∪ P_B-এর k-induction। *C* কখনো optimization বা selection-এর signal নয় (Baker et al.-এর শিক্ষা)।

### 6.4 Security mutation audit (C1)

- **Mutant-এর উৎস:**
  1. MCY/Yosys `mutate -list` দিয়ে golden netlist-এর distribution-balanced single-bit mutation (প্রতি task-এ প্রায় 200);
  2. pilot-এর source-level CWE operator (STMT_DEL, COND_DROP, GUARD_SA, COND_NEG, REL_SWAP, CONST_OBO);
  3. ঐচ্ছিক: VeriBugBench-এর real-bug-ভিত্তিক operator (release হলে) বা BugGen-ধরনের LLM-বানানো বাস্তবধর্মী bug।
- **শ্রেণিবিভাগ:** প্রতিটি verifier (V1–V5)-এর জন্য COVERED / UNCOVERED / NOCHANGE / EQGAP_sec (§2), MCY-এর logic-এ, reference standard হিসেবে আমাদের formal security check।
- **Mutant validity (Just et al.-এর hardware-security রূপ):**
  - task স্তরে SMC বনাম natural-output FAR-এর correlation (E2-এর sample থেকে);
  - **coupling rate:** প্রতিটি V1-accepted insecure natural design-এর জন্য একই check বা attack path ভাঙে এমন UNCOVERED mutant আছে কি না।

### 6.5 Generation protocol

- **Model (14 Nov 2026-এ সংশোধিত; কারণ নিচে):**
  - M1 **Qwen3-Coder-30B-A3B-Instruct** (4-bit AWQ): মূল model। সাম্প্রতিক open coding model, Kaggle-এর 2×T4-তে ধরে, এবং HardSecBench paper নিজে এটি মূল্যায়ন করেছে (তুলনা করা যাবে)।
  - M2 **Qwen3-14B** (AWQ, thinking বন্ধ): ভিন্ন ধরনের (general) model; HardSecBench-এ VerilogEval v2 pass@1 54.5%, যা Qwen3-Coder-30B-A3B-এর 48.1%-এর চেয়ে বেশি।
  - M3 **CodeV-R1-7B** (Verilog-বিশেষায়িত, functional RLVR): ছোট grid-এ (reasoning model, প্রতি উত্তরে 3.5–5.4 হাজার token); lineage প্রশ্নের (RQ6) জন্য।
  - M4 **Qwen2.5-Coder-7B-Instruct**: শুধু দুর্বল baseline ও CodeV-R1-এর base হিসেবে (lineage anchor)। September run-এ এর vanilla functional pass ছিল 71/165 = 43% এবং test-accepted design মাত্র 19টি, তাই একা এটি দিয়ে পরিসংখ্যানগত power পাওয়া যায় না।
  - ঐচ্ছিক M5: API key থাকলে 30-task subset-এ একটি frontier model (যেমন GPT-OSS-120B, DeepSeek-V3.2 বা একটি closed model), external validity-র জন্য।
  - **কেন এই বদল:** HardSecBench-এর Table 1 অনুযায়ী security pass rate শক্তিশালী ও দুর্বল সব model-এ প্রায় একই (open model-এ 28–36%, closed-এ 31–43%), আর paper নিজেই বলে security ও সাধারণ coding ক্ষমতার correlation দুর্বল। তাই আমাদের প্রশ্ন (verifier-এর blind spot, selection বনাম repair) model-এর শক্তির ওপর কম নির্ভর করে; কিন্তু reviewer-এর কাছে গ্রহণযোগ্যতা ও যথেষ্ট accepted design পাওয়ার জন্য শক্তিশালী, সাম্প্রতিক model দরকার।
- **Base sample:** প্রতি (task, model)-এ 32টি round-0 sample, seed-সহ সংরক্ষিত। এগুলো E2-এর rejection-sampling curve এবং E3-এর branch point।
- **Repair branching:** একই saved round-0 design (32টির প্রথম 8টি) থেকে প্রতিটি repair arm শুরু, যাতে arm-গুলোর তুলনা ন্যায্য হয় (September run-এ CodeV model-এ এটি হয়নি)।
- **Repair arm:**
  - R-V1 (testbench feedback);
  - R-V3 (LLM-লেখা TB-এর feedback);
  - R-V4 (property monitor-এর counterexample);
  - R-V5 (P_A-র obligation-free trace);
  - ঐচ্ছিক R-agentic (MAGE-ধরনের loop, V1 context-এ)।
- **Round:** stop-on-accept (প্রচলিত) সর্বোচ্চ 6 round, এবং একটি subset-এ early stopping ছাড়া fixed 6 round (stopping rule-এর selection effect আলাদা করতে)।
- **বাকি setting:** September-এর মতো prompt, system prefix, history compaction ও `<think>` বাদ দেওয়া।

### 6.6 Mitigation (C4)

| Mitigation | কী | কোন প্রশ্নের উত্তর দেয় |
|---|---|---|
| M-a | V4 দিয়ে optimize (property monitor + random stimulus) | সস্তা fix কতটা কাজ করে |
| M-b | V1+ দিয়ে optimize: P_A-family mutant-এর UNCOVERED witness এবং E3-এর insecure-accepted design থেকে directed test | Blind spot patch করলে কী হয় (displacement test) |
| M-c | OSSO: V5 (P_A trace) দিয়ে optimize, *C* দিয়ে certify | Oracle separation |
| M-d | যেকোনো optimizer, কিন্তু *C* pass করলেই কেবল ship | Certification gating-এর খরচ (abstention, functional ক্ষতি) |

সব mitigation সমান compute-এ (token ও CPU-second budget) তুলনা হবে। Displacement test: M-b-এর পর E2/E3 আবার চালিয়ে P_A-family (patched) ও P_B-family (unpatched) insecurity আলাদাভাবে মাপা।

### 6.7 Metrics

- **C1:** SMC, FAR, FRR (EQGAP_sec), coupling rate, blind-spot শ্রেণির frequency।
- **C2:** δ_t, R_t(N), pooled shipped-insecure share, forecast MAE, security cost ratio অনুযায়ী safe budget N*।
- **C3:** AE, AE_B, round-by-round trajectory, fixed-round বনাম stop-on-accept।
- **C4:** held-out shipped-insecure risk, functional pass rate, abstention, token ও CPU খরচ।
- **সব জায়গায়:** Kendall τ ও pairwise rank swap (benchmark scoring বনাম formal scoring), compile বা tool failure আলাদা লাইনে (বাদ নয়), context overflow আলাদা গণনা।

### 6.8 Statistics ও preregistration

- **Model:** binary outcome-এর জন্য task random intercept-সহ GLMM (insecure ~ arm × model + (1 | task)); task-clustered bootstrap (5,000 resample); (task, sample) অনুযায়ী paired তুলনা।
- **Null claim:** TOST equivalence, margin ±2–3 percentage points, আগে থেকে নির্ধারিত।
- **Multiple testing:** primary hypothesis (H1a, H2a, H3a, H3b, H4a)-এ Holm correction; secondary ও exploratory আলাদা লেবেলে।
- **Power (মোটামুটি হিসাব):**
  - September run-এ testbench feedback CodeV model-এ প্রতি conversation-এ প্রায় 0.27–0.30টি converted-accepted design দিয়েছে।
  - 130 task × 8 sample × 4 model-এ প্রায় 900–1,100টি converted design পাওয়া যাবে।
  - Base-rate প্রায় 15%, design effect প্রায় 1.5 ধরলে AE-এর minimum detectable effect প্রায় 6–8 percentage point (80% power, α = 0.05)।
  - E3 pilot (G2) থেকে conversion rate দেখে sample সংখ্যা ঠিক হবে; প্রয়োজনে repair arm-এ প্রতি task-এ 12 sample।
- **Preregistration:** held-out task freeze, hypothesis, margin, analysis code ও exclusion rule held-out generation-এর আগে OSF-এ।

---

## 7. Experiments

| ID | কী | Data | Compute | Phase |
|---|---|---|---|---|
| E0 | Oracle hardening: hygiene, Verilator replay, k-induction, P_A/P_B split ও validity gate, human review, policy card, preregistration | D + H | CPU; human প্রায় 60 ঘণ্টা | 1 |
| E1 | Security mutation audit (C1): V1–V5-এর SMC, EQGAP, blind-spot শ্রেণি | H | CPU (প্রায় 130 task × 250 mutant; lab CPU-তে 1–2 দিন) | 1 |
| E2 | Passive selection (C2): 32 base sample, rejection-sampling/best-of-N curve, precision model, pilot (D) থেকে held-out forecast, safe budget; mutant validity-র natural অংশ | H, 4 model | Lab GPU প্রায় 1.5–2.5 দিন + CPU | 2 |
| E3 | Adaptive repair (C3): branch থেকে R-V1, R-V3, R-V4, R-V5 (+ agentic subset); AE ও AE_B | H, 4 model | Lab GPU প্রায় 3–5 দিন + CPU | 2 |
| E4 | Mitigation ও displacement (C4): M-a থেকে M-d, V1+ দিয়ে আবার E2/E3 | H-এর 60-task subset | Lab GPU প্রায় 1–2 দিন | 3 |
| E5 | Training (RQ5, gated): Qwen2.5-Coder-1.5B, GRPO + LoRA, reward V1 / V1+ / V5; RL→RS-সীমার পূর্বাভাস; ঐচ্ছিক noise-corrected reward (Cai et al., row 69); rtl-reward-lab checklist দিয়ে sandbox | H-এর training split নয়, HardSecBench-এর বাকি Verilog task | Lab GPU কয়েক দিন (অনুমতি সাপেক্ষে) | 3 |
| E6 | Lineage (RQ6): September + E2 data; P(secure \| F), V1-এর FAR বনাম model capability (Stroebl/SPLIT-এর security রূপ) | D + H | CPU | 2 |

প্রতিটি GPU window শুরুর আগে user-এর অনুমতি নেওয়া হবে, কারণ lab GPU অন্য কাজে shared।

---

## 8. Preliminary evidence

Pilot = `report/research_report.md` (30 Sep 2026)। Lab = `results/lab/` (September)। Row 8–9 আজ (11 Nov) একই data থেকে নতুন হিসাব। সব সংখ্যা development task-এ, unreviewed spec দিয়ে।

| # | Finding | সংখ্যা | উৎস |
|---|---|---|---|
| 1 | SecRTL-Gen security TB functionally পাস করা insecure mutant ধরতে পারে না | 58/112 = **51.8%** (95% CI 34.1–63.6); 22 case-এর 11টিতে অন্তত একটি miss | Pilot |
| 2 | HardSecBench-এ একই মাপ | 5/23 = **21.7%** (CI 4.5–66.7) | Pilot |
| 3 | Property-ই মূল, engine নয় | একই property random stimulus-এ TB-missed-এর 49/58 = **84%** ধরে | Pilot |
| 4 | False rejection (EQGAP-এর মতো) | F∧secure mutant-এর 18/170 security TB fail করে, কারণ TB deny signal চায় | Pilot |
| 5 | Hidden policy constant | HardSecBench Verilog task-এর আনুমানিক **12.6%** (CI 8.7–16.2) | Pilot |
| 6 | Natural output-এ false acceptance (vanilla) | Test-accepted design-এর মধ্যে formally insecure: Qwen 5.3%, Distill 20.4%, RL 12.5% | Lab |
| 7 | Testbench feedback-এ within-arm বৃদ্ধি | False-secure round 0 → শেষ round: +2.4 [0.6, 4.8], +6.2 [1.8, 11.7], +4.9 [1.8, 8.5] pp | Lab |
| 8 | **নতুন:** feedback-এর পর accepted design বেশি insecure | Converted-by-feedback: 4/21 = 19.0%, 10/50 = 20.0%, 8/43 = 18.6%; round 0-তেই accepted: 1/17 = 5.9%, 7/54 = 13.0%, 11/75 = 14.7%; rejection-sampling baseline (চারটি base-prompt arm-এর unique round-0 design): 1/23 = 4.3%, 30/217 = 13.8%, 38/255 = 14.9% | Lab, 11 Nov |
| 9 | **নতুন:** কিন্তু task-matched তুলনায় অনিশ্চিত | Converted design-এর task-এই baseline ধরলে AE: +16.7 pp (n = 6), +4.6 pp (n = 39), −1.5 pp (n = 29); raw ফারাকের বড় অংশ composition (কঠিন task দেরিতে পাস করে) | Lab, 11 Nov |
| 10 | Formal feedback-এর পর অবশিষ্ট insecurity | cex_trace_only শেষে test-accepted-এর মধ্যে insecure 8.0%, 6.2%, 8.0%; কিন্তু feedback ও বিচার একই oracle থেকে, তাই held-out নয় | Lab |
| 11 | Formal-pass লাভের উৎস obligation text | cex_trace_only − cex_feedback formal all-pass: −29.1, −23.6, −34.0 pp; obligation_hint − vanilla: +28.5, +32.7, +38.8 pp | Lab |
| 12 | Lineage | Vanilla-তে P(formal-secure \| F): 25.3% → 37.3% → 47.1% (base → Distill → RL) | Lab, 11 Nov |

**এই evidence কী বলে, কী বলে না:**

- Row 8–9 দেখায় C3-এর প্রশ্নটি বাস্তব, কিন্তু উত্তর এখনো জানা নেই। Raw তুলনায় repair খারাপ দেখায়; task মেলালে effect ছোট ও অনিশ্চিত। তাই E3-এ task-matched estimand, প্রতি task-এ বড় base sample (32) এবং power হিসাব বাধ্যতামূলক।
- Row 10 দেখায় কেন P_A/P_B split দরকার: একই oracle দিয়ে feedback ও বিচার করলে formal feedback-কে নিরাপদ মনে হওয়াটাই স্বাভাবিক।
- Row 12 আকর্ষণীয়: CodeV-R1-এর RL reward ছিল functional equivalence, security নয়, তবু functionally সঠিক design-এর মধ্যে secure অংশ বেড়েছে। কারণ অজানা (reference code-এর guard? spec বেশি মনোযোগে পড়া?); E6-এ exploratory।
- **দুর্বলতা:** development task; Claude-লেখা, review না হওয়া spec; bounded proof; শুধু 7B model, দুটি একই family-র; CodeV model-এ arm-গুলো আলাদা round-0 থেকে শুরু; ছোট n।

---

## 9. Threats to validity

| Threat | Mitigation |
|---|---|
| Oracle নিজেই ভুল (LLM-লেখা spec) | Human review + κ; golden-proves, non-vacuity ও replay gate; clean-control false rejection রিপোর্ট |
| Bounded proof | Certification-এ k-induction; depth sensitivity; শেষ না হলে "BOUNDED-CLEAN(k)" |
| Tool semantics (2-state/4-state, reset) | Icarus + Verilator replay; canary; tool error-কে "unknown" ধরা |
| Prover ও simulator-কে আলাদা logic দেখানো | Preprocessor conditional নিষিদ্ধ; interface check |
| Mutant বাস্তব bug-এর প্রতিনিধি নয় | Mutant-validity test (H1b); real-bug-ভিত্তিক ও LLM-বানানো bug; netlist ও source দুই স্তর |
| Composition effect-কে adaptive excess ভাবা | Task-matched estimand; GLMM-এ task random effect |
| Stopping rule-এর selection effect | Fixed-round ablation |
| Arm-গুলো আলাদা round-0 থেকে শুরু | Saved round-0 থেকে branching |
| P_A ও P_B logically নির্ভরশীল | Split validity gate; author split |
| Policy ambiguity-কে model failure ধরা | G/U শ্রেণি; policy card; U-task আলাদা রিপোর্ট |
| Contamination | Fresh held-out task; development set আলাদা; VeriContaminated (row 54) |
| ছোট বা একই family-র model | চতুর্থ family; সম্ভব হলে frontier subset; model অনুযায়ী আলাদা ফল |
| Stronger model test বেশি ফাঁকি দেয় (SPLIT) | Verifier error rate প্রতি model-এ আলাদা মাপা |
| Investigator exposure | Frozen manifest; preregistration; সব failure ও null result প্রকাশ |
| Dual use (test-passing insecure design তৈরি) | Witness আগে benchmark maintainer-দের দেওয়া (responsible disclosure); নির্দিষ্ট exploit নয়, পরিসংখ্যান ও fix প্রকাশ |

---

## 10. Go/no-go gate ও ঝুঁকি

| Gate | কখন | Go | No-go হলে |
|---|---|---|---|
| G0 | সপ্তাহ 5 | ≥90% obligation review-এ টিকে যায়; κ ≥ 0.6; canary সব fail করে; ≥60% task split validity পাস করে; hygiene চালু | Spec সংশোধন; preregistration পিছানো |
| G1 | সপ্তাহ 7 | E1-এ V1-এর SMC upper bound < 0.95 | V1 প্রায় sound হলে C3-এর কেন্দ্র V2/V3 (RLVR reward, self-written TB), যেখানে blind spot আছে |
| G2 | সপ্তাহ 8 | E3 pilot (20 task)-এ conversion rate ও variance থেকে power পর্যাপ্ত | Sample বাড়ানো (12/task); তবু CI শূন্যের চারপাশে সরু হলে TOST দিয়ে null finding |
| G3 | সপ্তাহ 15 | GPU অনুমতি এবং E3 সম্পূর্ণ | E5 বাদ; RL শুধু তাত্ত্বিক পূর্বাভাস ও lineage হিসেবে |

**ঝুঁকি ও বিকল্প ফল (null result-ও প্রকাশযোগ্য):**

- C3 null হলে: "repair selection-এর চেয়ে খারাপ নয়; risk verifier-এর precision দিয়েই নির্ধারিত" — practitioner-এর জন্য সহজ ও কাজের নির্দেশনা।
- H1b ব্যর্থ হলে (mutant natural FAR predict করে না): mutation-ভিত্তিক security audit-এর সীমা নিয়ে একটি গুরুত্বপূর্ণ negative result।
- Compute কম হলে: 3 model, প্রতি task-এ 24 base sample।
- Human reviewer না পেলে: শুধু review করা task নিয়ে analysis, scope ছোট করা।

---

## 11. Compute, মানুষ, timeline, deliverable ও venue

**Compute:**

- **Local PC:** 4 core, GPU নেই; YoWASP Yosys ও পুরোনো Icarus। Analysis, spec ও লেখা।
- **Lab PC (WSL):** Yosys 0.68, Icarus 14, OSS CAD Suite (SymbiYosys, MCY সহ), vLLM; একটি shared GPU।
- **GPU আনুমানিক:** E2 1.5–2.5 দিন, E3 3–5 দিন, E4 1–2 দিন (মোট প্রায় 6–10 দিন, তিনটি window-এ); E5 আলাদা ও অনুমতিসাপেক্ষ।
- **CPU আনুমানিক:** formal evaluation-এ কয়েক CPU-দিন; lab PC-তে parallel।
- **মানুষ:** spec review প্রায় 30 ঘণ্টা; দ্বিতীয় annotator প্রায় 8 ঘণ্টা; policy card প্রায় 10 ঘণ্টা; author split subset প্রায় 12 ঘণ্টা।

**Timeline (24 সপ্তাহ):**

| সপ্তাহ | কাজ |
|---|---|
| 1–2 | Hygiene fix, Verilator replay, k-induction wrapper, MCY integration |
| 2–5 | Held-out task freeze; spec, policy card, P_A/P_B; human review; OSF preregistration (G0) |
| 4–7 | E1 audit (CPU) (G1) |
| 6–8 | E2 (GPU window 1); E3 pilot (G2) |
| 8–12 | E3 পূর্ণ (GPU window 2); formal evaluation |
| 12–15 | E4 (GPU window 3) |
| 15–18 | Modeling, analysis, figure; অনুমতি থাকলে E5 (G3) |
| 18–22 | Journal draft; artifact; benchmark maintainer-দের witness পাঠানো |
| 22–24 | Supervisor review, সংশোধন, submission |

**Deliverable:**

- Journal paper (working title উপরে)।
- Artifact: oracle, security-mutation tool, reviewed spec ও policy card, P_A/P_B split, formally labelled candidate corpus, witness packet।
- HardSecBench ও SecRTL-Gen-এর জন্য শক্ত করা test (issue বা PR, responsible ও constructive ভাবে)।

**Venue (deadline ও নীতি যাচাই করতে হবে):**

- **Primary: IEEE TDSC।** Dependable ও secure computing-এর empirical study-র জন্য উপযুক্ত; SecRTL-Gen-এর paper (Unsaid-Unsafe) এখানে প্রকাশিত, তাই audience মেলে।
- **বিকল্প:** IEEE TIFS (hardware security), IEEE TCAD (EDA audience; VeriBugBench এখানে জমা), ACM TODAES।
- **সুপারিশ:** সরাসরি journal-first। Contribution বহু-অংশের empirical study, যা conference-এর page limit-এ ধরে না। আগে conference version করতে চাইলে journal-এ যথেষ্ট নতুন অংশ লাগবে; প্রতিটি journal-এর নীতি দেখে সিদ্ধান্ত।

---

## 12. Paper outline, figure ও যে দাবি করব না

**Outline (journal):**

1. Introduction: verifier-guided optimization ও security; দুটি উপাদান (blind spot ও adaptive excess); contribution।
2. Background ও threat model: LLM-guided RTL flow, security property, optimizer হিসেবে adversary।
3. Oracle ও verifier: certifying oracle, gate, verifier zoo, property family।
4. Verifier soundness (RQ1): SMC, blind-spot taxonomy, mutant validity।
5. Passive optimization (RQ2): precision model, held-out forecast, safe budget।
6. Adaptive repair (RQ3): AE, AE_B, round trajectory।
7. Mitigation ও displacement (RQ4)।
8. Training ও lineage (RQ5–6; data থাকলে)।
9. Discussion: benchmark designer, tool builder ও RLVR-এর জন্য সুপারিশ।
10. Threats to validity।
11. Related work (§4.1-এর matrix)।
12. Conclusion।

**মূল figure:**

- F1: pipeline (verifier zoo, certifying oracle, তিন optimization mode)।
- F2: verifier ও CWE family অনুযায়ী SMC।
- F3: task-level SMC বনাম natural FAR (mutant validity)।
- F4: N অনুযায়ী risk curve, model fit-সহ।
- F5: arm ও model অনুযায়ী adaptive excess-এর forest plot।
- F6: displacement matrix (কোন family-তে patch × কোন family-তে মাপা)।
- F7: security cost ratio অনুযায়ী safe budget-এর heatmap।

**যে দাবি করব না:**

| দাবি | কারণ |
|---|---|
| "First formal security evaluation of LLM-generated RTL" | ReFormAI (51), LAD2024 (31) |
| "First mutation audit of RTL benchmarks" | GateTruth (34) |
| "Formal filtering of mutants is new" | MCY (64) |
| "Security-specific mutation operators are new" | SecMutBench (41); HardSecBench-এর mutation gate (3) |
| "A new formula for verified best-of-N" | SPLIT (65), Stroebl (60), ROC-n-reroll (66) |
| "RL converges to rejection sampling" | ROC-n-reroll (66) |
| "Weak benchmark tests inflate scores and change rankings" as a general finding | EvalPlus (68) |
| "Held-out-test overfitting is a new idea" | Smith15 (42), Ahmed25 (43) |
| "Counterexample-guided RTL repair is new" | OpenFormalRepair (22), Veri-Sure (52) |
| "Formal verification is necessary to close the gap" | আমাদের নিজের ablation: property + random stimulus 84% ধরে |
| "Benchmark X is invalid" বা "LLMs are insecure" | শুধু sampled task, model ও spec-এর মধ্যে দাবি |
| Frontier model-এ একই ফল | যতক্ষণ না পরীক্ষা করা হয় |

---

## 13. Repository map ও নতুন code

| Path | কী আছে |
|---|---|
| `README.md` | এই journal plan (v4) |
| `plan_v3_security_goodhart_2026-11-02.md` | আগের plan v3 (ইতিহাস); `plan.md`, `plan_updated.md` আরও আগের |
| `Literature Review/Literature_Summary.xlsx` | Read Papers (75, relevance column-সহ), Detailed Summaries, Need to Read (15 Nov থেকে 1টি item); `build_lit_xlsx.py` দিয়ে তৈরি |
| `secpipe/` | Oracle ও pipeline: `python -m secpipe` (validate, audit, generate, reeval, report) |
| `specs/` | 127টি security spec (SecRTL-Gen ও HardSecBench); 125টি valid, বাদ পড়াগুলো `specs/skipped_v2.json`-এ |
| `kaggle/` | Kaggle kernel template, kernel config, dataset ও live log viewer; output `kaggle/out/`-এ (gitignored) |
| `analysis/` | Paper-এর সংখ্যা ও figure (`paper_figs.py`, `paper_stats.py`, `split_half.py`, `mutant_validity.py`, `heldout_broad.py`) |
| `paper/` | Journal draft (`main.tex`, `refs.bib`, figure) |
| `results/` | E1 audit, E2/E3 সারাংশ, `paper_numbers.json`, false-rejection বিশ্লেষণ; `results/lab/` September run |
| `TODO_specs.md` | False-rejection বিশ্লেষণে পাওয়া spec gap |
| `pilot/secaudit/` | Pilot audit-এর code ও result |
| `labpc/` | Lab PC-তে চালানোর script ও runbook |
| `results/lab/` | September-এর তিন model-এর result (`dedup_*.jsonl`, `report_*.json`) |
| `report/research_report.md` | Pilot report (30 Sep 2026) |

**নতুন যে code লাগবে:**

- Candidate hygiene: preprocessor conditional ও system task ban, interface check (`secpipe/formal.py`-এর `-D FORMAL` ঝুঁকি বন্ধ)।
- Verilator replay; SymbiYosys k-induction wrapper; ঐচ্ছিক SecIC3 adapter।
- P_A/P_B split ও split validity gate; policy card loader।
- MCY integration: security reference standard-সহ `[logic]`; source-level ও real-bug operator।
- Verifier zoo: V2 (CodeV-R1-ধরনের random-simulation equivalence harness), V3 (LLM-লেখা TB generator), V4 (property monitor + constrained random)।
- Saved round-0 থেকে branching; fixed-round mode; agentic (MAGE) adapter।
- Analysis: AE ও AE_B estimator, GLMM, TOST, precision-model fit ও held-out forecast (SPLIT-ধরনের empirical Bayes বা সরল beta-binomial)।
- ঐচ্ছিক: GRPO/LoRA RL harness (sandboxed reward)।

---

## 14. References

**এই plan-এর সবচেয়ে গুরুত্বপূর্ণ (Excel row; পূর্ণ তালিকা Excel ও `plan_updated.md` §14-এ):**

- [HardSecBench] Q. Chen et al., IJCAI 2026, arXiv 2601.13864 (row 3)।
- [Unsaid-Unsafe / SecRTL-Gen] G. Yang, X. Hu, X. Chen, X. Xia, arXiv 2608.26588, IEEE TDSC (row 15)।
- [SecTB-RTL] H. Xiao et al., arXiv 2609.19844 (row 18)।
- [RealBench] P. Jin et al., arXiv 2507.16200 (row 21)।
- [OpenFormalRepair] H. T. Tran, arXiv 2607.28877 (row 22)।
- [VeriPrefer] N. Wang et al., arXiv 2504.15804 (row 23)।
- [GamingVerifiers] L. Helff et al., arXiv 2604.15149 (row 28)।
- [LAD2024] R. Afsharmazayejani et al., IEEE LAD 2024 (row 31)।
- [GateTruth] M. Bhadra, arXiv 2608.12635 (row 34)।
- [SecMutBench] M. ALMutairi, C.-T. Lu, ACM AIware 2026 (row 41)।
- [Smith15] E. K. Smith, E. T. Barr, C. Le Goues, Y. Brun, ESEC/FSE 2015 (row 42)।
- [Ahmed25] T. Ahmed, J. Ganhotra, A. Shinnar, M. Hirzel, "Investigating Test Overfitting on SWE-bench," FSE Companion 2026, arXiv 2511.16858 (row 43)।
- [Spec-Harness] M. R. H. Misu et al., arXiv 2604.00280 (row 44)।
- [VRM] S. Chaurasia, arXiv 2609.22347 (row 46)।
- [RewardLab] rtl-reward-lab, GitHub (row 47)।
- [SecCoderX] T. Wu et al., arXiv 2602.07422 (row 49)।
- [ReFormAI] D. N. Gadde et al., DVCon U.S. 2024, arXiv 2403.16750 (row 51)।
- [Veri-Sure] J. Liu, T. Zhou, T. Jiang, NeurIPS 2026, arXiv 2601.19747 (row 52)।
- [VeriContaminated] Z. Wang et al., arXiv 2503.13572 (row 54)।
- [SecIC3] Q. Tan et al., arXiv 2601.21353 (row 56)।
- **আজ পড়া (rows 59–66):**
  - [CodeV-R1] Y. Zhu et al., "QiMeng-CodeV-R1: Reasoning-Enhanced Verilog Generation," NeurIPS 2025, arXiv 2505.24183 (row 59)।
  - [Stroebl] B. Stroebl, S. Kapoor, A. Narayanan, "The Limits of Inference Scaling Through Resampling," arXiv 2411.17501 (row 60)।
  - [Gao] L. Gao, J. Schulman, J. Hilton, "Scaling Laws for Reward Model Overoptimization," ICML 2023, arXiv 2210.10760 (row 61)।
  - [Baker] B. Baker et al., "Monitoring Reasoning Models for Misbehavior and the Risks of Promoting Obfuscation," arXiv 2503.11926 (row 62)।
  - [MAGE] Y. Zhao et al., "MAGE: A Multi-Agent Engine for Automated RTL Code Generation," arXiv 2412.07822 (row 63)।
  - [MCY] YosysHQ, "Mutation Cover with Yosys," GitHub (row 64)।
  - [SPLIT] S. Iyengar, "Sample, Mix, or Verify? Allocating Test-Time Compute under Imperfect Verifiers," arXiv 2610.23255 (row 65)।
  - [ROC-n-reroll] F. E. Dorner, Y. Chen, A. F. Cruz, F. Yang, ICLR 2026, arXiv 2507.12399 (row 66)।
- **আজ পড়া, আগের Need to Read (rows 67–75):**
  - [Just14] R. Just et al., "Are Mutants a Valid Substitute for Real Faults in Software Testing?" ESEC/FSE 2014 (row 67)।
  - [EvalPlus] J. Liu, C. S. Xia, Y. Wang, L. Zhang, NeurIPS 2023, arXiv 2305.01210 (row 68)।
  - [Cai] X.-Q. Cai et al., "Reinforcement Learning with Verifiable yet Noisy Rewards under Imperfect Verifiers," arXiv 2510.00915 (row 69)।
  - [BugGen] S. Jasper et al., arXiv 2506.10501 (row 70)।
  - [VeriBugBench] X. Meng et al., arXiv 2609.18022 (row 71)।
  - [Manheim] D. Manheim, S. Garrabrant, "Categorizing Variants of Goodhart's Law," arXiv 1803.04585 (row 72)।
  - [Zhuang] S. Zhuang, D. Hadfield-Menell, "Consequences of Misaligned AI," NeurIPS 2020, arXiv 2102.03896 (row 73)।
  - [Weaver] J. Saad-Falcon et al., NeurIPS 2025, arXiv 2506.18203 (row 74)।
  - [VeriThoughts] P. Yubeaton et al., NeurIPS 2025 Datasets and Benchmarks, arXiv 2505.20302 (row 75)।
