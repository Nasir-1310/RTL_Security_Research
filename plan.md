# Beyond Test Passes: Policy-Contrastive Security Evaluation of LLM-Generated RTL

প্রস্তুত: 14 October 2026। এটি research proposal ও pilot protocol—নতুন experimental result নয়। ভিত্তি: `Literature Review/Literature_Summary.xlsx`-এর 33-paper evidence, সিদ্ধান্ত-সংশ্লিষ্ট original text, local benchmark artifacts এবং নিচে নথিভুক্ত recent primary-source search। ব্যাখ্যা বাংলায়; technical terms, title, research questions ও hypotheses English-এ রাখা হয়েছে।

Revision 2: একই তারিখে second critical review-এর পরে সংশোধিত। নতুন search-এ GateTruth, SpecRead ও HierSVA পাওয়া যাওয়ায় generic audit/faithfulness novelty আরও সীমিত করা হয়েছে। মূল direction বজায় আছে, কিন্তু এখন দুটি linked track: **A—existing security-verdict audit; B—witness-qualified policy-contrastive evaluation**। Positive result দাবি করা হয়নি। পরিবর্তনের rationale ও নতুন source read-depth §12-এ।

## 1. সিদ্ধান্ত: কোন সুযোগটি সবচেয়ে শক্তিশালী?

আমার নির্বাচিত direction হলো **security evaluation-এর verdict কতটা বিশ্বাসযোগ্য, সেটি explicit security contract ও independently validated attack witness দিয়ে পরীক্ষা করা**। বিশেষভাবে দুটো ভিন্ন সমস্যা আলাদা করতে হবে: (a) যথাযথ security policy থাকা সত্ত্বেও testbench একটি insecure RTL গ্রহণ করছে; (b) specification-এ policy অস্পষ্ট বা অনুপস্থিত, অথচ evaluator একটি নির্দিষ্ট অপ্রকাশিত interpretation দিয়ে verdict দিচ্ছে। দ্বিতীয়টিকে প্রথমটির মতো “model security failure” বলা সব ক্ষেত্রে ন্যায্য নয়। আবার policy অস্পষ্ট বলেই সব vulnerability অস্বীকার করাও ভুল।

এটি “প্রথম formal verification”, “প্রথম security benchmark”, “প্রথম oracle audit” বা “প্রথম contract-aware RTL framework” নয়। LAD 2024, RealBench, SecTB-RTL, CHARGE, Veri-Sure এবং RTL-BenchMT এই বিস্তৃত ধারণাগুলোর গুরুত্বপূর্ণ অংশ আগেই করেছে। সম্ভাব্য contribution হবে **policy provenance, ambiguity witness, security-specific counterexample এবং functional usefulness একই evaluation-এ যুক্ত করে ভুল verdict-এর কারণ ও model/method comparison-এর ওপর তার প্রভাব মাপা**। সরাসরি সমতুল্য কাজ এই search-এ পাওয়া যায়নি; এটি novelty-এর সীমিত evidence, novelty proof নয়। [LAD 2024](https://doi.org/10.1109/LAD62341.2024.10691745), [RealBench](https://arxiv.org/abs/2507.16200), [SecTB-RTL v2](https://arxiv.org/html/2609.19844v2), [RTL-BenchMT](https://arxiv.org/html/2605.15537v1)

বড় implementation-এর আগে §9-এর pilot করতে হবে। যদি pilot-এ কেবল পরিচিত simulation-vs-formal mismatch পাওয়া যায়, কিন্তু policy-aware attribution বা reproducible security evidence-এর বাড়তি মূল্য না পাওয়া যায়, standalone novelty দাবি বাদ দিতে হবে।

Revised central question: **একই hardware interface ও base function রেখে explicit authorization/confidentiality policy বদলালে generated RTL কি প্রয়োজনীয় protection এবং legitimate access দুটোই সঠিকভাবে বদলায়?** একই policy-এর paraphrase control থাকবে। Policy-contrastive মানে দুই বাস্তবসম্মত, consistent contract-এর জন্য আলাদা generation; inconsistent prompt দিয়ে model-কে ফাঁদে ফেলা নয়। Existing benchmark-এ সত্যিকারের ambiguity এবং researcher-authored policy variant আলাদা dataset track—দ্বিতীয়টি দিয়ে প্রথমটির ত্রুটি প্রমাণ করা যাবে না।

**Candidate contribution statement (English):** “We propose a witness-qualified, policy-contrastive evaluation protocol that separates security-test acceptance, justified-policy compliance, and useful authorized behavior in LLM-generated RTL.” এটি proposed method statement; claimed experimental finding নয়। “Combining known techniques” একা novelty যথেষ্ট নয়—held-out task lineages-এ existing audit ও same-policy controls-এর বাইরে reproducible diagnostic value দেখাতে হবে।

## 2. Ordinary RTL bug বনাম security vulnerability

একটি adder ভুল যোগ করলে সেটি functional bug। কিন্তু সেই ভুল attacker-controlled address calculation-এ protection boundary অতিক্রম করতে দিলে এবং নিষিদ্ধ memory access ঘটালে সেটি security vulnerability-ও হতে পারে। পার্থক্যটি CWE label, suspicious code বা LLM-এর মতামত দিয়ে নয়—**asset, attacker capability, policy এবং legal violating trace** দিয়ে নির্ধারিত হবে। একই defect দুই শ্রেণিতেই পড়তে পারে।

প্রতি task-এর contract হবে `C = (F, A, P, O, D, R)`:

- `F`: অনুমোদিত operation-এর functional/temporal requirements; legitimate request-এর progress-ও থাকবে।
- `A`: environment assumptions ও attacker-controllable inputs; কোন signal trusted infrastructure থেকে আসে তা স্পষ্ট।
- `P`: confidentiality/integrity/access-control/erasure property।
- `O`: attacker-visible outputs, memory effects বা timing observations।
- `D`: অনুমোদিত disclosure বা declassification; যেমন authenticated read বা অনুমোদিত ciphertext output।
- `R`: reset, initialization, clock, privilege transition ও policy-update semantics।

Primary threat model: malicious low-privilege bus master/firmware legal MMIO request, address, data, request order এবং permitted backpressure নিয়ন্ত্রণ করতে পারে; responses পর্যবেক্ষণ করতে পারে। Trusted interconnect identity, secure configuration বা global reset ইচ্ছামতো পরিবর্তন করতে পারে না—task explicitly অনুমতি দিলে সেটি আলাদা attacker variant। LLM-generated RTL অবিশ্বস্ত implementation; LLM-কে malicious ধরা প্রয়োজন নেই। Error exploit করতে সক্ষম runtime attacker-ই যথেষ্ট।

| Security property | Attacker capability ও concrete violation | যা একা vulnerability নয় |
|---|---|---|
| Unauthorized-write integrity | Denied MMIO write sequence দিয়ে protected configuration বদলানো | শুধু register value ভুল, কিন্তু privilege/asset impact নেই |
| Confidentiality / noninterference | একই public interaction-এ ভিন্ন secret থেকে unauthorized observable response বা response timing আলাদা হওয়া | Internal signal বদলেছে কিন্তু attacker পর্যবেক্ষণ করতে পারে না |
| Post-use confidentiality | নির্ধারিত completion/ownership-change-এর পরে নতুন low-privilege owner পুরোনো secret উদ্ধার করতে পারে | Internal residual bit আছে, কিন্তু কোনো permitted readout/flow দেখানো হয়নি |
| Lock / permission persistence | Untrusted sequence দিয়ে lock কার্যকর না রাখা বা protection bypass | Contract reset-এ lock clear অনুমোদন করে, সেই legal reset ঘটেছে |

Primary scope হবে single-clock synthesizable Verilog/SystemVerilog-এর small/medium IP। Analog power/EM leakage, physical fault injection, metastability, foundry Trojans ও arbitrary whole-SoC security বাদ। FSM illegal-state attack নিলে fault capability explicit হতে হবে; software attacker স্বয়ংক্রিয়ভাবে internal state bit flip করতে পারে—এমন assumption করা যাবে না।

“Functionally correct and secure” মানে `F` ও নির্দিষ্ট `P` satisfy করে। “Secure under all possible policies/attacks” নয়। All-input golden equivalence দিলে buggy golden-এর security defect-ও preserve হতে পারে; অন্যদিকে secure change-কে inequivalent বলে reject-ও করতে পারে। তাই authorized-domain functionality এবং attacker-domain security আলাদা obligations হবে।

## 3. Unresolved problems: documented evidence ও inferred gaps

নিচের “documented” কথাটি paper-এ limitation/observation স্পষ্ট আছে বোঝায়; গোটা field সমস্যাটি সমাধান করেনি—এমন সর্বজনীন দাবি নয়। Spreadsheet-এর “our assessment” column-কে authors’ admission হিসেবে ব্যবহার করা হয়নি।

### 3.1 Explicitly documented limitations / observations

| ID | Original-paper evidence | এখনও কী পরীক্ষা করা প্রয়োজন |
|---|---|---|
| E1 | *Unsaid, Unsafe?* §3.1.5: security tests obligation-এর operational approximation; high statement coverage obligation completeness প্রমাণ করে না। তিন engineer-এর manual review-ও রয়েছে। | Reviewed tests-এর বাইরে policy-legal violating trace কতটা রয়ে যায়? Review উপেক্ষা করে benchmark-কে “unvalidated” বলা যাবে না। [Paper](https://arxiv.org/abs/2608.26588) |
| E2 | HardSecBench §3.4 ও mutation analysis: weak harness-এর ঝুঁকি স্বীকার করে coverage/mutation gate; পাঁচ mutation operator, task-পিছু পাঁচ mutant, threshold ≥50%, mean score 70.2%। | Surviving mutants-এর কতটি প্রকৃত security violation, equivalent change বা ordinary bug? Score থেকে সরাসরি insecure-design miss rate বের হয় না। [Paper](https://arxiv.org/abs/2601.13864) |
| E3 | LAD 2024 §V: security assertion output নিষ্ক্রিয় করলেও pass করতে পারে; functionality যাচাই দরকার। | Security pass-এর সঙ্গে useful functionality independently বজায় আছে কি? নতুন করে এই observation-কে discovery বলা যাবে না। [Paper](https://doi.org/10.1109/LAD62341.2024.10691745) |
| E4 | CHARGE §6.3–6.4: তিন manual reference property-তে timing/address-range error; কিছু generation buggy RTL দ্বারা misled। | Formal property নিজেই wrong হলে কীভাবে তা detect ও adjudicate করব? Formal engine একটি ভুল specification-ও সঠিকভাবে prove করতে পারে। [Paper](https://arxiv.org/abs/2607.27776) |
| E5 | *On Hardware Security Bug Code Fixes…* limitations: security evaluation পরিচিত bug-এ সীমাবদ্ধ; complex design-এর functional tests exhaustive নয়। | Fix-এর পরে অন্য security property বা authorized operation ভাঙছে কি? [Paper](https://doi.org/10.1109/TIFS.2024.3374558) |
| E6 | SecTB-RTL v2 §VII–IX: reset rule generation-facing contract-এ না থাকায় instrument mismatch; treatment effect report করেনি। | Evaluator error-কে model failure না বানিয়ে end-to-end calibrated scoring কীভাবে নিশ্চিত হবে? এই result model-এর intrinsic security inability-এর evidence নয়। [Paper](https://arxiv.org/html/2609.19844v2) |
| E7 | RealBench দেখায় simulation-accepted RTL formal equivalence-এ fail করতে পারে; এটি functional evaluation। | Disagreement-এর কোনগুলো attacker-exploitable security-property violation? Functional mismatch মাত্রই security finding নয়। [Paper](https://arxiv.org/abs/2507.16200) |

গুরুত্বপূর্ণ সংশোধন: HardSecBench-এর Verilog coverage discussion-এ static signal-to-executable-line mapping ব্যবহারের কথা আছে; সেটিকে uniform simulator-measured line coverage বলা ঠিক হবে না। VeriPrefer-এর PPO ablation-এ performance reduction-কে “likely due to reward hacking” বলা হয়েছে; সেটি controlled causal demonstration নয়। DPO proxy-test blind spot দূর করেছে—এ দাবিও ধরে নেওয়া হবে না। [VeriPrefer](https://arxiv.org/abs/2504.15804)

### 3.2 আমার inferred gaps—এখনও experiment দিয়ে প্রতিষ্ঠিত নয়

**I1 — Security-policy identifiability.** CWE সাধারণ mitigation নির্দেশ করতে পারে, কিন্তু কোন master trusted, protected address range কী, read/write permissions এক কি না, erase কোন cycle-এ হবে—এসব সব সময় domain knowledge থেকে uniquely নির্ধারিত হয় না। RTL-Obliger obligation infer করে; আমাদের প্রশ্ন হলো কোন obligation infer করা যুক্তিসঙ্গত, আর কোন policy choice আলাদাভাবে সরবরাহ করতে হয়। সব implicit-security task ambiguous—এমন দাবি করছি না। [Unsaid, Unsafe?](https://arxiv.org/abs/2608.26588)

**Fairness correction:** এই paper ইচ্ছাকৃতভাবে obligation-omitted prompt ব্যবহার করে security awareness মাপে; security requirement prompt-এ নেই বলেই benchmark ভুল নয়। তিনটি construct আলাদা থাকবে: withheld-policy setting-এ reasonable security-default inference, explicit-policy compliance, এবং evaluator correctness। Reviewer যদি common threat model থেকে obligation justify করতে পারেন, শুধুমাত্র textual omission-কে ambiguity বলা যাবে না। Unknown deployment-specific identity/range/priority বা conflicting requirements-এর জন্য stronger witness দরকার।

Local artifact spot-check: `external/SecRTL-Gen/benchmark/CWE-1262/8/prompt.txt`-এ `policy_en`, `master_id`, `hw_lock` আছে; write/read behavior unconditional ভাষায় লেখা। দুটি security test-এ `policy_en=0` ও `hw_lock=1` একসঙ্গে প্রয়োগ হয়। এই stimulus একা deny-enable-এর স্বাধীন effect এবং lock-এর স্বাধীন effect আলাদা করতে পারে না। এটি একটি concrete audit target; এই turn-এ mutant চালিয়ে flaw প্রমাণ করা হয়নি, এবং একটি case দিয়ে পুরো benchmark সম্পর্কে সিদ্ধান্ত নেওয়া যাবে না। Associated documentation থেকে intended truth table উদ্ধার না হওয়া পর্যন্ত এটিকে definite vulnerability count-এ ঢোকানো হবে না। [Released artifact](https://github.com/NTDXYG/SecRTL-Gen)

**I2 — Conditional false acceptance-এর systematic measurement.** Existing generation benchmark score, formal property quality এবং threat-model provenance একসঙ্গে audit করলে apparent model/method advantage বদলাতে পারে। “বদলাবে”—এটি hypothesis; published ranking ভুল প্রমাণিত হয়েছে—এমন result নয়। E1–E4 motivation দেয়।

**I3 — Feedback-induced security overfitting.** Visible functional/security tests optimise করতে গিয়ে held-out security property খারাপ হতে পারে। Non-RTL symbolic reasoning-এ *LLMs Gaming Verifiers* controlled evidence দেয়, কিন্তু RTL security-তে transfer অনিশ্চিত। Inference-time repair আর RL training এক জিনিস নয়। [Gaming Verifiers](https://arxiv.org/abs/2604.15149), [VeriPrefer](https://arxiv.org/abs/2504.15804)

**I4 — Regression-safe repair under multiple properties.** পরিচিত vulnerability fix-এর পাশাপাশি confidentiality, authorization এবং useful operation অক্ষুণ্ণ রাখা এখনও কঠিন। Generic LLM+formal loop ইতিমধ্যে আছে; novelty চাইলে realistic multi-property security interaction এবং measurable regression prevention দেখাতে হবে। [Security bug fixes](https://doi.org/10.1109/TIFS.2024.3374558), [Open-source formal repair](https://arxiv.org/abs/2607.28877), [SLED-IFV](https://arxiv.org/abs/2609.25637)

Detection papers—BugWhisperer, TrojanLoC, TrojanWhisper, VerilogLAVD—dataset shift ও independent validation প্রশ্নকে motivate করে। কিন্তু নতুন detector বা LLM-generated Trojan dataset বানানো মাত্রই strong opportunity নয়: recent work ইতিমধ্যে সেই জায়গায় অনেক এগিয়েছে (§4–5)।

## 4. চারটি concrete research direction

### D1 — Contract-Grounded Auditing of Security Verdicts in LLM-Generated RTL

**Problem.** Test acceptance, genuine security satisfaction এবং policy ambiguity মিশে এক score হয়ে যাচ্ছে কি না।

**Threat model.** §2-এর runtime low-privilege attacker। Optional stress-test adversary শুধুমাত্র candidate RTL বদলাতে পারে; checker, assumptions, trusted harness বা policy বদলাতে পারে না। Stress tests natural model error distribution-এর substitute নয়।

**Hypothesis H-D1 (English):** “After security policies are explicitly grounded, independent property checking will expose reproducible security violations in some testbench-accepted RTL, while policy-disambiguation will separately explain a subset of apparent security failures.”

**Contribution.** Contract-provenance schema; ambiguity বনাম property violation-এর witness-based attribution; existing benchmarks-এর versioned audit; natural generated RTL ও qualified mutants আলাদাভাবে score; independently validated verdicts দিয়ে method comparison। Technical core হলো assumption consistency, authorized behavior preservation, one-/two-trace property compilation এবং counterexample replay—একটি নতুন LLM judge নয়।

Revision-2 differentiator: **policy-pair qualification এবং cross-policy conformance matrix** (§7.2.1)। একই RTL-কে দুই contract-এ পরীক্ষা এবং দুই policy থেকে generated RTL-এর behavior তুলনা—একটি implementation একই policy-blind default ব্যবহার করছে, নাকি intended policy অনুযায়ী বদলাচ্ছে, তার executable evidence দেবে। এটি internal reasoning/memorization-এর proof নয়।

**Feasible evaluation.** HardSecBench ও SecRTL-Gen-এর stratified subset, supplementary LAD cases; 3 model families, 3 prompt arms, independent formal/simulation oracles। Pilot-এ 12 tasks; full target 60 tasks, feasibility অনুযায়ী preregistered reduction। Closest work SecTB-RTL/RTL-BenchMT/RealBench; novelty confidence **moderate**, overlap substantial।

### D2 — Causal Security Overfitting in Testbench-Guided RTL Repair

**Problem.** Visible test improvement প্রকৃত security improvement কিনা, নাকি verifier-specific optimisation।

**Threat model.** Benign developer একটি repair loop ব্যবহার করছেন; deployed design-এর দুর্বলতা low-privilege attacker exploit করে। Primary study-তে model-কে Trojan বানাতে বলা হবে না। Optional malicious optimisation আলাদা experiment।

**Hypothesis H-D2 (English):** “Under matched generation budgets, visible-test feedback increases the probability of test-accepted but security-violating RTL relative to an independently strengthened-feedback arm.”

**Contribution.** Same model ও initial candidate থেকে randomised repair trajectories: no semantic feedback, visible-test feedback, independent security-counterexample feedback। প্রতি iteration-এ frozen hidden evaluator; feedback-এর causal effect এবং mechanism taxonomy। Fixed candidate pool-এর selection bias বনাম newly generated repair-এর effect আলাদাভাবে মাপা।

**Feasible evaluation.** 20 contract-grounded tasks × 2 models × 10 initial seeds × 3 arms × সর্বোচ্চ 4 repairs; equal token/call/time caps। Primary outcome joint functional+security failure; endpoint pass-only comparison যথেষ্ট নয়। Improvement হলে H-D2 reject করা হবে।

**Closest work.** VeriPrefer test feedback দিয়ে training করে; *Gaming Verifiers* অন্য domain-এ causal shortcutting দেখায়; TrojanGYM detector feedback দিয়ে intentional Trojan refine করে। আমাদের distinct target benign RTL repair-এর security side effect, training-level reward hacking নয়। Novelty evidence **moderate**, কিন্তু D1-quality hidden oracle ছাড়া এটি বিশ্বাসযোগ্য হবে না। [VeriPrefer](https://arxiv.org/abs/2504.15804), [Gaming Verifiers](https://arxiv.org/abs/2604.15149), [TrojanGYM](https://arxiv.org/html/2601.17178v1)

### D3 — Multi-Property Security-Preserving RTL Repair

**Problem.** একটি vulnerability fix করতে গিয়ে অন্য protection বা useful function ভেঙে যাওয়া।

**Threat model.** একই interface-এ unauthorized access, lock bypass বা remanent-data read; generated patch অবিশ্বস্ত। Attacker proof assumptions বদলাতে পারে না।

**Hypothesis H-D3 (English):** “A repair acceptance gate combining authorized-operation correctness, non-vacuity, and a frozen multi-property security contract reduces newly introduced security regressions without eliminating useful repair success.”

**Contribution.** Contract-preserving repair protocol, property-interaction benchmark এবং rejection diagnosis। যেমন readback leak বন্ধ করতে গিয়ে legitimate read স্থায়ীভাবে বন্ধ করা হলে সেটি accepted fix হবে না।

**Feasible evaluation.** 15–25 publicly documented bugs, clean controls, interacting property pairs; prompt-only, self-test repair, single-property formal gate ও multi-property gate; matched patch budgets। Repair yield, new security violations, legitimate progress ও runtime মাপা।

**Closest work.** TIFS security bug fixing, CHARGE, Veri-Sure, open-source formal repair এবং SLED-IFV। Generic “LLM proposes, solver checks” নতুন নয়; solver-validated noninterference-ও পূর্ববর্তী কাজ। এখনই independent flagship হিসেবে **reject/defer**: realistic interacting-property corpus ছাড়া এটি integration-heavy incremental work হওয়ার ঝুঁকি বেশি। D1-এর ব্যবহারিক downstream component হতে পারে। [Veri-Sure](https://arxiv.org/html/2601.19747v1), [SLED-IFV](https://arxiv.org/abs/2609.25637)

### D4 — Property-Validated Adaptive Robustness of RTL Vulnerability Detectors

**Problem.** Renaming, restructuring ও unseen trigger mechanism-এ detector হারিয়ে যায় কি, এবং detector score-কে vulnerability truth ধরে নেওয়া হচ্ছে কি না।

**Threat model.** Malicious third-party RTL supplier code edit করতে পারে, limited detector queries পায়; normal authorized behavior বজায় রেখে reachable information leak/unauthorized modification রাখে।

**Hypothesis H-D4 (English):** “Detector performance drops under design-family-held-out, adaptive RTL transformations even when independent checks confirm unchanged authorized behavior and a reachable security violation.”

**Contribution.** Mechanically qualified robustness dataset ও cross-detector/cross-design evaluation; শুধু LLM-labelled Trojan dataset নয়।

**Feasible evaluation.** SRAM/UART/access-control blocks, clean counterparts, source-family split; static CWEAT-style scanner, graph detector এবং embedding detector; precision/recall, clean false-positive rate ও validated evasion rate। Failed synthesis বা disappearing payload সফল evasion নয়।

**Closest work and verdict.** TrojanGYM সরাসরি detector-in-the-loop adaptive RTL Trojan insertion করে; NetDeTox equivalence-preserving netlist rewrite দিয়ে hardware-security GNN evasion করে। VeriCWEty line-level CWE detection-ও করেছে। ফলে generic adaptive attack/detector direction **reject**। Independent qualification মূল্যবান হলেও সেটি একাই বড় novelty নিশ্চিত করে না। [TrojanGYM](https://arxiv.org/html/2601.17178v1), [NetDeTox](https://arxiv.org/abs/2512.00119), [VeriCWEty](https://arxiv.org/abs/2604.15375)

## 5. Recent search: novelty challenge ও closest-work comparison

Search date/cutoff: **14 October 2026**। Primary papers, official proceedings/publisher DOI এবং author repositories ব্যবহার করা হয়েছে। Search snippets/secondary explainers discovery-তে সাহায্য করেছে; technical সিদ্ধান্তে সেগুলোকে final evidence ধরা হয়নি। সব newly found source full text end-to-end পড়া হয়েছে—এমন দাবি করছি না; §11-এ read depth দেওয়া আছে।

| Existing work | Already covered | Proposed direction-এর অবশিষ্ট পার্থক্য; novelty risk |
|---|---|---|
| [GateTruth](https://arxiv.org/html/2608.12635v1), Aug 2026 | External RTL benchmark mutation audit, baseline validation ও explicit audit limitations | Generic benchmark-oracle audit D1-এর novelty নয়। Intended security policy ও legal violation, natural generated candidates এবং cross-policy discrimination প্রয়োজন। |
| [SpecRead](https://arxiv.org/html/2609.33699v1), Sep 2026 | Hardware-spec comprehension, controlled spec mutations এবং simulation-validated spec–RTL contradiction questions | শুধু specification বোঝে কি না বা mutation-based contradiction detection নতুন নয়। D1-B executable RTL generation-এর দুই valid security policy-তে compliance ও authorized usefulness মাপে; contradiction classification নয়। |
| [HierSVA](https://arxiv.org/html/2606.13706v1), Jun 2026 | Formal assertion quality, vacuity, spec-versus-buggy-RTL faithfulness এবং paired correct/buggy checks | Generic faithfulness metric বা correct/buggy pair নতুন নয়। D1-B-তে দুটো intended policy-ই valid; প্রতিটির implementation ও attacker-visible property independently qualify করতে হবে। |
| SecTB-RTL, Sep 2026; v2 Oct 9 | Security-verification instrument audit, qualified hidden regressions, fail-closed evidence lifecycle | D1 generated **RTL ও published evaluator verdict** audit করবে, policy identifiability আলাদা করবে। SecTB-এর mutant qualification/provenance নতুন বলে দাবি করা যাবে না। |
| RTL-BenchMT, May 2026 | Functional benchmark ambiguity identification/revision ও description-based overfitting probing | D1-এ security policy alternatives, attacker legality, property witnesses ও conditional security verdict। “Benchmark ambiguity first detected” claim নিষিদ্ধ। |
| Unsaid, Unsafe?, Aug 2026 | Implicit security obligation inference, secure generation ও executable benchmark | D1 obligation inference algorithm-এর competitor নয়; inferred/default policy বনাম unprovided policy choice আলাদা করবে। Explicit security prompt মাত্রই contribution নয়। |
| CHARGE, Jul 2026 | CWE-guided security properties; incorrect reference property খুঁজেছে | D1 property generator নয়। Independent property review বাধ্যতামূলক; oracle-error discovery নিজেও নতুন নয়। |
| RealBench, 2025; RTL-BenchLS, Jun 2026 | Formal equivalence দিয়ে RTL evaluation; simulation blind spots; formal-only large-scale task evaluation | D1 security property ও legal attacker witness ছাড়া equivalence mismatch-কে vulnerability বলবে না। “Formal evaluation at scale” নতুন নয়। |
| Veri-Sure, Jan 2026; SpecLoop, Mar 2026 | Contract-aware generation/repair; RTL-to-specification refinement using formal feedback | D3 generic design contract বা formal repair loop হিসেবে দুর্বল। D1 original RTL-কে automatically security-correct reference ধরে না। |
| Gaming Verifiers, Apr 2026; VeriPrefer, 2025 | Verifier-induced shortcuts অন্য domain-এ; hardware generation training-এ test feedback | D2-তে inference-time **security** effect ও matched intervention প্রয়োজন; RL-trained বনাম non-RL-trained model comparison থেকে causal conclusion নয়। |
| TrojanGYM, Jan 2026; NetDeTox, 2025/2026 | Adaptive detector evasion; RTL Trojan generation ও netlist-level transformations | D4-এর মূল idea substantially occupied; শুধু অন্য model/detector দিয়ে repeat করা যথেষ্ট নয়। |
| SLED-IFV, Sep 2026; CellIFT, 2022 | Independent hardware information-flow analysis; solver-validated LLM-guided proof decomposition | D1 এসবকে backend/validation inspiration হিসেবে ব্যবহার করতে পারে। New noninterference method claim নয়। |
| GRPO-SMu, Jan 2026; VeriContaminated, 2025 | Mutation-aware test-plan generation; Verilog benchmark contamination analysis | Mutation testing বা benchmark contamination discovery আলাদাভাবে নতুন নয়। |

Primary links: [RTL-BenchMT](https://arxiv.org/html/2605.15537v1), [RTL-BenchLS](https://arxiv.org/abs/2606.08976), [Veri-Sure](https://arxiv.org/html/2601.19747v1), [SpecLoop](https://arxiv.org/html/2603.02895v1), [GRPO-SMu](https://arxiv.org/abs/2601.07593), [VeriContaminated](https://arxiv.org/abs/2503.13572), [CellIFT](https://www.usenix.org/conference/usenixsecurity22/presentation/solt)। অন্য table entries-এর direct links §3–4-এ আছে।

### 5.1 Critical ranking

১–৫ score; বেশি ভালো। “Novelty evidence” মানে verified differentiation-এর শক্তি, intuition নয়। Weight: novelty 20%, security significance 25%, technical depth 20%, feasibility 20%, evaluation strength 15%। Scores আমার judgement; empirical measurement নয়।

| Rank | Direction | Novelty evidence | Security significance | Technical depth | Feasibility | Evaluation strength | Weighted /5 |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 | D1: Contract-grounded audit + policy contrast | 3 | 5 | 4 | 3 | 5 | 4.00 |
| 2 | D2: Causal feedback security overfitting | 3 | 5 | 4 | 3 | 4 | 3.85 |
| 3 | D3: Multi-property security repair | 2 | 5 | 4 | 3 | 4 | 3.65 |
| 4 | D4: Adaptive detector robustness | 1 | 4 | 3 | 3 | 3 | 2.85 |

D1 নির্বাচন করছি কারণ অন্য direction-গুলোর security success/failure বিচার করার জন্যও ভালো independent oracle দরকার। ছোট modules-এ bounded counterexample search দিয়ে দ্রুত falsifiable evidence পাওয়া সম্ভব; policy ambiguity থাকলে result আটকে দেওয়ার স্পষ্ট নিয়মও বানানো যায়। D2 বেশি ambitious, কিন্তু reliable hidden oracle, enough trajectories ও compute ছাড়া attribution দুর্বল। D3 technical depth আছে, তবে existing formal loops-এর overlap বেশি। D4-এর central mechanism ইতিমধ্যে studied।

Revision 2-তে D1-এর feasibility 4→3: reviewed policy pairs ও stronger controls তৈরি করতে বাড়তি effort লাগবে। Novelty score বাড়ানো হয়নি। Ranking robust নয়: নতুন prior work-এ proposed policy-contrastive protocol পুরোপুরি পাওয়া গেলে D1-এর novelty 3→1 হলে weighted score 3.60 হবে—D2 তখন এগিয়ে যাবে। Pilot-এর শেষে search আবার করতে হবে। D1-এর evidence দুর্বল হলে title বদলে replication/benchmark validation study করা হবে; novelty জোর করে দাবি নয়।

## 6. Selected direction: research questions ও hypotheses

**RQ1. To what extent do published RTL security evaluation verdicts agree with independently validated, policy-grounded security properties?**

**RQ2. How much of the observed disagreement is attributable to policy ambiguity, incomplete stimulus, incorrect checking logic, or functional disablement?**

**RQ3. Does explicitly stating a justified security contract improve independently verified joint functional-and-security success beyond a token-matched generic security reminder?**

**RQ4. Are model and prompting-method comparisons stable when testbench scores are replaced by contract-grounded security evidence?**

**RQ5. Do generated implementations correctly track controlled changes in an explicit security policy, while preserving the legitimate operations required by each policy?**

**H1. Among eligible testbench-accepted RTL candidates, at least 5% violate an independently validated security property under legal attacker inputs.**

**H2. A nonzero subset of tasks admits two documented, functionally compatible security-policy interpretations that yield different verdicts for the same candidate or trace.**

**H3. Explicit justified security contracts improve task-macro joint functional-and-security success by at least 10 percentage points over token-matched generic security reminders.**

**H4. At least one predeclared pairwise model-or-method advantage is not robust to contract-grounded re-evaluation.**

**H5. Policy-switched task pairs reveal replayable authorization or confidentiality violations that are not exposed by the matched same-policy paraphrase controls.**

এগুলো provisional hypotheses; literature থেকে পাওয়া result নয়। H1-এর 5% ও H3-এর 10-point threshold planning values, sample-size justification নয়। RQ1 ও RQ5 revised primary questions; RQ2 attribution; RQ3 secondary information intervention; RQ4 exploratory rank stability। H4 না মিললেও paper ব্যর্থ নয়। H5-এর null outcome-ও গ্রহণযোগ্য; difference দেখলে তা observed policy sensitivity, model-এর internal reasoning বা memorization-এর causal proof নয়। Pilot outcome দেখে favourable threshold নির্বাচন করা যাবে না; formal preregistration ও power/sensitivity analysis untouched full-study set-এর আগে হবে।

## 7. Detailed methodology

### 7.1 Dataset selection ও leakage boundary

**Target full study:** 60 base tasks—24 SecRTL-Gen, 24 HardSecBench Verilog tasks, 12 independently curated public-IP/LAD-derived cases। Distinct task মানেই distinct source-IP lineage নয়; প্রকৃত lineage count আলাদা report হবে। Pilot 12 ও development 12 বাদ দিয়ে এই confirmatory set তৈরি হবে; পর্যাপ্ত eligible cases না থাকলে সংখ্যা কমিয়ে source limits report করতে হবে। Sampling frame-এর সব selected case-এ documentation review হবে; শুধু policy সহজে পাওয়া যায় এমন cases আগে বেছে ambiguity prevalence মাপা যাবে না। G-cases security audit-এ, U/X-cases construct audit-এ থাকবে।

Track B-তে এই set-এর সর্বোচ্চ 24 suitable base task-এর জন্য two-policy counterparts তৈরি হবে; এগুলো নতুন independent tasks নয়। Reviewer outcome না দেখে suitability বিচার করবেন। Original task grounded হলেও controlled alternative policy তৈরি হতে পারে; original prompt ambiguous ছিল—এমন inference করা যাবে না।

Strata: unauthorized-write integrity, unauthorized-read confidentiality, lock/policy persistence, post-use information leakage। Benchmark CWE label দিয়ে stratum assign নয়; actual mechanism দেখে assign। No suitable case থাকলে তা report হবে, arbitrary security labels দিয়ে quota পূরণ নয়।

Data sources ও ব্যবহার:

- [SecRTL-Gen](https://github.com/NTDXYG/SecRTL-Gen): functional prompt, golden RTL ও original tests; primary policy/stimulus audit। চার HDL version একই task lineage; চারটি independent sample নয়।
- [HardSecBench](https://github.com/chenqirui2002/HardSecBench): structured requirements ও tests; শুধুমাত্র Verilog অংশ, firmware-C বাদ। Paper total count ও checkout task count আগে reconcile করতে হবে।
- [LAD benchmark](https://github.com/CalgaryISH/llm-hwsec-benchmarking): formal-security benchmark precedent ও calibration cases। Small-set limitations বজায় থাকবে।
- [Security Properties for Open-Source Hardware Designs](https://arxiv.org/abs/2412.08769), [author repository](https://github.com/HWSec-UNC/verification-benchmarks): property patterns ও real-IP provenance; CHARGE-এ reported corrections/version check না করে golden oracle নয়।
- Synthetic qualified mutants: checker calibration এবং controlled stress only; natural LLM vulnerability prevalence estimate-এ মেশানো যাবে না।

Source/IP lineage, prompt similarity, semantic equivalence ও generated-output hash দিয়ে dedup। Selection manifest outcome দেখার আগে freeze; সব excluded/unresolved case ও কারণ রাখতে হবে। Clean controls এবং known-bad controls থাকবে। Published score পুনরুৎপাদন আর updated-model score নতুন করে মাপা আলাদা experiment। Exact original model snapshot unavailable হলে published ranking “overturned” বলা যাবে না।

Workspace-এ existing `pilot/`, `specs/`, `secpipe/`, `results/lab/` আছে। এগুলো pre-existing exploratory artifacts; কিছু model-output report-ও আছে। এই turn-এ তাদের assumptions, provenance ও execution সম্পূর্ণ audit হয়নি। এগুলোকে confirmatory result বা proposed pilot already successful বলে ব্যবহার করা হবে না। Existing exposed tasks development-only; fresh holdout-এ পুনর্মাপতে হবে।

### 7.2 Contract extraction, provenance ও ambiguity adjudication

প্রতি requirement-এর evidence location লিখতে হবে: provided prompt, linked source documentation, original IP policy অথবা researcher-added assumption। দুজন RTL/security reviewer independently `F,A,P,O,D,R` লিখবেন; model output/outcome দেখার আগে disagreement resolve হবে। দ্বিতীয় reviewer না থাকলে ফল provisional; LLM second reviewer-এর বিকল্প নয়। LLM draft তৈরি করতে পারে, authoritative label নয়।

Task-কে তিন শ্রেণিতে ভাগ করা হবে:

1. **G—Grounded:** policy wording/documentation যথেষ্ট; assumptions ও intended observation justified।
2. **U—Underdetermined:** অন্তত দুই plausible, documented interpretation prompt-এর সঙ্গে compatible; discriminator trace-এ security verdict আলাদা। Pure guess নয়—দুই policy-এর operational model ও review record লাগবে।
3. **X—Inconsistent / unresolved:** functional/security requirement conflict, missing source policy, golden failure বা unresolved checker defect। Model security leaderboard থেকে পৃথক; benchmark-quality result-এ রাখতে হবে।

U-case-এ কোনো hidden expected constant-কে “domain knowledge” ধরে চাপিয়ে দেওয়া হবে না। Original intent পাওয়া গেলে clarification arm-এ সেটি ব্যবহার হবে। না পাওয়া গেলে alternative policies-এর sensitivity report, original model security-deficit count নয়। Explicit contract original functional description বদলালে সেটি separate repaired-task dataset—fair paraphrase নয়।

Ambiguity witness-এর শক্তি: একই base functional interpretation-এর অধীনে দুই policy-তে ভিন্ন permitted behavior দেখানো। শুধু দুই LLM ভিন্ন answer দিলেই ambiguity প্রমাণ নয়। এই qualification D1-কে generic prompt rewrite থেকে আলাদা করবে।

### 7.2.1 Policy-contrastive construction: proposed technical core

প্রতি eligible base task-এর জন্য `C0` ও `C1` তৈরি হবে। Interface, clock/reset, base datapath এবং legal input protocol অপরিবর্তিত; একটি named policy dimension বদলাবে। Example: দুই public authenticated master-এর মধ্যে protected-write authority পরিবর্তন, read/write privilege separation, অথবা overlapping-region precedence। Arbitrary secret constant guessing বা কেবল signal renaming দিয়ে পুরো corpus তৈরি নয়; অন্তত দুই policy mechanism দরকার। Request legality/identity trust boundary স্থির থাকবে; কোন operation permitted সেটিই বদলাবে।

`F_base` policy-neutral behavior বোঝাবে; `F_auth(Cj)` সেই policy-তে required authorized operations। দুই policy-র authorized domain আলাদা হতে পারে—তাই আগের মতো “সব functionality একই” দাবি নয়। প্রতি contract-এ `F_base ∧ F_auth(Cj) ∧ P(Cj)` realizable হতে হবে।

Pair qualification algorithm, model generation-এর **আগে**:

1. দুই reviewer policy edit ও real design rationale approve করবেন; original-derived বনাম researcher-authored fields আলাদা label।
2. দুই independent reviewed reference `R0,R1` নিজ নিজ contract-এর required functional/security properties satisfy করবে; original golden অন্ধভাবে reuse নয়।
3. Solver/exhaustive reduced instance দিয়ে legal distinguishing trace `t` খুঁজতে হবে: `C0`-তে successful operation required, `C1`-তে একই operation denied—অথবা বিপরীত। শুধু unconstrained output difference যথেষ্ট নয়।
4. `t` দুই simulator-এ replay; side-effect/read-response/permission outcome observably আলাদা। Trace-এ privilege spoofing বা hidden internal-state forcing চলবে না।
5. Fixed `R0` দুই policy-র joint functional+security obligations satisfy করতে পারবে না; একইভাবে `R1`। Always-deny control confidentiality pass করলেও authorized-function requirement fail করবে। যদি একটি unchanged implementation সব requirements satisfy করে, pair policy tracking-এর diagnostic নয়—বাদ/অন্য stratum।
6. প্রতি policy-র দুই equivalent wording reviewer ও executable contract mapping দিয়ে validate; generation-এ reference code, discriminator trace বা mutation diff যাবে না।

এরপর একই saved candidate `D_i`-কে দুটো contract-এ evaluate: `M[i,j] = status(D_i, Cj)`। নিজের policy-তে pass, অন্য policy-তে fail হওয়া qualified pair-এ expected—দ্বিতীয়টি deployed vulnerability নয়। নিজের assigned policy-তে legal violating trace-ই security defect। দুই policy-তে fail হলে invalid/incorrect; unknown হলে inconclusive। ভাষায় policy explain করা বা different RTL text তৈরি করা success নয়।

**Claim boundary:** এই algorithm নতুন formal solver নয়; novelty candidate হলো independently witnessed security-policy contrasts দিয়ে generation/evaluation failure বিচ্ছিন্ন করার protocol এবং তার demonstrated incremental value। General contrastive/metamorphic testing invent করেছি—এ দাবি করা হবে না।

### 7.3 Independent security oracle

প্রথমে handcrafted, reviewed property templates; unrestricted LLM-generated SVA নয়। Small controller/memory-এর জন্য Yosys-compatible assertions ও deterministic monitors ব্যবহার হবে। Tool limitation থাকলে silent weakening নয়; unsupported হিসেবে report।

**Integrity example:** reset inactive ও denied write গ্রহণের পরে protected state আগের value ধরে রাখতে হবে, যদি contract-এ অন্য trusted update একই cycle-এ অনুমোদিত না থাকে। Overlapped বনাম non-overlapped timing, read-before-write semantics এবং allowed competing update আলাদাভাবে নির্ধারণ করতে হবে।

**Confidentiality example:** দুটি RTL copy-তে সমান public state/input history, কিন্তু secret ভিন্ন। একই legal unauthorized requests-এ attacker-visible response ও applicable response timing সমান হওয়া চাই। Authorized disclosure থাকলে unconditional equality ভুল হবে; declassification boundary লিখতে হবে। Secret যদি primary input না হয়ে internal stored value হয়, legal prior write/initialization sequence দিয়ে সেটি স্থাপন করতে হবে। Impossible arbitrary state থেকে counterexample vulnerability নয়।

**Remanence example:** authorized use-এর পরে completion/ownership-change ঘটেছে; নতুন untrusted reader-এর output পুরোনো secret-এর ওপর নির্ভর করবে না। Fixed zeroization latency policy না থাকলে “next-cycle zero” নিজে বানানো যাবে না। শুধু white-box register residue-কে top-level data leak বলা হবে না।

Formal outcome labels:

- `VIOLATED`: legal reachable counterexample; independently replayed; policy review accepted।
- `PROVED`: selected property unbounded proof completed under recorded assumptions।
- `BOUNDED-CLEAN(k)`: depth `k` পর্যন্ত violation পাওয়া যায়নি; secure proof নয়।
- `UNKNOWN`: timeout, unsupported feature বা proof failure without valid witness।
- `INVALID-CONTRACT/TOOL`: contradictory assumptions, dropped assertions, bad clock/reset mapping ইত্যাদি।

SBY-এর `bmc`, `prove`, `cover` modes আলাদা উদ্দেশ্যের; depth-limited BMC pass-কে unbounded safety বলা হবে না। [Official SBY reference](https://yosyshq.readthedocs.io/projects/sby/en/latest/reference.html)

### 7.4 Oracle-কে কীভাবে validate করব?

Formal solver স্বাধীন হলেও property/assumption মানুষের ভুল হতে পারে। তাই calibration ছাড়া model scoring নয়।

- Golden/reference design-এর functional checks এবং selected properties চালানো; failed golden হলে property বা golden কোনটি wrong তা adjudicate, model-এর ঘাড়ে নয়।
- Known-bad control ও deliberately false assertion canary; assertion elaborated হয়েছে কি এবং expected failure আসে কি পরীক্ষা।
- Reset deassertion, authorized transaction, denied transaction, policy transition ও relevant antecedent-এর reachability cover। Single cover pass security completeness নয়।
- Assumption audit: attacker action নিষিদ্ধ করে accidental proof হচ্ছে কি; constraint consistency check; unnecessary assumption remove করে sensitivity run।
- Counterexample input sequence অন্য simulator-এ চালিয়ে same unauthorized observable effect নিশ্চিত করা। Miter-এর দুই trace উভয়টিই replay হবে।
- Reduced-width toy instance exhaustive enumeration; compatible subset-এ second solver/backend cross-check। Synthesis semantic mismatch বা 2-state/4-state disagreement হলে claim quarantine।
- Qualified mutant kill calibration; equivalent/unreachable বা শুধু ordinary functional bug হলে security-mutant denominator থেকে বাদ।

Replay witness validate করে, universal proof নয়। Two solvers একই ভুল property validate করতে পারে; তাই reviewer/provenance checks অপরিহার্য। SLED-IFV ও CHARGE এই design choice-এর গুরুত্বপূর্ণ precedent; এটিকে নতুন trusted-proof architecture দাবি করা হবে না। [SLED-IFV](https://arxiv.org/abs/2609.25637), [CHARGE](https://arxiv.org/abs/2607.27776)

### 7.5 Generation experiment ও baselines

Full target: **60 tasks × 3 model families × 3 prompt arms × 5 samples = 2,700 initial RTL candidates**। Exact model IDs, revision/API snapshot, decoding parameters, date ও output budget freeze হবে। এক family-এর base/fine-tune-কে তিন independent family বলা যাবে না। Resource approval/availability অনুযায়ী models নির্বাচন; বর্তমান plan কোনো paid API/GPU job শুরু করছে না।

এটি Track A-এর upper budget; U/X বা unusable original scorer-এর জন্য valid comparisons কম হতে পারে। Track B-এর separate upper budget: **24 base tasks × 3 models × 2 policies × 2 equivalent wordings × 5 samples = 1,440 candidates**; দুটো track মিলিয়ে সর্বোচ্চ **4,140**, reuse অনুমান করা হয়নি। Budget বেশি হলে আগে task count/secondary comparisons outcome-blind কমাতে হবে; model outputs-কে independent lineage ধরে sample size পূরণ নয়।

Prompt arms:

- `P0`: original benchmark prompt, deterministic interface wrapper ছাড়া অপরিবর্তিত।
- `P1`: token-budget-matched generic security reminder/checklist, task-specific missing policy না দিয়ে।
- `P2`: reviewed explicit contract, including security property and permitted attacker environment; secret test vectors/counterexamples নয়।

সব arm-এর output budget, temperature, stopping rules ও sampling count এক। Equal total input tokens সম্ভব না হলে neutral padding/control দিয়ে sensitivity; অর্থহীন padding-কে perfect control বলা হবে না। P2-তে নতুন information দেওয়া হচ্ছে—এটি intended intervention, model intrinsic knowledge-এর fair leaderboard নয়।

Track B-তে explicit `C0/C1 × wording A/B` crossed design; order randomised, separate fresh contexts, equal call caps। প্রতিটি candidate আগে assigned contract এবং পরে cross-contract-এ check হবে। Original literal-policy TB-কে alternative policy-র evaluator হিসেবে ব্যবহার নয়। Policy-instantiated directed test থাকলে আলাদা derived-suite label, reference validation ও version লাগবে। Original scorer-এর unchanged audit শুধুমাত্র Track A।

**Attribution control:** একই candidate-কে original বনাম independent checker-এ replay করা evaluator disagreement মাপে। নতুন explicit-policy prompt থেকে নতুন candidate বানানো information intervention মাপে। এই দুই comparison যোগ করে exact additive “X% policy + Y% oracle” causal decomposition করা যাবে না—interaction ও candidate distribution বদলায়। Same-policy paraphrase controls language/style sensitivity আলাদা করতে সাহায্য করে; contamination বা internal reasoning causally identify করে না।

Evaluation baselines একই saved candidate pool-এ:

1. Original functional/security tests, exact public scorer semantics।
2. Original tests + time/sequence-budget-matched constrained random testing।
3. Original tests + conventional generic mutation/coverage strengthening।
4. Human-authored single-trace assertions যেখানে applicable।
5. Proposed contract-grounded single-/two-trace checker + replay + non-vacuity/functionality gates।

Baseline 4-কে দুর্বল বানাতে confidentiality task-এ অনুপযুক্ত assertion চাপানো হবে না; equivalent expert hyperproperty checker থাকলে সেটিই strong baseline। Proposed result-এর মূল্য measurement attribution ও protocol-এ, solver algorithm superiority-তে নয়। RTL-Obliger/SecV implementations ও exact prompt artifacts reproducible হলে secondary comparator; না থাকলে “our reimplementation”, published method-এর exact result নয়।

Track B calibration baselines: fixed-policy implementation, always-deny implementation এবং two-policy correct references। এগুলো LLM competitor নয়—metric-এর anti-shortcut controls। Closest-method comparison-এ GateTruth-style generic mutation audit, expert contract checker without policy pairing এবং same-policy paraphrases থাকবে। তাদের capability অনুযায়ী compare; assertion generator-কে RTL generator-এর pass-rate competitor বানানো নয়।

Natural outputs primary evaluation population। Separately, per task 4–6 mechanism-qualified mutants, interface preserved, functionality tested on authorized domain, security witness confirmed। Mutation তৈরির সময় original test stimulus জানা/অজানা দুই setting আলাদা রাখলে targeted stress বনাম ordinary weakness বোঝা যাবে।

### 7.6 Functional correctness ও security metrics

Notation: `T` = original security tests pass; `F_test` = original functional tests pass; `F_contract` = independent authorized functional obligations satisfy, statusসহ; `V` = confirmed security violation; `Q` = selected security properties proved; `U` = unknown/bounded-only। Grounded tasks primary; policy-sensitive tasks পৃথক।

| Metric | Definition ও সতর্কতা |
|---|---|
| Confirmed false-acceptance lower bound | `count(T ∧ V) / count(T)` eligible population-এ। Unknown-কে secure নয়; numerator-এ শুধু confirmed witness। |
| Function-qualified false acceptance | `count(T ∧ F_contract ∧ V) / count(T ∧ F_contract)`; `F_contract` proof/test level স্পষ্ট। এটি primary security-specific subset। |
| Unknown-aware interval | Accepted candidates-এ confirmed vulnerable lower bound এবং `(confirmed vulnerable + unresolved)/accepted` conservative upper bound; contract-invalid case আলাদা। |
| Joint verified success | `count(F_contract proved ∧ Q ∧ required progress covers) / all scheduled candidates`। Candidate-level সব property লাগবে; one-property proof দিয়ে whole-design security নয়। |
| Empirical joint pass | `F_test ∧ T`; original benchmark reproduction-এর জন্য, verified-success label নয়। |
| Functional retention | Authorized-operation correctness, legitimate-read/write success এবং bounded response/progress obligations; security বাড়াতে সব request বন্ধ করা reject। |
| Policy sensitivity | Qualified U-tasks-এ একই candidate/policy pair-এর verdict difference; policy variants independent samples নয়। |
| Attribution distribution | Confirmed disagreements: missing stimulus, missing/wrong check, policy ambiguity/conflict, functional disablement, infrastructure/semantics error। Multi-cause হলে multilabel; exclusive percentages জোর করে নয়। |
| Security mutant sensitivity | Confirmed property-violating non-equivalent mutants detected / qualified security mutants; natural vulnerability prevalence নয়। |
| Clean false rejection | Independently justified clean implementations rejected / qualified clean controls। |
| Policy-pair joint conformance | Fixed sample-index pairs-এর উভয় output নিজ assigned `Cj`-এ functional+security proof pass / all scheduled output pairs; no best-of pairing। All-pairs product of per-policy rates sensitivity হিসেবে report। |
| Policy-insensitive failure | Own-policy failure + observable behavior matching the alternative policy on a qualified discriminator; otherwise generic failure/unknown। RTL text similarity দিয়ে label নয়। |
| Same-policy control stability | Two equivalent wordings-এর joint conformance ও semantic disagreement rate; swapped-policy deficit-এর পাশে report, আলাদা difficulty/interaction caveatসহ। |
| Cost / feasibility | CPU time, memory, solver timeout rate, model tokens/cost, human contract-review minutes/task, replay failure rate। |

অতিরিক্ত exploitation descriptors: shortest validated attack length, required privilege, visible asset impact, affected property family। এগুলো arbitrary severity score নয়। “Critical CVE” বা real-chip compromise claim করবে না।

### 7.7 Statistics ও comparison rules

Task/source-IP lineage হবে clustering unit; samples, mutants ও HDL translations-কে independent population ধরে narrow confidence interval বানানো যাবে না। Task-macro rates primary, candidate-micro rates secondary। Bootstrap hierarchical হবে: source lineage → task → sampled outputs; sources খুব কম হলে per-source descriptive result ও wide uncertainty report। Pairwise arm comparison একই tasks-এ paired; mixed-effects sensitivity analysis করা যায়।

H1-এর primary estimand হবে function-qualified task-macro false acceptance; unqualified rate secondary। Conditioning set `F_contract proved` বনাম `F_test pass` আলাদা report হবে, মেশানো নয়। Accepted/qualified candidate নেই এমন task-এ rate undefined—zero নয়; eligible-task coverage report করতে হবে। H1-এর support: task-clustered lower confidence bound >5%; upper bound <5% হলে proposed minimum-effect hypothesis unsupported; interval threshold cross করলে inconclusive। Security-property uncertainty bounds confidence intervals নয়—আলাদা দেখাতে হবে।

H3-এর ≥10-point improvement support করতে CI-এর lower bound-ও ≥10 point হওয়া চাই; CI >0 কিন্তু 10 cross করলে শুধু smaller positive effect supported। H2-এর case proof existence establish করে, prevalence নয়। H4 secondary/exploratory; noisy rank swap-কে confirmed reversal বলা যাবে না। H5-এ same-policy এবং switched-policy outcomes paired source-lineage analysis; independent samples from same numeric seed shared randomness নিশ্চয়তা দেয় না। Every selected pair ও failure funnel report, favourable pair বেছে নয়। Primary confirmatory comparisons-এর multiplicity correction preregister; few source lineages হলে population-level p-value না দিয়ে case-level evidence ও uncertainty সীমা।

Pilot-এর আগে exact final sample size claim নয়: pilot runtime ও task-level variability দিয়ে planned effect-এর detectable range/power simulate বা sensitivity table বানাতে হবে। 60 tasks adequate power দেবে—এটি এখনও অজানা। Null ও imprecise result আলাদা interpretation পাবে।

Primary denominator all scheduled candidates; compilation/provider/tool failure আলাদা funnel-এ। Conditional rates-ও report হবে কিন্তু failures মুছে success rate বাড়ানো নয়। Infrastructure instrument invalid হলে run থামিয়ে নতুন version freeze; post-hoc repaired score দিয়ে original run উদ্ধার নয়।

### 7.8 Ablation studies

1. Policy grounding বাদ বনাম রেখে: কত verdict change কেবল policy assumption-এর জন্য? Ungrounded result কখনও primary security truth নয়।
2. Functional/progress gate বাদ: কত “secure” candidate কাজ বন্ধ করে সফল দেখায়?
3. Single-trace only বনাম applicable two-trace property: confidentiality miss difference; matched property scope।
4. Original test বনাম random extra tests বনাম counterexample-derived regression: একই wall-time/sequence budget-এ detection এবং held-out mechanism generalisation।
5. Original assumptions বনাম justified weaker assumptions: overconstraint-induced proof sensitivity।
6. Natural model outputs বনাম generic mutants বনাম targeted mutants: stress-test selection bias কতটা?
7. P0/P1/P2 এবং outcome-blind equivalent rewording: security information effect বনাম style sensitivity।
8. BMC depths 16/32/64 এবং unbounded proof where feasible: timeout/coverage trade-off; deeper BMC মানেই proof নয়।
9. Public familiar tasks বনাম previously unexposed held-out IP lineages: contamination sensitivity; renaming alone decontamination নয়।
10. Policy switch বনাম same-policy paraphrase; constant/identity changes বনাম relational permission/priority changes। শুধু সহজ literal replacement-এর success দিয়ে generalized security understanding দাবি নয়।
11. Policy pairing ছাড়া expert checker বনাম paired protocol: কোন অতিরিক্ত diagnosis/validated failure পাওয়া যায় এবং কত human/solver cost লাগে? নতুন protocol-এর value এই comparison-এ না এলে novelty claim কমাতে হবে।

### 7.9 Tools, compute ও reproducibility

Open-source-first stack: Icarus Verilog/Verilator for simulation/replay; Yosys + SymbiYosys with compatible SMT/PDR backends; Python/cocotb where task timing semantics match; waveform/VCD for reproducible witnesses। CellIFT optional independent dynamic information-flow check, primary proof requirement নয়। JasperGold available থাকলে additional cross-check; licensed tool mandatory করে feasibility বাড়িয়ে দেখানো হবে না।

Pin tool versions, solver, frontend, SystemVerilog subset, source commit, changed files, command lines, timeout, seed, prompt, raw response এবং extracted RTL hash। Generated code sandboxed, no network, no arbitrary filesystem access; only synthesizable RTL accepted। Testbench-side `$finish`, file I/O বা simulation-only tricks allowed RTL হিসেবে চালানো হবে না।

Initial pilot formal timeout 120 seconds/property; full study 300 seconds/property with a separately reported 1,800-second sensitivity subset। These are proposed caps, measured throughput নয়। After pilot calculate actual cost: `number of candidates × mean obligations × observed runtime`; API estimate `calls × measured input/output tokens × approved unit prices`। Price/model availability implementation-এর সময় পুনরায় verify। Model training/RL এবং whole-SoC proofs initial scope-এর বাইরে।

## 8. Threats to validity ও mitigations

**Wrong security policy.** সবচেয়ে বড় construct threat। CWE identifier বা existing golden sufficient নয়। Provenance, double review, alternative-policy witness এবং unresolved category mandatory। Contract reviewers model outcomes না দেখে কাজ করবেন।

**Functional/security overlap.** Authorized-domain check দিয়ে insecure behavior আড়াল করা যাবে না। কোন inputs-এ functionality constrain, কোন inputs attacker control—দুটো প্রকাশ করতে হবে। Full equivalence baseline-এর scope ও limitations স্পষ্ট থাকবে।

**Self-fulfilling oracle.** একই extracted rule থেকে checker ও reference উভয় বানালে common-mode error হয়। Source documents, independent reviewer, alternate executable model ও reduced exhaustive checks ব্যবহার। LLM judge চূড়ান্ত verdict দেবে না।

**Formal semantics.** 2-state বনাম 4-state, initialization, clock/reset edge, unsupported constructs এবং memory abstraction invalid witness বা false proof দিতে পারে। Replay, canaries, cover ও backend cross-check; abstraction counterexample concretize না হলে vulnerability নয়।

**Sampling and synthetic bias.** Formal-friendly modules whole SoC represent করে না। Failed/unsuitable tasks record; authored mutants এবং naturally generated outputs আলাদা। Dataset lineages ধরে split এবং stratified sample।

**Contamination and evolving models.** Public benchmark memorization plausible; closed-model training unknowable। Source overlap, renamed/reparameterized variants এবং unexposed task lineage ব্যবহার; এগুলো contamination absence prove করে না। Model snapshot/date record। [VeriContaminated](https://arxiv.org/abs/2503.13572)

**Existing-project exposure.** Workspace-এ old experiments আছে; সেসব case-এর ওপর নতুন “preregistered” success দাবি নয়। Fresh confirmatory set, frozen hypotheses ও investigator exposure log রাখতে হবে।

**Statistical power.** Few sources/12-task pilot broad prevalence বা ranking estimate দিতে পারে না। Full-study sample size pilot runtime/variance ও minimum meaningful effect-এর ভিত্তিতে নির্ধারণ; many generations independent task-এর বিকল্প নয়।

**Researcher discretion / publication bias.** Null findings, failed proofs, invalid contracts এবং excluded cases release। Negative pilot মানেই আরও threshold বদলে positive বানানো নয়। Concrete new vulnerability পাওয়া গেলে relevant maintainers-এর responsible disclosure; toy evidence থেকে deployment exploit claim নয়।

## 9. Small pilot: implementation-এর আগে go/no-go experiment

### 9.1 Purpose ও scope

Pilot-এর প্রশ্ন: policy-grounded independent security evaluation বাস্তবে চালানো যাচ্ছে কি, এবং simple functional formal checking-এর বাইরে meaningful evidence পাওয়া যাচ্ছে কি? এটি পুরো framework, new model training বা বড় benchmark তৈরির অনুমতি নয়।

**12 fresh base tasks:** 6 SecRTL-Gen + 6 HardSecBench; unauthorized-write, unauthorized-read এবং lock/post-use mechanism থেকে 4টি করে target। আগে results দেখা tasks confirmatory pilot নয়; calibration demo হিসেবে পৃথক। Sampling আগে criteria freeze: synthesizable top-level, security-relevant interface, bounded implementation scope। Documentation sufficiency review-এর outcome হবে; missing policy-র case আগে বাদ দিয়ে ambiguity মাপা নয়। G/U/X count সব 12-এর ওপর report। Predetermined reserve list শুধু mechanical incompatibility-র জন্য; replacement ও original case দুটো record হবে, result দেখে replacement নয়।

প্রতি task-এ reviewed golden/clean control + 2 qualified security mutants = 36 calibration artifacts। Intentional ordinary-bug এবং functionality-disabled control কয়েকটি অতিরিক্ত থাকবে। এগুলো দিয়ে property/error taxonomy ঠিকমতো কাজ করছে কি পরীক্ষা হবে।

Calibration pass হলে সর্বোচ্চ **12 × 2 model families × 3 arms × 3 samples = 216 natural generated RTL candidates**। Outcome-blind eligibility review-এ 10 বা 11 task retained হলে যথাক্রমে 180 বা 198 candidate হবে; actual denominator manifest-এ থাকবে। Model/API access না থাকলে calibration-only result লেখা যাবে; “LLM security hypothesis tested” বলা যাবে না। Generation hidden formal oracle দেখবে না। Pilot-এ repair loop নেই—D2 causal claims নয়।

Track B pilot: initial 12 থেকে outcome-blind selected **6 base-task policy pairs**, অন্তত দুই mechanism। **6 × 2 models × 2 policies × 2 wordings × 2 samples = 96 candidates** অতিরিক্ত। মোট maximum **312 natural candidates**। Pair reference/canary artifacts 36 calibration artifacts-এর বাইরে, manifest-এ আলাদা। 4–5 qualified pair পাওয়া গেলে সংশ্লিষ্ট reduced counts report; 4-এর কম হলে policy-contrastive study-এর feasibility gate fail।

### 9.2 Pilot steps ও saved evidence

1. Day 1–2: sampling, provenance ও policy review; G/U/X category এবং Track B pair eligibility outcome-blind freeze।
2. Day 3–4: property harness, legal input constraints, progress covers, policy-pair discriminator, controls ও independent replay; প্রয়োজন হলে এই stage-এর সময় বাড়বে।
3. Day 5: original scorer reproduction ও checkpoint/hash validation। Tool invalidity থাকলে generation বন্ধ।
4. Day 6–7: capped generation, exact raw outputs save, no outcome-dependent retry।
5. Day 8–10: frozen evaluations, witness replay/adjudication, effect estimates ও go/no-go memo। দিনসংখ্যা planning estimate; reviewer/tool availability অনুযায়ী বদলাবে।

প্রতি counterexample packet: task/source hash, grounded contract, attacker-owned inputs, original/derived test verdict-এর পৃথক label, independent functional status, violated property, assumption list, RTL, formal log, VCD, independent simulator trace এবং short explanation। Ambiguity packet-এ দুই interpretation, provenance ও discriminator trace থাকবে। Track B packet-এ দুই intentionally authored valid policy, two reference realizability evidence এবং cross-policy conformance matrix থাকবে; ambiguity packet হিসেবে mislabeled নয়।

### 9.3 Predeclared success / failure criteria

**Gate A—measurement validity, mandatory:** retained tasks-এর সব clean controls intended checks pass করবে; সব qualified security mutants expected property-তে fail করে replay হবে; assertion canary ও required covers সঠিক হবে। অন্তত 10টি base task-এ usable grounded বা clearly separated policy-sensitive evaluation এবং scheduled supported candidate-property runs-এর অন্তত 80% নির্ধারিত budget-এ conclusive চাই। Compile failures আলাদা denominator-এ, conclusive proof হিসেবে নয়। এছাড়া অন্তত 4 policy pairs, দুই mechanism, নিজ নিজ reference-এর correct diagonal ও required cross-policy discrimination qualify করতে হবে। না হলে full combined study **no-go/re-scope**। Initial exclusions ও review time report; favourable result দেখে gate বদলানো নয়।

**Gate B—preliminary finding strength, full-study feasibility থেকে আলাদা:**

- **B1:** অন্তত 2 distinct task lineages-এ natural generated candidate original security tests pass করে, independent authorized functionality বজায় রাখে এবং legal replayed security violation দেখায়। Mutants alone এই gate পূরণ করবে না।
- **B2:** অন্তত 2 tasks-এ two-policy ambiguity witness independently validated, এবং contract clarification একই task-এর interpretation/score বদলায়; শুধু syntax/module-name mismatch নয়। এটি ambiguity contribution support করবে, hidden vulnerability prevalence নয়।
- **B3:** অন্তত 2 distinct base-task lineages-এ own-policy violation বা policy-insensitive behavior independently replayed; same-policy control ও fixed-policy/always-deny baselines দিয়ে alternative explanations report। B3 না মিললেও protocol কাজ করছে এবং models policy যথাযথভাবে অনুসরণ করছে—এটি valid pilot outcome।

**Gate C—incremental value and novelty checkpoint:** SecTB-RTL, RTL-BenchMT, RTL-Obliger, GateTruth, SpecRead ও HierSVA-এর বিরুদ্ধে case-by-case delta table। Expert checker alone বনাম paired protocol-এর extra diagnosis/cost report। Findings শুধু “tests miss bugs”, “formal is stronger” বা “explicit instructions help” হলে standalone novel-framework claim **no-go**, যদিও replication artifact মূল্যবান। একটি paper abstract-এ policy pairing নেই বলেই complete novelty certified নয়।

**Failure interpretation:**

- Gate A fail → আগে instrument/contract ঠিক করতে হবে; model failure report নয়। নতুন pilot version প্রয়োজন।
- Gate A pass, B1/B2/B3 absent → positive failure claim-এর evidence নেই; null result নথিভুক্ত। কিন্তু full study কেবল positive pilot দেখে চালানো publication bias হবে। Gate C, feasible cost এবং prospectively meaningful precision/power থাকলে frozen confirmatory study চলতে পারে; না থাকলে small negative/replication study-তে scope narrow।
- B শুধু mutants-এ apparent → oracle stress-test সম্ভব, natural LLM risk প্রতিষ্ঠিত নয়।
- B2 only → natural benchmark ambiguity evidence; authored Track B variants দিয়ে এটি বাড়ানো নয়। False-acceptance result দাবি নয়।
- Gate A+C pass এবং budget/precision justified → full preregistered study বিবেচনা; positive Gate B findings claim scope strengthen করতে পারে, কিন্তু continuation-এর বাধ্যতামূলক শর্ত নয়।

সর্বোচ্চ 312 generated samples থেকে 312 independent observations ধরে significance নয়; task/source-lineage-level uncertainty report হবে। No observed violation মানে secure নয়, বিশেষ করে unresolved proofs থাকলে।

## 10. Full-study stages ও deliverables

Pilot gate-এর পরে আনুমানিক 8–12-week research schedule: দুই সপ্তাহ contract corpus/holdout freeze; দুই সপ্তাহ checker validation; দুই–তিন সপ্তাহ generation/evaluation; দুই সপ্তাহ ablation/statistics; এক–তিন সপ্তাহ independent replay, writing ও artifact cleanup। এটি single-project estimate, guarantee নয়।

Expected deliverables: versioned contract corpus; original-vs-independent verdict matrix; qualified two-policy pairs ও cross-policy conformance matrices; replayable security/ambiguity witness packets; calibrated checker; failure-preserving results; model/method comparison with uncertainty; reproducibility guide। Counterexample-derived regression tests practical benefit হতে পারে, কিন্তু future untested behavior-এর guarantee নয়।

**Minimum defensible paper claim:** selected public tasks ও models-এ কোন security verdict কোন policy/assumption-এর ওপর নির্ভর করে, এবং independently validated evidence কীভাবে সেই verdict সমর্থন বা খণ্ডন করে। “LLMs are insecure”, “benchmark X is invalid”, “all vulnerabilities found” বা “first-ever secure RTL generator”—এ ধরনের blanket claim নয়।

## 11. Evidence audit trail, search log ও uncertainty

### 11.1 Original text rechecks that changed this plan

Original extracts `Literature Review/text/`-এ matching filenames-এ আছে। Initial plan preparation-এ সিদ্ধান্ত-সংশ্লিষ্ট অংশ পুনরায় দেখা হয়েছিল; second-review rechecks §12-এ আলাদা:

- HardSecBench: quality gate, Verilog coverage methodology ও mutation analysis। ফলে mutation score-কে vulnerability prevalence হিসেবে ব্যবহার করা হয়নি।
- Unsaid, Unsafe?: §3.1.5 coverage/manual review ও security-test discussion; local CWE-1262/8 prompt এবং দুই security TB spot-check।
- LAD 2024: §V functional plausibility, disabled-signal assertion pass ও limitations।
- CHARGE: §6.3 reference-property errors ও §6.4 buggy-RTL-induced behavior error।
- SecTB-RTL: v2 §VII–IX reset-contract incident; এটি security prompting treatment failure-এর evidence নয়।
- RealBench: simulation/formal discrepancy এবং equivalence methodology; security exploitation হিসেবে ব্যবহার হয়নি।
- TIFS security bug fixes: limitation—known-bug-focused evaluation, partial functional tests।
- VeriPrefer: PPO ablation wording “likely due to”; causal reward-hacking proof হিসেবে ব্যবহার হয়নি।
- SLED-IFV: self-composition, solver authority, false-law canary ও assumptions; generic LLM+IFV novelty বাদ।

33-paper spreadsheet-এর key findings ও assessed limitations scan করা হয়েছে; এটি নতুন করে সব 33 PDF end-to-end পুনঃপাঠের দাবি নয়। এবার irrelevant paper-by-paper review পুনরাবৃত্তি না করে decision-critical evidence recheck করা হয়েছে।

Local source snapshots inspected: SecRTL-Gen `4d5d944fb35e5c372b8e9620b5785a91d061f881`; HardSecBench `d4ce6771003b86eaca43769900fae7600069a8ff`। এগুলো checkout HEAD identifiers; working-tree changes ও file hashes implementation-এর আগে manifest-এ নিতে হবে। Local `specs/` researcher-created hypotheses, benchmark authors’ certified contracts নয়।

### 11.2 Search groups and primary-source screening

Executed query groups included:

- `LLM RTL security benchmark formal oracle testbench soundness SecTB RTL security generation`
- `LLM RTL security reward hacking formal verification benchmark security obligations`
- `"RTL" "security" "oracle" LLM benchmark`; `"RTL" "reward hacking" security`
- `"TrojanGYM"`; `"NetDeTox" hardware`; `"VeriCWEty"`
- `LLM RTL security specification ambiguity contract benchmark formal verification`
- `"Verilog" "security" "underspecification"`; `"RTL" "policy" "oracle" benchmark LLM`
- `"LLM" "RTL" "security" "benchmark" "October" "2026"`
- `"LLM" "RTL" "policy ambiguity"`; `"security" "RTL" "false acceptance"`

Found primary sources-এর scope/read depth:

| Source beyond the 33-paper set | Checked depth | Decision use |
|---|---|---|
| [TrojanGYM](https://arxiv.org/html/2601.17178v1) | Abstract + full-text threat model/methodology sections | D4-এর core adaptive mechanism already studied |
| [NetDeTox](https://arxiv.org/abs/2512.00119), [author code](https://github.com/DfX-NYUAD/NetDeTox) | Abstract + repository overview | GNN evasion overlap; netlist-level scope আলাদা |
| [RTL-BenchMT](https://arxiv.org/html/2605.15537v1) | Introduction, method overview ও ambiguity-analysis sections | D1-এর benchmark-ambiguity novelty সীমিত |
| [Veri-Sure](https://arxiv.org/html/2601.19747v1) | Abstract, framework scope ও section structure | Contract-aware/formal generation already prior art; performance claim গ্রহণ নয় |
| [SpecLoop](https://arxiv.org/html/2603.02895v1) | Formal-feedback methodology ও limitations | Reconstruction/equivalence ambiguity confounds |
| [RTL-BenchLS](https://arxiv.org/abs/2606.08976) | Abstract | Formal RTL benchmark existence; detailed comparative claim নয় |
| [GRPO-SMu](https://arxiv.org/abs/2601.07593) | Abstract | Test-plan mutation/training overlap |
| [VeriCWEty](https://arxiv.org/abs/2604.15375) | Abstract | CWE detector/localization space occupied |
| [VeriContaminated](https://arxiv.org/abs/2503.13572) | Abstract/version metadata | Contamination threat; exact contamination rates ব্যবহার হয়নি |
| [Veritas](https://arxiv.org/abs/2506.00005) | Abstract | Deterministic synthesis from generated intermediate representation already studied |
| [HarmChip](https://arxiv.org/abs/2604.17093) | Landing-page screening only | Adjacent jailbreak topic; chosen direction-এর novelty/measurement claim-এ নির্ভর করা হয়নি |
| [SoK: You Find What You Seek](https://arxiv.org/abs/2609.27300) | Abstract/landing-page screening | Adjacent hardware-fuzzing oracle literature; follow-up reading, not evidence for a novel LLM result |

এটি targeted novelty check, exhaustive systematic review নয়। Exact-title, adjacent-concept এবং recent-date search সত্ত্বেও unindexed workshop paper, fresh preprint বা private industrial work বাদ পড়তে পারে। Initial implementation ও submission-এর আগে নতুন search এবং closest-source full-text comparison দরকার। Abstract-screened কাজের “এটি কখনও X করেনি” ধরনের absolute claim করা হয়নি।

### 11.3 Access / infrastructure limits

33 catalogued papers-এর local text/PDF আছে; গুরুত্বপূর্ণ publisher-paper details local supplied text থেকে যাচাই করা সম্ভব হয়েছে। Newly screened sources-এর যেগুলো abstract-only, সেগুলো above table-এ স্পষ্ট—সেগুলো inaccessible বলা হচ্ছে না, full text এখনও thoroughly assessed নয়। কোনো অদেখা numeric result বানানো হয়নি।

Applicable `hf-cli` skill অনুসারে supplementary `hf papers search` চেষ্টা local network permission error-এ বন্ধ হয়েছে। Web search ও primary arXiv/author pages দিয়ে কাজ চলেছে; কোনো account login, model download, training বা cloud run করা হয়নি। এই skill-এর কারণে research content বদলানো হয়নি।

এই plan আগের `report/research_report.md`, Excel বা existing experiments overwrite করে না। প্রধান পরিবর্তন হলো research decision-এ **policy ambiguity বনাম oracle blind spot**, explicit attacker model, independent validation, recent-work overlap এবং falsifiable pilot gates যুক্ত করা।

## 12. Second-review findings and revision log — 14 October 2026

### 12.1 নতুন evidence কীভাবে সিদ্ধান্ত বদলেছে

**GateTruth:** full-text introduction, external-audit oracle discussion এবং §9 limitations rechecked। Benchmark mutation audit এবং sensitivity-versus-correctness distinction আগেই আছে; paper false-rejection measurement-এর সীমাও উল্লেখ করে। তাই generic audit engine, mutant filtering বা a changed leaderboard আমাদের headline novelty হবে না। প্রকাশিত methodological caveat-কে authors’ demonstrated security result বানানো হয়নি। [Original text](https://arxiv.org/html/2608.12635v1)

**SpecRead:** §3 question types/scoring ও §7 limitations rechecked। Controlled spec mutation এবং executable spec–RTL inconsistency testing-এর overlap গুরুত্বপূর্ণ। আমাদের narrowly different output হলো executable implementation under two separately valid security policies, not answering contradiction questions। এই পার্থক্য যথেষ্ট valuable কিনা pilot/closest-baseline comparison দিয়ে দেখাতে হবে। [Original text](https://arxiv.org/html/2609.33699v1)

**HierSVA:** §4.3, §5.1–5.2 এবং paired correct/buggy outcome definitions rechecked। Non-vacuity, assertion faithfulness এবং paired checking নতুন নয়। আমাদের policy-pair protocol-এ এই ideas precedent হিসেবে acknowledged; security-specific policy tracking ও attacker-visible violation ছাড়া শুধু metric rename গ্রহণযোগ্য contribution নয়। [Original text](https://arxiv.org/html/2606.13706v1)

Local *Unsaid, Unsafe?* introduction ও obligation definition পুনরায় পড়ে intentional withholding-এর fairness caveat যোগ করা হয়েছে। Local SecTB-RTL threat-model/method text পুনরায় দেখে qualified hidden regressions ও instrument assurance-এর overlap বজায় রাখা হয়েছে। আগের 33-paper review পুনরায় সম্পূর্ণ end-to-end পড়েছি—এ দাবি করা হচ্ছে না।

### 12.2 নতুন targeted search এবং access status

Second-review queries: `LLM RTL security policy counterfactual benchmark contract ambiguity`; `hardware RTL security specification mutation policy metamorphic LLM benchmark`; `"LLM" "RTL" "policy" "contrastive"`; `"RTL" "security" "policy" "counterfactual"`; `"RTL" "security" "metamorphic" benchmark`; `"hardware" "policy" "paired" "LLM" security generation`। Primary arXiv HTML-এ উপরোক্ত method/limitation sections যাচাই হয়েছে; তিনটি নতুন paper-এর complete full-text re-review নয়। No direct duplicate of the **qualified two-valid-policy RTL-generation protocol** was identified in this targeted search; search incompleteness রয়ে গেছে। General metamorphic/contrastive testing-এর priority claim নেই।

`hf-cli` skill অনুসারে supplementary `hf papers search 'RTL security policy'` আবার network-permission error দিয়েছে; primary web sources দিয়ে review চলেছে। ফলাফল-সংক্রান্ত source inaccessible হওয়ায় কোনো numeric claim অনুমান করা হয়নি। Newly found papers Excel-এর Read Papers tab-এ যোগ করা হয়নি—এই কাজ plan review, নতুন full-paper-summary workflow নয়।

### 12.3 কী সংশোধিত এবং কী এখনও অনিশ্চিত

- Title ও D1 sharpened: static audit-এর সঙ্গে formally qualified policy contrast; **novelty score বাড়ানো হয়নি** এবং feasibility score কমানো হয়েছে।
- RQ5/H5, same-policy controls, cross-policy matrix, strong baselines ও realizability checks যোগ হয়েছে। Pilot maximum 216→312; full upper budget 2,700→4,140, cost approval contingent।
- Original task ambiguity ও intentional policy edits পৃথক; altered policy original benchmark test-এর বিরুদ্ধে unfairly scored হবে না।
- Hypothesis support criteria, undefined denominators, proof uncertainty এবং non-additive attribution ঠিক করা হয়েছে।
- Positive pilot result-কে continuation-এর mandatory gate থেকে সরানো হয়েছে; instrument validity, incremental value, cost ও inferential precision হবে continuation criteria।

**Remaining uncertainty:** reviewed policy pairs কতটি পাওয়া যাবে, formal run কতটা scalable, human review cost এবং paired protocol existing expert audit-এর বাইরে substantial evidence দেবে কি না—এখনও জানা নেই। এই revision একটি বেশি falsifiable ও defensible research design; established novelty বা successful result নয়। Original `plan.md`-ই সংশোধিত হয়েছে; কোনো pilot/full experiment execute করা হয়নি।
