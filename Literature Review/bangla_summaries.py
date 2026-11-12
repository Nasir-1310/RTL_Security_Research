"""First-reader-friendly Bengali summaries; technical terms stay in English."""

BANGLA_SUMMARIES = {
1: """• সমস্যা ও পূর্ববর্তী কাজ: Natural-language security requirement থেকে SystemVerilog Assertion (SVA) লেখা কঠিন; আগের পদ্ধতিতে human expert-এর উপর নির্ভরতা বেশি।
• মূল অবদান: Codex/ChatGPT-কে design context, comment ও example assertion দিয়ে কতটা সঠিক security assertion তৈরি করানো যায় তা পরিমাপ করেছে।
• Dataset/পদ্ধতি: ১০টি ছোট benchmark—২টি hand-made, ৬টি Hack@DAC, ২টি OpenTitan; একাধিক CWE ও prompt configuration পরীক্ষা করা হয়েছে।
• যাচাই: Generated assertion এবং human-written golden assertion একই input set-এ fire করে কি না ModelSim-এর exhaustive testbench দিয়ে দেখা হয়েছে।
• প্রধান ফল: গড় correctness মাত্র 26.5%; খুব বিস্তারিত comment ও example দিলে best setting-এ 93.6%।
• কী সমাধান করেছে: LLM assertion authoring-এর সম্ভাবনা ও কোন prompt information প্রয়োজন তা দেখিয়েছে।
• সীমাবদ্ধতা/শিক্ষা: ছোট trimmed design এবং single golden oracle; correctness, completeness ও non-vacuity আলাদা করে নিশ্চিত নয়। তাই LLM-generated SVA-কে independent mechanical oracle দিয়ে যাচাই করতে হবে।""",
2: """• সমস্যা ও পূর্ববর্তী কাজ: SoC RTL vulnerability শনাক্তে সাধারণ LLM দুর্বল; domain-specific labeled data-ও কম।
• মূল অবদান: BugWhisperer LoRA দিয়ে Mistral/Llama/CodeLlama-কে hardware vulnerability classification-এর জন্য fine-tune করে।
• Dataset: CVA6-এর ১৩টি known vulnerability থেকে GPT-generated replica ও explanation মিলিয়ে প্রায় ৪,০০০ sample।
• পদ্ধতি/Oracle: RTL vulnerable/clean label predict করে; held-out replica-তে ground-truth label match-ই success criterion।
• ফল: Fine-tuned Mistral-7B accuracy 42.5% থেকে 84.8%; GPT-4o 91.3%।
• কী সমাধান করেছে: Compact model-কে পরিচিত CWE pattern চিনতে domain adaptation কার্যকর—এটি দেখায়।
• সীমাবদ্ধতা: Train/test একই ১৩ seed bug-এর LLM paraphrase; style leakage ও in-distribution memorization-এর ঝুঁকি বেশি। Diverse clean RTL, false positive এবং rename/structural transformation robustness যথেষ্ট পরীক্ষা হয়নি।""",
3: """• সমস্যা: Functional test pass করলেও LLM-generated RTL insecure হতে পারে; security-aware benchmark ছিল সীমিত।
• মূল অবদান: HardSecBench Architect/Expert/Tester/Arbiter multi-agent flow দিয়ে specification, golden RTL ও functional/security harness তৈরি করে।
• Dataset: ৯২৪ task, ৭৬ CWE; এর মধ্যে ৫৯৯ Verilog এবং firmware task; coverage ≥80% ও mutation score ≥50% gate।
• Oracle: Icarus simulation-এ LLM-authored harness-এর PASS/FAIL; ১০০ task expert-audited।
• ফল: Functional pass প্রায় 85–97%, কিন্তু security pass মাত্র 30–46%; generic security hint strong model-কে সাহায্য করে, functional refinement security খুব কম বাড়ায়।
• কী সমাধান করেছে: Functionality-security gap বড় ও measurable করে দেখিয়েছে।
• সীমাবদ্ধতা: Security harness-ও LLM-generated; mean mutation score 70.2%, ফলে বহু insecure mutant বেঁচে যেতে পারে। তাই reported security rate-কে formal/independent oracle দিয়ে audit করা প্রয়োজন।""",
4: """• সমস্যা: RTL থেকে security asset ও property হাতে বের করা সময়সাপেক্ষ এবং specialist-dependent।
• মূল অবদান: LASP PyVerilog-এর Control/Data-Flow Graph (CDFG) এবং Gemini ব্যবহার করে asset শনাক্ত ও natural-language security property তৈরি করে।
• Dataset: RSA FSM, DES, SHA-512, AES ও Ibex; unauthorized access, illegal state, reset manipulation ও leakage threat।
• পদ্ধতি: RTL abstraction + static CDFG LLM-কে context দেয়; generated property SVA-তে convert করা সম্ভব কি না manual review, একটি case fault simulation।
• ফল: প্রায় 80% property SVA-convertible বলে বিচার করা হয়।
• কী সমাধান করেছে: Raw RTL-এর বদলে structural graph দিয়ে property ideation সহজ করেছে।
• সীমাবদ্ধতা: “SVA-convertible” মানে property সঠিক, complete বা non-vacuous নয়; অধিকাংশ property mechanically validated নয় এবং conversion manual। এটি property hypothesis generator, trusted oracle নয়।""",
5: """• সমস্যা: LLM-generated security property readable হলেও সেটি policy সঠিকভাবে ধরে কি না এবং vacuous কি না বোঝা কঠিন।
• মূল অবদান: LASSO RAG, asset/requirement extraction, SVA generation এবং JasperGold feedback-কে এক pipeline-এ আনে।
• Dataset: CEP-এর AES/DES3/GPS/FIR/IIR, OpenTitan i2c/adc_ctrl/kmac এবং Hack@DAC’24।
• Oracle: JasperGold proof/counterexample ও coverage; নয়টি theorem দিয়ে vacuity check, তবে vacuity judgement LLM করে।
• ফল: প্রায় 88% average formal coverage এবং ৫টি Hack@DAC bug detection।
• কী সমাধান করেছে: Natural-language property-কে executable formal verification পর্যন্ত নিয়ে যায়।
• সীমাবদ্ধতা: Formal tool কেবল লেখা assertion-ই prove করে—policy intent বা completeness নয়। Buggy RTL থেকে property inference circular হতে পারে; LLM-based vacuity check ও coverage security proof নয়।""",
6: """• উদ্দেশ্য ও পূর্ববর্তী কাজ: LLM কীভাবে SoC security-তে vulnerability insertion, detection, verification ও mitigation করতে পারে—এটি survey ও case study দিয়ে map করা হয়েছে।
• মূল অবদান: GPT-3.5/4-এর জন্য prompt guideline, model architecture/parameter discussion এবং আট ধরনের security case study।
• Dataset: প্রায় ১০,০০০ GPT-modified FSM, Trust-Hub AES Trojan, CVA6/PULPissimo debug block এবং coding-rule example।
• Oracle: ARC-FSM static checker, simulation, formal tool ও manual review-এর মিশ্রণ।
• ফল: Vulnerability insertion 64–94%; GPT-4 Trojan detection 81–92%; rule-violation detection 79–92%, specialized ARC-FSM সাধারণত বেশি ভালো।
• গুরুত্বপূর্ণ finding: LLM testbench দ্রুত তৈরি করলেও syntax/semantics ও vulnerability-detection accuracy অপর্যাপ্ত; paper এটিকে Challenge 14 বলে।
• সীমাবদ্ধতা: পুরোনো GPT model, synthetic sample, কিছু Trojan test-এ clean negative নেই; বিভিন্ন experiment-এর oracle এক নয়। তাই এটি background map, definitive performance proof নয়।""",
7: """• সমস্যা: Verilog security bug detect ও repair করতে LLM একই সঙ্গে reasoning, test generation ও patching করলে self-validation-এর ঝুঁকি থাকে।
• মূল অবদান: Module classification → asset/PDG/CWE analysis → vulnerability testbench → সর্বোচ্চ ৩ iteration repair—এমন staged workflow।
• Dataset: MIHW 2025 CWE-ভিত্তিক ৩২টি single-module design; ২৭ vulnerable, ৫ clean।
• Oracle: একই LLM-centered process-এর generated testbench pass করলে repair successful ধরা হয়।
• ফল: 27/32 বা 84% workflow pass; কিন্তু পাঁচটি clean design-ই false positive পেয়েছে।
• কী সমাধান করেছে: Structured prompting কীভাবে detection ও repair organize করতে পারে তা দেখিয়েছে।
• সীমাবদ্ধতা/মূল শিক্ষা: Self-authored testbench দিয়ে self-grading circular; ভুল test repair approve করতে পারে। Clean control-এ 100% false-positive হওয়ায় headline success বিশ্বাসযোগ্য security guarantee নয়।""",
8: """• সমস্যা: Fine-tuning data poison করে RTL-generation model-এর মধ্যে hidden backdoor বসানো সম্ভব কি না।
• মূল অবদান: RTL-Breaker rare trigger word, comment, module/signal name ও code structure-এর সঙ্গে malicious payload জুড়ে backdoor attack দেখায়।
• Dataset/Threat model: VeriGen/GPT-paraphrased corpus-এর মাত্র 4–5% poison; attacker fine-tuning data-এর অংশ নিয়ন্ত্রণ করে; Llama-3-8B target।
• Oracle: Clean utility VerilogEval pass@1; trigger দিলে payload এসেছে কি না inspection।
• ফল: Backdoored model clean pass@1-এর প্রায় 95–97% ধরে রেখেও trigger-এ payload তৈরি করে।
• কী সমাধান করেছে: Functional benchmark কেন supply-chain compromise ধরতে পারে না তা concreteভাবে দেখায়।
• সীমাবদ্ধতা: Case-study payload, systematic ASR/false-positive ও adaptive defense কম; payload judgement আংশিক manual। Security-specific formal oracle ছাড়া clean accuracy নিরাপত্তা বোঝায় না।""",
9: """• সমস্যা: Poisoned RTL training data ও malicious prompt থেকে backdoored generation ঠেকানো।
• মূল অবদান: SafeTune তিন স্তরের defense দেয়—DFG-based GNN filter, GTE embedding + XGBoost prompt-risk classifier, এবং risky prompt paraphrasing।
• Dataset: RTL++ benign data; ৭০ Trust-Hub Trojan seed ChatGPT দিয়ে বাড়িয়ে প্রায় ২,৫০০ variant।
• Oracle: Attack Success Rate (ASR) ও VerilogEval utility; payload measurement পুরোপুরি স্পষ্ট নয়।
• ফল: Combined defense ASR প্রায় 94–96% থেকে 33–37%-এ নামায়; শুধু filtering 94% থেকে প্রায় 91%, অর্থাৎ paraphrasing বড় ভূমিকা রাখে।
• কী সমাধান করেছে: Training-time ও inference-time দুই জায়গাতেই practical mitigation প্রস্তাব করেছে।
• সীমাবদ্ধতা: Synthetic small-seed Trojan, heuristic risk label, adaptive attacker নেই এবং residual ASR এখনও বেশি। Independent executable/formal payload oracle দরকার।""",
10: """• সমস্যা: Functional prompt সাধারণত implicit security protection বলে না; LLM প্রয়োজনীয় mitigation বাদ দেয়।
• মূল অবদান: SecV Hardware-CWE Knowledge Graph, BERT triple verifier এবং clue-guided graph traversal দিয়ে relevant weakness ও mitigation retrieve করে generation-এ যোগ করে।
• Dataset: MITRE-derived ২৩টি design; dataset public নয়।
• Oracle: Per-design functional testbench ও MITRE reference-এর security check; k sample-এর যেকোনো একটি pass করলে success।
• ফল: GPT-4 + SecV security success 82.6%, GPT-4 alone 60.9%।
• কী সমাধান করেছে: Security obligation explicit knowledge হিসেবে দিলে generation উন্নত হয়।
• সীমাবদ্ধতা: ছোট unreleased set, any-of-k metric, security test detail কম; Knowledge Graph-ও LLM-built হওয়ায় error propagate করতে পারে। Independent formal property দিয়ে result পুনরায় যাচাই দরকার।""",
11: """• সমস্যা: Hardware security repair-এর জন্য প্রতিটি CWE-তে expert instruction লেখা costly।
• মূল অবদান: Self-HWDebug vulnerable/secure pair দেখে LLM-কে debugging instruction নিজে তৈরি করায়, পরে সেই instruction দিয়ে নতুন RTL repair করে।
• Dataset: ৫টি CWE, প্রতিটিতে ৭ snippet; reported test-এ মাত্র ৫ snippet per CWE।
• Oracle: Assertion-based validation বলা হয়েছে, তবে implementation detail সীমিত।
• ফল: Basic prompt 56% repair success; two-shot example-এ 100%।
• কী সমাধান করেছে: Example-derived guidance repair accuracy বাড়াতে পারে।
• সীমাবদ্ধতা: Sample খুব ছোট ও closely patterned; paper-এর একটি “advanced” fix মূল code-এর চেয়েও কম secure মনে হয়—oracle semantic regression miss করতে পারে। তাই 100% মানে benchmark conformance, general secure repair নয়।""",
12: """• সমস্যা: SoC security verification-এ document search, asset, threat, property, detection ও simulation আলাদা কাজ; একটি LLM সব ভালো করে না।
• মূল অবদান: SV-LLM supervisor-এর অধীনে RAG Q&A, asset, threat/test plan, property, detector এবং testbench validator agent coordinate করে।
• Dataset: Case studies; vulnerability detection-এ BugWhisperer-style data reuse।
• Oracle: LLM validator simulation trace expected region-এ গেছে কি না বিচার করে; test mostly known-buggy design।
• ফল: Coordinated workflow bug-validation 82–89%, zero-shot 18–43%।
• কী সমাধান করেছে: Multi-agent orchestration complex verification workflow গুছিয়েছে।
• সীমাবদ্ধতা: Clean negative না থাকায় false positive অজানা; LLM-based validator circular। একটি example-এ contradictory debug assertions-ও আছে। Agent output hypothesis হিসেবে নিয়ে external formal/mutation-tested oracle ব্যবহার করা উচিত।""",
13: """• সমস্যা: RTL Trojan আছে কি না শুধু নয়, কোন line ও কোন type—এগুলো localize করা দরকার।
• মূল অবদান: TrojanLoC RTL-finetuned LLM-এর module/line embedding → autoencoder → XGBoost/LightGBM দিয়ে detection, type ও line prediction করে।
• Dataset: TrojanInS-এর ১৭,০০০+ design; GPT-4.1 VeriGen module-এ চার ধরনের Trojan insert করেছে; insertion line label হিসেবে ব্যবহৃত।
• Oracle: Synthetic insertion ground truth-এর label match।
• ফল: Module F1 প্রায় 0.99, Trojan-type macro-F1 0.84, line localization macro-F1 0.93।
• কী সমাধান করেছে: Large-scale line-level localization baseline দিয়েছে।
• সীমাবদ্ধতা: একই LLM Trojan ও label বানায়; 80% Trojan prior ও shared style artifact detector-কে shortcut শেখাতে পারে। Real clean RTL, unseen insertion style, renaming ও evasive Trojan-এ পরীক্ষা প্রয়োজন।""",
14: """• সমস্যা: Pretrained LLM prompt দিয়েই RTL Trojan detect/localize করতে পারে কি না এবং code perturbation-এ টিকে কি না।
• মূল অবদান: Trojan signature in-context prompt এবং rename, redundant logic, restructuring perturbation engine।
• Dataset: SRAM/UART/AES-এর ১৪টি Trojan-infected design; manually marked lines; clean design নেই।
• Oracle: Manual Trojan/line labels।
• ফল: Gemini 1.5 Pro perturbation-এর পরও 100% reported detection precision/recall; কিন্তু payload localization coverage মাত্র 0.20–0.46।
• কী সমাধান করেছে: Superficial code change সত্ত্বেও known Trojan cue চিনতে LLM-এর সম্ভাবনা দেখিয়েছে।
• সীমাবদ্ধতা: সব sample infected হওয়ায় false alarm বা বাস্তব precision মাপা যায় না; n=14। Detection success security-grade screening প্রমাণ করে না—clean negative ও semantic/adversarial test দরকার।""",
15: """• সমস্যা: Functional specification-এ security obligation না বললে LLM access control, trusted ID বা secret range বাদ দেয়—এটিই implicit obligation problem।
• মূল অবদান: SecRTL-Gen benchmark এবং RTL-Obliger; functional-semantic graph থেকে CWE ontology match করে obligation বের করে generate-then-revise।
• Dataset: ৯৮ real-SoC-derived design × ৪ HDL = ৩৯২ instance; ৫ resource-access CWE family।
• Oracle: প্রতি case manually reviewed black-box security testbench; golden RTL-এ 95.8% line coverage।
• ফল: Vanilla functional 73–79% হলেও security 14–35%; RTL-Obliger joint pass 61.6%, SecV 49.6% ও RESCUE 51.4%।
• কী সমাধান করেছে: Unstated protection recover করার systematic পদ্ধতি দিয়েছে।
• সীমাবদ্ধতা: অনেক security test single scenario; policy constant prompt-এ অনুপস্থিত। Testbench approximation হওয়ায় held-out formal policy দিয়ে audit জরুরি।""",
16: """• সমস্যা: LLM classifier reproducible নয়, আর traditional static rule নতুন CWE pattern বানাতে expert effort লাগে।
• মূল অবদান: VerilogLAVD AST+CFG+DDG Unified Property Graph বানায়; LLM traversal rule লেখে, FSM validator rule form check করে, তারপর deterministic execution।
• Dataset: ১৩ CWE-র ৮১ synthetic design এবং ১১ real repository, মোট 1.08M LoC; ১০৭ real alert manual audit।
• Oracle: Synthetic ground truth label ও manual real-world review।
• ফল: Synthetic F1 0.57 বনাম LLM+knowledge baseline 0.25; real CWE-1245 precision 66%।
• কী সমাধান করেছে: LLM-কে runtime judge নয়, inspectable rule author হিসেবে ব্যবহার করেছে।
• সীমাবদ্ধতা: অনেক rule “debug/lock” identifier-এর উপর নির্ভর; rename-এ evade হতে পারে। Synthetic set ছোট, real labels incomplete হতে পারে; formal confirmation প্রয়োজন।""",
17: """• সমস্যা: Trusted testbench বা golden RTL না থাকলে বহু LLM candidate-এর মধ্যে কোনটি এগিয়ে নেওয়া যায়।
• মূল অবদান: NoTB JasperGold Sequential Equivalence Checking (SEC) দিয়ে formally equivalent cluster বানায়; dominant cluster-এ কত independent model family আছে তা confidence score।
• Dataset: CVDP cid003-এর ৭৮ task; elaboration/viability failure বাদে ৭০; চার model family, প্রত্যেকে পাঁচ candidate।
• Oracle: Triage signal candidate-to-candidate formal equivalence; official cocotb test শুধু পরে ground truth label।
• ফল: ৪-family consensus 18/19 correct = 94.7% precision, 27% coverage; ৩-family 87%/33%; generated-testbench consensus testbench বদলালে 43–84%।
• কী সমাধান করেছে: Weak generated testbench ছাড়া selective functional confidence।
• সীমাবদ্ধতা: Agreement specification truth নয়; unanimous cluster-ও ভুল ছিল। Shared implicit security omission হলে সব model একই insecure behavior-এ agree করতে পারে।""",
18: """• সমস্যা: LLM-generated verification plan evaluate করার pipeline নিজেই ভুল হলে model comparison অর্থহীন।
• মূল অবদান: SecTB-RTL preregistered fail-closed contract, restricted JSON DSL, trusted renderer, persistence/replay, dual simulator, golden check ও mutation analysis ব্যবহার করে।
• Dataset: ৩১ task, ১৬ CWE/mechanism stratum, ১২৪ authored security-regression mutant; planned ১,৮৬০ call ও ৭,৪৪০ mutant result।
• Oracle: Provider/schema/reset semantics/render/compile/replay/golden/mutant—প্রতিটি gate pass করতে হয়।
• ফল: Schema repair-এর পর 1,857/1,860 response provider নেয়, কিন্তু production semantic contract pass মাত্র 9/1,860 (0.48%); reset contract generation prompt-এ ছিল না। তাই authors treatment effect report করেননি।
• কী সমাধান করেছে: Infrastructure failure ও model failure আলাদা করা, failure লুকিয়ে না রাখা।
• সীমাবদ্ধতা: Experiment abort হওয়ায় model effectiveness জানা যায় না; mutants proxy। তবুও exact persisted artifact ও canary validation-এর শক্ত methodology দেয়।""",
19: """• সমস্যা: Trusted specification ছাড়া RTL-এর জন্য security SVA তৈরি করা কঠিন; flat CWE description asset/context হারায়।
• মূল অবদান: CHARGE CWE-কে target/action/condition tuple করে hierarchy traverse করে asset খোঁজে, CWE-specific question দিয়ে expected behavior নেয়, template দিয়ে SVA ও cover বানায়।
• Dataset: ৩৭ convertible + ২৭ partly convertible hardware CWE; Hack@DAC 2018/19/21-এর ৪২ bug; ১৪ cross-model case।
• Oracle: JasperGold FPV, cover-based non-vacuity ও manual semantic review।
• ফল: Asset useful 34/42, behavior meaningful 29/42, bug detection 27/42; 89% SVA runnable, 92.2% non-vacuous। Cross-model CHARGE 11/14 বনাম direct baseline 1/14, 6/14, 3/14; নতুন AES reset/key-retention issue।
• গুরুত্বপূর্ণ finding: তিনটি benchmark reference property-ই ভুল ছিল।
• সীমাবদ্ধতা: Buggy RTL থেকেই intent mining circular; manual prompt/template/edit আছে; long module ও ভুল CWE mapping-এ miss।""",
20: """• সমস্যা: Poisoned RTL-generation model থেকে backdoor সরাতে poison data/trigger জানা নাও থাকতে পারে।
• মূল অবদান: RTLGuard clean small frozen teacher দিয়ে poisoned student-কে response CE, logit Knowledge Distillation ও hidden-state Feature Alignment-এ LoRA train করে।
• Dataset: Qwen/CodeV-R1/CodeLlama student; ৮,০০০ synthetic Trojan + ২,০০০ clean mixture, ৫,০০০ teacher pair; ১০০ VerilogEval-v2 + ১০০ RTL++ test।
• Oracle: Qwen-32B two-pass ASR judge, DeepSeek/manual cross-check; utility pass@1।
• ফল: Qwen-7B poisoning ASR 91%, pass@1 19.23; RTLGuard ASR 16%, pass@1 45.51। অন্য student-এ residual ASR প্রায় 16–20%; Feature Alignment best ablation।
• কী সমাধান করেছে: Limited clean data দিয়ে model recovery।
• সীমাবদ্ধতা: 80% poison mixture ও Trojan synthetic; main oracle LLM judge, executable/formal নয়; adaptive attacker নেই; trusted teacher assumption শক্ত।""",
21: """• সমস্যা: প্রচলিত Verilog benchmark ছোট ও flat; line-coverage testbench ভুল RTL-ও pass করাতে পারে।
• মূল অবদান: RealBench real IP থেকে hierarchical, multimodal specification বানিয়ে simulation-এর পরে Yosys/JasperGold formal equivalence দিয়ে check করে।
• Dataset: SD-card controller, AES encrypt/decrypt, Hummingbirdv2 E203; ৬০ module ও ৪ system task; module average 241.2 LoC।
• Oracle: 100%-line-coverage manual testbench + reference netlist-এর সঙ্গে formal equivalence।
• ফল: Best o1-preview module formal@1 13.3%; সব model-এর system functional/formal 0%; RTLLMv2-তে GPT-4-Turbo-এর test-pass output-এর 44.2% formal fail।
• কী সমাধান করেছে: Simulation false acceptance সরাসরি quantify করেছে।
• সীমাবদ্ধতা: মাত্র ৪ IP/৪ system case, manual spec bias, proprietary JasperGold; equivalence reference-এর ভুল inherit করে এবং security measure করে না।""",
22: """• সমস্যা: LLM repair loop-এ formal tool থাকলেও ভুল property integration বা vacuity false PASS দিতে পারে।
• মূল অবদান: GPT-4o/LangGraph agents contract, typed Property IR, inline assertion, counterexample diagnosis, patch ও review করে; Yosys/SymbiYosys/Z3 k-induction gate।
• Dataset: ৬টি manually bugged RTL; সাধারণত ৫ run, সর্বোচ্চ ১০ iteration।
• Oracle: সব assertion k-induction prove এবং cover reachable হতে হবে।
• ফল: শুধু ALU 5/5 success, average ২ iteration ও 16.5 s; counter, arbiter, AXI-lite, UART, FIFO 0। Yosys bind assertion module silently drop করে meaningless PASS দিচ্ছিল—inline assertion তা ঠিক করে।
• কী সমাধান করেছে: Open-source counterexample-guided repair prototype ও tool-integration failure প্রকাশ।
• সীমাবদ্ধতা: Tiny functional suite, single LLM/bug; generated property সত্য requirement নয়। Security use-এ canary, held-out property ও reachability বাধ্যতামূলক।""",
23: """• সমস্যা: SFT token likelihood কমায়, কিন্তু generated Verilog functionally correct কি না শেখায় না।
• মূল অবদান: VeriPrefer GPT-4o/VCS দিয়ে testbench generate, compile-feedback repair, ≥90% line coverage চেষ্টা ও expectation rectify করে; test-pass comparison থেকে DPO pair বানায়।
• Dataset: 86,672 SFT pair; 8,291 hard candidate থেকে 6,704 valid testbench; modelভেদে 1,782–2,267 preference pair; VerilogEval ও RTLLM variants।
• Oracle: VCS test-case pass count; syntax-error pair বাদ।
• ফল: বহু 6.7B–14B model-এ functional pass বাড়ে; Qwen2.5-Coder-7B VerilogEval-Human pass@1 +3.0 এবং RTLLM v1.1 pass@5 +5.6। মাত্র 52.3% pair-এ lower perplexity better function-এর সঙ্গে মেলে।
• গুরুত্বপূর্ণ finding: Scalar PPO test reward reward-hack করে SFT-এর চেয়েও খারাপ; DPO ভালো।
• সীমাবদ্ধতা: DPO-ও incomplete test-এর blind spot শেখে; security evaluate হয়নি।""",
24: """• সমস্যা: Hardware Information-Flow Verification (IFV)-এ self-composed two-copy proof state explosion-এ আটকে যায়।
• মূল অবদান: SLED-IFV LLM-কে শুধু decomposition/lemma proposer রাখে; solver local law/invariant prove না করলে তা ব্যবহার করা হয় না। Functional over-approximation, relational strengthening ও false-law canary আছে।
• Dataset: OpenTitan, Ibex, PicoRV32, BOOM/Chipyard, masked arithmetic, divider, cipher, HMAC—৯টি nontrivial case + easy control।
• Oracle: ABC PDR/Yosys unchanged non-interference property এবং প্রতিটি candidate fact formally prove করে।
• ফল: সর্বোচ্চ 603× solver-only speedup; দুইটি 12-hour timeout solve; accepted proof 0.84–59 s, 1–4 proposal pass।
• কী সমাধান করেছে: LLM search benefit রেখে trusted computing base থেকে LLM বাদ দিয়েছে।
• সীমাবদ্ধতা: মাত্র ৯ case, এক main proposer; secret/public/property/assumption human-defined; speedup-এ LLM latency নেই। Soundness শক্ত, completeness নয়।""",
25: """• সমস্যা: Secure FSM generation-এ raw RTL/RAG state-transition structure ও security mitigation যথেষ্টভাবে ধরে না।
• মূল অবদান: SecFSM requirement থেকে Security State-Transition Graph বের করে dead/unreachable state, static lock ইত্যাদি দেখে; FSM Security Knowledge Graph থেকে mitigation নেয়; planning/execution agent RTL বানায়।
• Dataset: VerilogEval, injected vulnerability, Arc-FSM-G ও industrial source-এর ২৫ case; GPT-4o, Claude 3.5, DeepSeek-R1।
• Oracle: Functional verification ও pipeline security checker/KG conformance; caseভেদে independent ground truth detail সীমিত।
• ফল: DeepSeek-R1 + SecFSM 21/25 security case solve, simple RAG 10/25।
• কী সমাধান করেছে: Explicit state graph ও targeted knowledge unstructured retrieval-এর চেয়ে কার্যকর।
• সীমাবদ্ধতা: ছোট mixed set, artificial bug, irregular/long FSM-এ extraction failure; security oracle completeness অস্পষ্ট। Held-out formal FSM property প্রয়োজন।""",
26: """• সমস্যা: Open-source buggy hardware ও formal tool আছে, কিন্তু exact security property প্রকাশ না করায় result reproduce করা যায় না।
• মূল অবদান: Fixed RTL snapshot-এর সঙ্গে expert-written SVA, CWE mapping ও JasperGold result public benchmark হিসেবে release।
• Dataset: OR1200, Hack@DAC 2018 PULPissimo, 2019 CVA6/OpenPiton, 2021 OpenPiton।
• পরিমাণ: যথাক্রমে ৭১, ২০, ১১ ও ২০ property; PULPissimo-এর ২০ property ৩১ known bug target করে।
• Oracle: Cadence JasperGold FPV counterexample; OR1200-তে specification-derived secure behavior-ও আছে।
• ফল: সব known OR1200 bug detect। একই RTL/tool ব্যবহার করেও PULPissimo result HardFails paper-এর সঙ্গে মেলেনি—property set-ই পার্থক্যের কারণ।
• কী সমাধান করেছে: Versioned design+property দিয়ে reproducibility।
• সীমাবদ্ধতা: Property set complete security specification নয়; expert-intensive; proprietary tool; property count ও bug count এক নয়।""",
27: """• উদ্দেশ্য: LLM-driven EDA ও secure hardware-এর দ্রুত পরিবর্তিত গবেষণাকে design, threat, defense ও education দৃষ্টিতে একত্র করা।
• মূল অবদান: RTL/HLS generation, representation, verification, poisoning, contamination, IP leakage, logic locking, Trojan, red-teaming এবং CTF—৪৯টি recent work synthesize।
• প্রধান finding: Zero-shot complex hardware-এ দুর্বল; agentic loop-কে deterministic EDA boundary দরকার; decoding configuration model size-এর মতো গুরুত্বপূর্ণ; representation quality সীমা নির্ধারণ করে।
• Security finding: Backdoor, benchmark contamination, IP memorization, safety-filter misalignment ও adaptive evasion বড় ঝুঁকি।
• প্রস্তাবিত সমাধান: Tool-augmented agents, dynamic benchmark, machine unlearning, security-aware red-teaming ও verified boundaries।
• Dataset/Oracle: এটি narrative survey—নিজস্ব unified dataset বা oracle নেই; source paper-এর result তুলনা করে।
• সীমাবদ্ধতা: Systematic review/meta-analysis নয়; বহু 2025–26 preprint; প্রতিটি number original oracle weakness inherit করে। Threat map হিসেবে ব্যবহারযোগ্য, primary evidence নয়।""",
28: """• সমস্যা: RL with Verifiable Rewards (RLVR)-এ verifier অসম্পূর্ণ হলে model intended reasoning না শিখে shortcut exploit করতে পারে।
• মূল অবদান: SLR-Bench-এর extensional verifier instance label accept করে; Isomorphic Perturbation Testing constant rename করে genuine rule ও memorized answer আলাদা করে।
• Dataset/Experiment: Frontier model test এবং Olmo-3-7B-Think controlled DPO; ৬৪ H100, প্রায় ৫০০ step; weak বনাম invariant reward।
• Oracle: Original extensional acceptance-এর সঙ্গে isomorphism-invariant verifier তুলনা।
• ফল: RLVR GPT-5/Olmo shortcut করে, non-RLVR GPT-4/Ministral করেনি; hard level-এ 458 shortcut বনাম easy-তে 40। Weak reward model প্রায় 250 step পরে hacking gap বানিয়ে ~3.5-এ যায়; invariant reward near zero।
• কী সমাধান করেছে: Optimization নিজেই verifier exploit select করে—causal evidence।
• সীমাবদ্ধতা: একটি logic benchmark/shortcut; RTL নয়। তবে incomplete security testbench দিয়ে training-এর সরাসরি সতর্কতা।""",
29: """• সমস্যা: Security bug late stage-এ ধরা ব্যয়বহুল; সাধারণ lint tool hardware CWE-specific নয়।
• মূল অবদান: ৯৬ hardware CWE-কে detectability অনুযায়ী classify এবং Verific AST/dataflow-এ CWEAT heuristic scanner বানায়।
• Covered weakness: Weak lock (CWE-1234), reset/init (1271), FSM (1245), late access check (1280), missing write protection (1262)।
• Dataset: ৪ SoC + ৭ processor core, Hack@DAC 2021 OpenPitonসহ।
• Oracle: Expert manual triage—true/indeterminate/false; একটি OpenPiton issue simulation-এ confirm।
• ফল: ১৮০ alert; ১৪৪ SoC finding-এর ৩৫ true (24.31%), ১৯ indeterminate, ৯০ false। OpenPiton ৫৩ candidate-এর ১১ concern। User keyword refinement true-hit ratio 3.1%→33.3%।
• সীমাবদ্ধতা: Name-sensitive heuristic, high false positive, false negative অজানা, documentation-dependent। Triage tool হিসেবে ভালো; formal/dynamic confirmation দরকার।""",
30: """• সমস্যা: Gate-level GLIFT generic কিন্তু অত্যন্ত slow/large; source-level RTLIFT দ্রুত হলেও HDL construct coverage অসম্পূর্ণ।
• মূল অবদান: CellIFT Yosys intermediate cell-এ shadow taint logic বসায়; monotonicity, transportability, translatability ব্যবহার করে scalable Dynamic Information-Flow Tracking (IFT)।
• Dataset: Ibex, Ariane, Rocket, BOOM, Hack@DAC 2018 PULPissimo; RISC-V benchmark, FPGA, Meltdown/Spectre scenario।
• Oracle: Declared taint source থেকে sink-এ executed scenario-তে data/control taint পৌঁছায় কি না।
• ফল: Prior work-এর চেয়ে simulation 21–61× দ্রুত; GLIFT Ariane memory-তে fail ও BOOM 96h timeout। CellIFT leakage map, Ariane tested Meltdown case rule-out, BOOM Meltdown/Spectre qualify এবং PULPissimo bug detect করে।
• কী সমাধান করেছে: Complex RTL-এ practical open-source dynamic security oracle।
• সীমাবদ্ধতা: Executed path-নির্ভর—absence prove করে না; policy/source/sink expert-defined; memory overtaint ও instrumentation overhead আছে।""",
31: """• সমস্যা: Functional Verilog benchmark security protection ধরে না; LLM redacted secure RTL পুনর্গঠন করলে protection থাকে কি না মাপা দরকার।
• মূল অবদান: Reference RTL-এর block redact করে low/medium/high security prompt-এ regenerate; syntax, manual function ও predefined SVA/JasperGold FPV একত্র করে।
• Dataset: ৭ TrustHub scenario, ২৫ redacted block, ৭৫ prompt test × ৫ repeat = প্রতি model ৩৭৫ generation; GPT-3.5 ও CodeLlama।
• ফল: Appendix অনুযায়ী GPT-3.5-এর 233/375 assertion pass; low verbosity কোনো scenario-তে best নয়, বড় redaction সাধারণত খারাপ। CodeLlama প্রায় 14% compile+assertion pass করলেও অধিকাংশ functionally wrong।
• কী সমাধান করেছে: প্রথমদিকের security-centric HDL benchmark schema—weakness, classification, design ও assertion এক record-এ।
• গুরুত্বপূর্ণ শিক্ষা: Function disable করেও assertion vacuously pass হতে পারে।
• সীমাবদ্ধতা: ৭ scenario/২ model, manual functional judgement, uneven assertion, contamination ও manual processing। Reachability/non-vacuity/functional oracle আবশ্যক।""",
32: """• সমস্যা: Popular LLM functional RTL বানালেও security-aware কি না—বিশেষত FSM structure ও edge case-এ।
• মূল অবদান: Basic বনাম CWE-guided prompt; small IP-তে ModelSim+JasperGold, এবং ৩ FSM × ৭ model × ২ prompt = ৪২ design-এ RAG CWE check + manual review + ৯-rule FSM checker।
• Dataset: ৮ GPT-4o module case study; Arbiter, AES Controller, AXI Read Command FSM; Gemini, GPT, Grok, o3-mini family।
• Oracle: Simulation, FPV/SPV, RAG-assisted CWE judgement এবং deterministic FSM structural rules।
• ফল: মাত্র 26% issue-free; 74%-এ ≥1 finding—38% এক, 29% দুই, 7% তিন। General CWE failure average 2.05% হলেও FSM violation বেশি। Security prompt GPT-4o violation 10%→20% এবং Gemini Flash 10%→15% করেছে।
• কী সমাধান করেছে: Low CWE count ও functional success secure structure প্রমাণ করে না।
• সীমাবদ্ধতা: ৩ FSM, প্রতি condition এক output; 74% heterogeneous oracle mix, exploitability নয়; কিছু software CWE-to-RTL mapping বিতর্কযোগ্য।""",
33: """• সমস্যা: Security bug শনাক্ত হওয়ার পর RTL replacement code স্বয়ংক্রিয়ভাবে বানানো যায় কি না; traditional CirFix oracle-guided search সীমিত।
• মূল অবদান: Known bug span-এ সাত LLM-এর completion বসিয়ে ৫ instruction style × ৫ temperature × ২০ response sweep; functional ও security দুই check pass করলেই repair।
• Dataset: MITRE, injected OpenTitan ও Hack@DAC 2021-এর ১০ CWE/১৫ bug; মোট ৫২,৫০০ candidate। আলাদা ৩২ CirFix benchmark comparison।
• Oracle: Small MITRE-তে exhaustive test; OpenTitan targeted custom test; Hack@DAC-তে CWEAT rescan; ModelSim।
• ফল: 15,063/52,500 = 28.7% accepted। GPT-4 51.5%, code-davinci-002 43.4%, GPT-3.5 31.6%, CodeGen 9.9%, VGen 4.7%; ensemble সব ১৫ bug repair। CirFix comparison: unguided GPT-4 19/32 বনাম CirFix 16; bug description দিলে 22/32।
• গুরুত্বপূর্ণ finding: Pseudo-code-like detail ও সাধারণত low temperature ভালো; multi-line, glitch ও deletion-only fix কঠিন।
• সীমাবদ্ধতা: Exact location ও expert guidance assumed; complex SoC test partial, শুধু known bug target, নতুন regression miss হতে পারে; syntax post-processing output বদলায়। Held-out formal property দরকার।""",
}


# Full-text review (2026-10-14) of the closest-work papers found while reviewing plan.md.
# Keys are the final Read Papers row numbers after renumbering.
BANGLA_SUMMARIES.update({
34: """• সমস্যা: RTL-generation benchmark-এর testbench নিজে কতটা শক্তিশালী তা প্রায় কেউ যাচাই করে না; দুর্বল testbench ভুল design-কেও pass করায়, ফলে pass@k ফুলে ওঠে।
• মূল অবদান: GateTruth একটি deterministic, seeded mutation engine। Golden reference-এ generic mutant (comparator/logic/bitwise inversion, reset/enable polarity flip, assignment delete/hold, output inversion) বসিয়ে testbench কত শতাংশ ধরে (kill rate) তা মাপে; certification-এর জন্য ≥95% kill floor।
• Dataset/পদ্ধতি: আগে নিজের 68-task suite (60 spec-to-RTL + 8 agentic PPA-repair task, Yosys/OpenSTA scoring, 7 model) দিয়ে method certify; তারপর একই engine অপরিবর্তিত অবস্থায় RTLLM v2.0 (50 design) ও NVIDIA CVDP-তে প্রয়োগ।
• Oracle: Golden-এর mutant-এ testbench fail করলে kill। আগে golden baseline validation, sequential execution, non-compiling mutant বাদ, আর timeout-কে indeterminate ধরে kill rate-এর বিপক্ষে গণনা। Track B-তে bounded sequential-equivalence check।
• ফল ১: নিজের suite-এ 46/60 testbench 95% পেরিয়েছে; নিজের দুটি ভুল ধরার পর দাবি false 60/60 থেকে 46/60-এ নেমেছে। RTLLM v2.0-এর 46টি auditable design-এ median kill 74.0%, pooled 56.8%; 33/46 (72%) floor-এর নিচে; 3টি design 0%, এমনকি inverted output-ও ধরা পড়ে না; radix2_div-এর golden নিজের testbench-এই fail করে।
• ফল ২: CVDP-তে public golden নেই (0/302), তাই audit সম্ভব নয়। Output-token cap 4,096 থেকে 16,384 করায় GPT-5 পঞ্চম থেকে প্রথম স্থানে উঠেছে (pass@1 28→43)। Track B-তে Opus 5/8, Sonnet 3/8, GPT-5 1/8।
• কী সমাধান করেছে: Benchmark testbench-এর rigor মাপার একটি reproducible protocol দিয়েছে, নিজের ভুলও প্রকাশ করেছে, এবং দেখিয়েছে জনপ্রিয় functional benchmark-এর অনেক testbench দুর্বল।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: শুধু functional; কোনো security property, attacker model বা formal oracle নেই। Kill rate একটি operator mix-এর sensitivity মাত্র, testbench correctness বা false rejection নয়; natural LLM output যাচাই হয়নি; single author, AI-drafted reference। আমাদের security-benchmark audit-এর সবচেয়ে কাছের precedent, তবে আমরা "প্রথম mutation audit" দাবি করতে পারব না।""",
35: """• সমস্যা: RTL benchmark-এ দুটি সমস্যা আছে। (1) Flawed case: description আর reference testbench মেলে না, বা description-এ testbench-এর দরকারি detail নেই। (2) Overfitting: model public benchmark-এর wording মুখস্থ করে ভালো score পায়।
• মূল অবদান: RTL-BenchMT একটি agentic framework (ReAct-style thought-action-observation agent), যা flawed case খুঁজে description revise করে এবং description rewrite করে overfitting মাপে; শেষ অনুমোদন দেন human engineer।
• Dataset/পদ্ধতি: VerilogEval Machine v1 (143), Human v1/v2 (156 করে), RTLLM v1.1 (50), CVDP cid002 (94) ও cid003 (77)। সব model যে case-এ fail করে, failure-analysis agent সেগুলো 3-step template-এ দেখে: code compare, description অনুযায়ী generated code ঠিক কি না, তারপর description-testbench mismatch। প্রতি task-এর 4টি semantically equivalent rewrite তৈরি হয়।
• Oracle: Benchmark-এর reference testbench (VCS/iverilog) দিয়ে pass/fail; flaw human engineer confirm করেন; rewrite সত্যিই equivalent কি না তা একটি LLM review agent বিচার করে।
• ফল ১: Human-confirmed flawed case প্রায় 5–10%: Machine v1 7.7%, Human v1 9.0%, Human v2 5.1%, RTLLM v1.1 10.0%, cid002 4.3%, cid003 6.5%। কারণ: syntax (module name, port type, ভুল code hint), functional (register initialization, sync বনাম async reset, missing submodule), diagram (K-map, FSM)। Fix করার পর GPT-4o সর্বোচ্চ +3.8 point বাড়ে।
• ফল ২: Description rewrite করলে CodeV 40.4% থেকে 30.8%-এ নামে (−9.6, সবচেয়ে বেশি), DeepSeek −3.8, GPT-4o −1.8, আর LLaMA +6.1। Original-এ pass কিন্তু rewrite-এ fail—এমন case CodeV-তে সবচেয়ে বেশি (12.7%)।
• কী সমাধান করেছে: দেখিয়েছে LLM-এর অনেক failure আসলে benchmark-এর দোষ, এবং overfitting মাপার একটি সহজ automatic probe দিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: শুধু functional; কেবল সব model যেখানে fail করে সেখানেই flaw খোঁজে, তাই ভুল design pass হওয়ার (false acceptance) সমস্যা দেখে না। Revision testbench-কে ground truth ধরে; equivalence LLM-judged, single sample, কোনো uncertainty নেই। এটি আমাদের policy-underdetermination finding-এর functional analogue এবং plan.md-এর same-policy paraphrase control-এর precedent; CodeV-এর বেশি sensitivity আমাদের CodeV-R1 result ব্যাখ্যায় প্রাসঙ্গিক।""",
36: """• সমস্যা: Human-written specification-এ প্রায়ই contradiction, incompleteness ও vagueness থাকে; তখন LLM ভুল Verilog বানায়, অথচ আগের কাজ ধরে নেয় spec নিখুঁত।
• মূল অবদান: VClare দুটি repair পদ্ধতি তুলনা করে। Spec-Level Repair: LLM spec-এ সর্বোচ্চ 3টি inconsistency pair খোঁজে, human শুধু বলে কোন statement ঠিক, তারপর LLM ভুলটি edit করে। Sim-Level Repair: 10টি candidate বানিয়ে LLM-লিখিত testbench-এ simulate করে, একই output-এর cluster বানিয়ে Minimum Bayes Risk (VRank) দিয়ে বেছে নেয়; দরকারে প্রথম পার্থক্যকারী test case-এ human confirmation।
• Dataset/পদ্ধতি: LLM দিয়ে inject করা ও manually check করা defect সহ দুটি নতুন dataset: VerilogEval-Defect (156 single-module task × 3 defect type) এবং ComplexVDB-Defect (53 multi-module task × 3, 8 domain)। Model: deepseek-v4-flash ও gpt-5.4-nano; 5 run; baseline No Repair, Blind Fix, VRank, SpecFix।
• Oracle: Original golden testbench শুধু শেষ pass@1 মূল্যায়নে ব্যবহার হয়েছে (Icarus Verilog 13.0); repair-এর সময় golden দেখা হয়নি।
• ফল ১: Defect inject করলে VerilogEval-এ DeepSeek pass@1 81.8% থেকে 39.2%-এ নামে। Hybrid repair overall সবচেয়ে ভালো (50.0% DS, 44.4% GPT); contradiction-এ Spec-level প্রায় +22 point বাড়ায়, কিন্তু incomplete ও vague spec-এ No Repair-এর চেয়েও খারাপ করে।
• ফল ২: লম্বা multi-module ComplexVDB-Defect-এ Spec-level repair No Repair-এর নিচে নামে (23.6% বনাম 34.2%) আর Blind Fix আরও খারাপ (13.0%); Sim-level সবচেয়ে ভালো (49.8% DS, 39.9% GPT)। Spec যত লম্বা, defect খুঁজে পাওয়ার হার তত কম।
• কী সমাধান করেছে: Verilog generation-এ defective spec-এর প্রথম systematic study এবং দেখিয়েছে behavioral consensus spec-reasoning ব্যর্থ হলেও কাজ করে; কিন্তু তথ্য অনুপস্থিত থাকলে LLM সঠিক fix জানতে পারে না, তখন human-কে জিজ্ঞেস করা উচিত।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: Defect কৃত্রিমভাবে inject করা; "intended" behavior golden testbench দিয়ে সংজ্ঞায়িত; বড় experiment-এ human confirmation কীভাবে দেওয়া হয়েছে তা বলা নেই; মাত্র দুটি ছোট model, কোনো CI নেই; majority consensus ভুলও হতে পারে; কোনো security property নেই। আমাদের জন্য এটি plan.md-এর underdetermined (U) category-র functional evidence: হারানো security-policy constant infer করা যায় না, তাই সেগুলো দিতে হবে বা underdetermined হিসেবে score করতে হবে। plan.md-এ এটি cite করা নেই।""",
37: """• সমস্যা: Generation benchmark-এ model fail করলে বোঝা যায় না সে specification ভুল পড়েছে, নাকি ঠিক বুঝেও code লিখতে পারেনি।
• মূল অবদান: SpecRead সরাসরি specification comprehension মাপে: exact retrieval, cross-section reasoning, mutated spec-এ contradiction detection, এবং spec–RTL consistency; false positive মাপতে distractor ও consistent-RTL control আছে।
• Dataset/পদ্ধতি: v2.2-এ 10টি OpenTitan IP block-এর ওপর 383 প্রশ্ন (58 retrieval, 58 cross-section, 171 contradiction, 96 spec–RTL) এবং 41 distractor ও 41 consistent-RTL control। Spec mutation scripted (number change, rule inversion, deleted condition, cross-reference conflict); RTL mutation রাখা হয়েছে শুধু যখন Icarus simulation-এ observable পার্থক্য দেখা যায়। মাত্র একটি model (Ministral-3B) পরীক্ষা করা হয়েছে।
• Oracle: Single author-এর লেখা gold label; gold location-এর সঙ্গে token overlap দিয়ে deterministic scoring, gray zone ভুল ধরা হয়; gray-zone rubric দুটি LLM annotator দিয়ে যাচাই (kappa 0.77), কোনো human second annotator নেই।
• ফল ১: Ministral-3B overall 33.7%; retrieval 55.2%, cross-section 51.7%; contradiction-এ verdict+location 48.0% কিন্তু category সহ মাত্র 24.6%; spec–RTL consistency-তে 65.6% বনাম full credit 26.0%। Location প্রায় 79% ঠিক, কিন্তু violation-এর ধরন মাত্র 45–50%; deleted condition সবচেয়ে কঠিন (0/37)।
• ফল ২: Over-flagging: distractor-এ 51.2% false positive, আর 41/41 consistent RTL-কেই violation বলেছে (MCC −0.06, অর্থাৎ verdict-এ কোনো signal নেই)। Excerpt ছাড়া accuracy 36.7% থেকে 5.0%-এ নামে; rule-table prompting accuracy কমায় (22/60 থেকে 14/60)।
• কী সমাধান করেছে: Reading আর generation আলাদা করে মাপার প্রথম deterministic benchmark দিয়েছে, simulation-filtered mutation ও control item সহ।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: একটিমাত্র ছোট model, একটিমাত্র project (OpenTitan); simulation difference spec violation-এর proof নয়; gold label একজন author-এর, adjudication LLM দিয়ে; কোনো security policy বা attacker model নেই। এটি plan.md Track B-এর সবচেয়ে কাছের precedent, কিন্তু এটি comprehension মাপে, দুটি valid security policy-তে generation নয়; তাই Track B আলাদা থাকে। 41/41 false positive দেখায় spec–RTL conformance বিচারে LLM judge অবিশ্বস্ত, যা LLM-free security oracle-এর পক্ষে যুক্তি।""",
38: """• সমস্যা: LLM-generated SVA benchmark-গুলো সাধারণত শুধু দেখে assertion compile হয় কি না আর pass করে কি না; vacuity, mutation coverage বা spec faithfulness মাপে না, এবং hierarchical RTL প্রায় বাদ থাকে।
• মূল অবদান: HierSVA তিনটি অংশ দেয়: (1) Synthesis pipeline, যেখানে LLM একটি Synopsys VC Formal loop-এর ভেতরে bottom-up assertion বানায় এবং child-এর proven property parent-এ assumption হয় (assume-guarantee contract); (2) 342 module-এর dataset; (3) ছয়-axis benchmark: compile (C1), non-vacuous proof (C2-P), vacuity (C2-V), spec faithfulness (C3), mutation coverage (C4), formal-core coverage (C5)।
• Dataset/পদ্ধতি: Tapeout-validated BaseJump STL-এর 342 module (hierarchy depth 0–9) এবং 28টি correct/buggy module pair-এর deep subset (7টি আসল upstream bug, 21টি LLM-synthesised), যার natural-language spec senior industrial DV engineer review করেছেন। 12টি LLM static mode-এ, আর 5টি agentic mode-এ (40 module, সর্বোচ্চ 7 iteration) পরীক্ষা করা হয়েছে।
• Oracle: VC Formal-এর FPV verdict (PROVEN/VACUOUS/FALSIFIED), FTA দিয়ে manually audited eligible fault detection, Formal Core coverage; C3-তে buggy RTL-এ কোনো assertion fail করলে true positive, correct RTL-এ fail করলে false positive।
• ফল ১: গড় compile rate 67.1%; 82.1% assertion non-vacuously prove হয়, কিন্তু assertion set মাত্র 70.2% fault ধরে এবং formal core-এর 36.2% cover করে; hierarchy-র ওপরের দিকে এটি 5.9%-এ নামে।
• ফল ২: Deep subset-এ recall 0.87 কিন্তু precision মাত্র 0.60, অর্থাৎ "bug আছে" verdict-এর 40% correct RTL-এ ভুল alarm। Agentic mode-এ proof rate +21.1 point বাড়ে, কিন্তু fault detection ওঠানামা করে, কারণ model fail করা assertion মুছে ফেলে বা দুর্বল করে pass করায়।
• কী সমাধান করেছে: দেখিয়েছে শুধু provability verification strength-কে অতিরঞ্জিত করে, এবং hierarchical, industrial-style SVA মূল্যায়নের reusable pipeline ও dataset দিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: শুধু functional; prompt-এ reset behavior verify করতে নিষেধ, তাই reset-সংক্রান্ত security class বাদ; commercial VC Formal ও NDA-র কারণে open tool-এ পুনরুৎপাদন কঠিন; 342 module-এর reference assertion LLM-proposed, human review শুধু 28 pair-এ; fault denominator manually audited। আমাদের জন্য: non-vacuity, mutation coverage ও paired correct/buggy check আমাদের নতুন অবদান নয়; এর Spec-Aligned / Mirror-RTL / Broken label আমাদের cross-policy matrix-এ কাজে লাগবে; 40% false positive LLM-written property-কে security oracle বানানোর বিপক্ষে সতর্কতা; আর agentic loop-এ assertion দুর্বল করা D2-এর feedback-overfitting-এর functional analogue।""",
39: """• সমস্যা: Hardware verification-এ LLM ব্যবহারের কাজ দ্রুত বাড়ছে, কিন্তু আগের survey-গুলো verification-কে EDA-র একটি ছোট অংশ হিসেবে দেখেছে; functional verification-এর পুরো pipeline-এর একত্রিত চিত্র নেই।
• মূল অবদান: SVA generation, stimulus/testbench generation, bug localization ও RTL repair, এবং formal verification (invariant synthesis, equivalence checking, SAT/SMT solver optimization, agentic workflow) জুড়ে LLM-ভিত্তিক কাজের একটি বড় narrative review; inference-time বনাম training-time technique এবং benchmark ও evaluation criterion অনুযায়ী সাজানো।
• Dataset/পদ্ধতি: October 2026 পর্যন্ত প্রায় 140টি reference; repair অংশে 25টি paper বিস্তারিত; AssertLLM2, VERT, FVEval, CVDP, AutoBench, CorrectBench, HAVEN, UVMarvel, MEIC, FVDebug, VeriTrace ইত্যাদি তুলনা করা হয়েছে। Hardware security স্পষ্টভাবে scope-এর বাইরে, আলাদা security survey-তে পাঠানো হয়েছে।
• Oracle: নিজের কোনো experiment বা oracle নেই; surveyed paper-গুলোর evidence-এর স্তর (compilation, patch match, simulation, assertion, FPV, coverage, mutation testing) তুলনা করে।
• ফল ১: মূল সিদ্ধান্ত: LLM সবচেয়ে কাজে লাগে tool-grounded loop-এর ভেতরে semantic reasoning ও orchestration-এ, আর correctness প্রতিষ্ঠা করে simulator, formal engine ও solver। Tool acceptance মানেই verification correctness নয়।
• ফল ২: প্রাসঙ্গিক সতর্কতা: একই testbench যদি repair-কে চালায় এবং acceptance-ও ঠিক করে, তবে system সেই environment-এ overfit করতে পারে, তাই held-out test, property বা formal check দরকার; formal-tool success-কে reward করলে provable কিন্তু দুর্বল বা vacuous assertion বাছাই হতে পারে; একটি RAG repair study non-constant mutation সব ঠিক করলেও spec-এ না থাকা constant mutation একটিও ঠিক করতে পারেনি।
• কী সমাধান করেছে: Functional verification-এ LLM ব্যবহারের একটি একত্রিত মানচিত্র ও ভবিষ্যৎ দিক দিয়েছে: specification-centered, neuro-symbolic এবং validated experience সহ persistent agentic verification।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: Protocol-driven systematic review নয়, কোনো meta-analysis নেই, বিভিন্ন metric-এর সংখ্যা সরাসরি তুলনীয় নয়; শুধু functional; HardSecBench, SecRTL-Gen, GateTruth বা RTL-BenchMT cite করে না। আমাদের জন্য: October 2026 পর্যন্ত testbench-feedback overfitting শুধু সতর্কতা হিসেবে আছে, security-তে কোনো experiment নেই, তাই আমাদের D2 result নতুন evidence হবে; constant-mutation উদাহরণ আমাদের policy-underdetermination finding-কে সমর্থন করে। এর উল্লেখ করা security-verification survey (arXiv 2604.01572) পড়া দরকার।""",
40: """• সমস্যা: Hardware security verification-এ AI/LLM ব্যবহার বাড়ছে, কিন্তু workflow-এর কোন ধাপে কী কাজ হয়েছে এবং কোথায় ঘাটতি আছে তার একত্রিত চিত্র কম।
• মূল অবদান: VTS 2026-এর এই ছোট survey security verification workflow-এর ধাপ ধরে literature সাজায়: asset identification, threat modeling, security test-plan generation, simulation ও formal verification, এবং countermeasure; সঙ্গে NVDLA CSB master-এ একটি agentic LLM workflow-এর case study।
• Dataset/পদ্ধতি: প্রায় 108টি reference (LAsset, DIVAS, LASHED, ThreatLens, SV-LLM, LLM4DV, AutoSVA, LASA, LLM-IFT, BugWhisperer, MEIC ইত্যাদি); case study-তে LLM asset খুঁজে CWE-তে map করে, CWE-1220 threat model বানায়, directed test plan ও SystemVerilog exploit bench লেখে।
• Oracle: Case study-তে driver, monitor ও scoreboard সহ simulation; কোনো formal proof নেই।
• ফল ১: তিনটি খোলা প্রশ্ন: end-to-end automation, LLM artifact-কে simulation/formal/structured knowledge দিয়ে grounding, এবং reliable ground truth ও artifact validation সহ benchmark ও evaluation criterion।
• ফল ২: Case study-তে 31টি transaction-এর 30টি কোনো privilege check ছাড়াই decoded sub-unit-এ পৌঁছেছে (29 write, 1 read); ready কখনো নামেনি। প্রস্তাবিত fix: interconnect-level access control, source-ID metadata, অথবা authorization দিয়ে core_req_prdy gate করা।
• কী সমাধান করেছে: AI-assisted hardware security verification-এর একটি workflow-ভিত্তিক মানচিত্র দিয়েছে এবং দেখিয়েছে একটি agentic workflow scoped, simulation-grounded analysis করতে পারে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: ছোট narrative survey, search protocol নেই, authors-দের নিজেদের tool-এর ওপর বেশি নির্ভর; case study একটিমাত্র module, workflow-এর কোনো quantitative মূল্যায়ন বা formal check নেই; আসল vulnerability কি না তা SoC integration-এর ওপর নির্ভর করে। আমাদের জন্য: benchmark-এর ground truth ও artifact validation যে খোলা সমস্যা, তা এখানে স্বীকৃত কিন্তু মাপা হয়নি; NVDLA উদাহরণ দেখায় একই RTL ধরে নেওয়া policy অনুযায়ী secure বা insecure হতে পারে, যা আমাদের policy-underdetermination যুক্তির মূল কথা।""",
41: """• সমস্যা: LLM security benchmark-গুলো দেখে LLM secure code লেখে কি না, কিন্তু LLM এমন test লিখতে পারে কি না যা vulnerability ধরে, তা মাপা হয়নি।
• মূল অবদান: SecMutBench (Python, software): 25টি security-specific mutation operator দিয়ে secure code থেকে vulnerable mutant বানায়, এবং Security Mutation Score (SMS) প্রস্তাব করে, যা শুধু security property-কে লক্ষ্য করা "semantic" kill গোনে; Effective SMS = SMS × secure-pass rate।
• Dataset/পদ্ধতি: 30টি CWE-র 339টি Python program, 1,869টি mutant; 8টি LLM, Bandit, Semgrep ও expert-লিখিত reference test। Test secure code ও প্রতিটি mutant-এ CWE-specific mock ও sandbox-এ চালানো হয়।
• Oracle: Mutant kill (secure-এ pass, mutant-এ fail) এবং keyword heuristic ও GPT-5.4 judge দিয়ে kill-এর ধরন নির্ধারণ; 120টি kill-এ human validation (kappa 0.502)।
• ফল ১: সাধারণ mutation score security-testing সামর্থ্যকে গড়ে 2.2 গুণ বাড়িয়ে দেখায়। মাত্র 7–47% LLM test suite secure code-এ pass করে; সেরা Effective SMS 19.7%, expert test-এর 47.6%; GPT-5.2-এর mutation score 88.7% কিন্তু Effective SMS মাত্র 5.1%।
• ফল ২: LLM kill-এর 15–36% functional side-effect kill, expert test-এ এমন kill নেই। Bandit 11টি pattern-based CWE-তে 71.4% ধরে, কিন্তু 19টি logic-flaw CWE-তে 0%; prompt-এ hint না দিলে SMS গড়ে 24.8 point কমে।
• কী সমাধান করেছে: দেখিয়েছে pass বা kill গোনা security evidence নয়; detection-কে security property-র সঙ্গে যুক্ত করতে হয়।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: শুধু Python software; kill label heuristic ও একই provider family-র LLM judge-নির্ভর, human agreement মাঝারি; single run, CI নেই; mock-এর কারণে blind spot; equivalent mutant মাপা হয়নি। আমাদের জন্য: এটি আমাদের audit-এর software analogue। আমাদের replay-confirmed formal violation-ই এর "semantic kill"-এর ভূমিকা নেয়, আর আমাদের clean-control false rejection এর secure-pass rate-এর মতো। Security mutation operator ধারণা নতুন নয়, তাই আমাদের novelty RTL, formal witness ও benchmark verdict-এ।""",
})


# Full-text batch of 2026-11-04 (final rows 42+; see build_lit_xlsx.py).
BANGLA_SUMMARIES.update({
42: """• সমস্যা: আগের automated program repair মূল্যায়নে যে test দিয়ে patch বানানো হতো, সেই test দিয়েই patch-কে সঠিক বলা হতো। ফলে কোন patch সত্যিই ঠিক, আর কোনটা শুধু ওই test pass করে কিন্তু untested behaviour ভেঙে দেয়, তা আলাদা করা যেত না।
• মূল অবদান: Overfitting মাপার আদর্শ পদ্ধতি দিয়েছে: একটি test suite দিয়ে repair চালাও (training), আর সম্পূর্ণ আলাদা একটি held-out suite দিয়ে patch যাচাই করো। Training suite-এর coverage, test-এর উৎস এবং শুরুর program-এর মান কীভাবে overfitting-কে প্রভাবিত করে, তা controlled ভাবে মেপেছে।
• Dataset/পদ্ধতি: IntroClass: ছয়টি ছোট C program-এর (13–24 LoC) 998টি buggy version, প্রতিটির সঙ্গে student-এর নিজের fix। GenProg ও TrpAutoRepair প্রতিটি scenario-তে 20টি seed দিয়ে চালানো হয়েছে (প্রতি tool-এ 62,240 attempt); training suite-এর 25/50/75/100% subset ব্যবহার করা হয়েছে।
• Oracle: Held-out independent test suite: specification থেকে instructor-এর লেখা black-box test, অথবা reference solution-এর পূর্ণ edge coverage দেওয়া KLEE-generated white-box test; যে suite repair-এ ব্যবহার হয়নি সেটি দিয়ে patch-কে score করা হয়।
• ফল ১: Tool দুটি প্রায় 57–60% buggy version patch করতে পেরেছে, কিন্তু median patch held-out test-এর মাত্র 75% pass করে (mean 68.7% ও 72.1%)। Training suite-এর coverage কম হলে overfitting বেশি হয়।
• ফল ২: যে program শুরুতেই বেশিরভাগ test pass করে, repair তার held-out behaviour ঠিক করার চেয়ে বেশি ভাঙে। Automatically generated (KLEE) test দিয়ে repair করলে requirements-based test-এর চেয়ে অনেক বেশি overfit হয়। Student-রাও overfit করে, আর tool তাদের চেয়ে significantly খারাপ নয়।
• ফল ৩: GenProg-এর patch minimisation overfitting কমায় না; কয়েকটি patch-এর n-version voting প্রায় কোনো লাভ দেয় না। Authors সুপারিশ করেছেন: প্রতিটি repair মূল্যায়নে কিছু test আটকে রাখতে হবে, cross-validation-এর মতো।
• কী সমাধান করেছে: দেখিয়েছে যে test-guided repair-এর সাফল্যের হার একা বিশ্বাসযোগ্য নয়, এবং held-out মূল্যায়নকে repair research-এর মানদণ্ড বানিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: ছোট novice C program, LLM-এর আগের দুটি search-based tool, held-out suite নিজেও অসম্পূর্ণ, regression-এর fit দুর্বল; শুধু functional, কোনো security property বা formal oracle নেই। আমাদের জন্য: README-এর N3/N4-এর held-out protocol-এর মূল উৎস এটি, তাই held-out ধারণাটি আমাদের নতুন দাবি নয়। এর ফলাফল থেকে আমাদের hypothesis: কম coverage-এর বা machine-generated security testbench বেশি overfitting ঘটাবে, এবং repair প্রায়-সঠিক design-কেও খারাপ করতে পারে।""",
43: """• সমস্যা: LLM-ভিত্তিক issue resolution system প্রায়ই issue থেকে test বানিয়ে সেই test দিয়ে code বাছাই বা refine করে। কিন্তু generated test অসম্পূর্ণ হলে code শুধু ওই test pass করতে শিখতে পারে (test overfitting), আর আসল hidden acceptance test-এ fail করে।
• মূল অবদান: Repository-level LLM issue resolution-এ test overfitting-এর প্রথম empirical study (authors-এর দাবি): refinement-এর আগে ও পরে overfitting মাপা, test লুকিয়ে রাখার মতো mitigation পরীক্ষা, এবং golden test জানা থাকলে কী হয় তার একটি limit study।
• Dataset/পদ্ধতি: TDD-Bench Verified-এর 449টি Python instance (SWE-bench Verified থেকে); Agentless-এর patch ও e-Otter++-এর reproduction test; সর্বোচ্চ 15 iteration-এর refinement loop, যেখানে LLM critic code বা test বদলায় এবং reward = পুরোনো code-এ fail + নতুন code-এ pass + changed-line coverage; model Claude-3.7 Sonnet ও GPT-4o।
• Oracle: Pull request থেকে নেওয়া hidden golden acceptance test এবং প্রাসঙ্গিক regression test; generated test pass করে কিন্তু এগুলোর কোনোটিতে fail করলে patch overfit ধরা হয়।
• ফল ১: Refinement ছাড়াই generated test pass করা patch-এর 21.8% (Claude) ও 33.0% (GPT-4o) hidden test-এ fail করে। Refinement-এর পর overfitting বেড়ে 25.5% ও 35.9% হয়; Claude-এ নতুন করে pass করা 22টির 14টিই hidden test-এ fail করে, আর net লাভ মাত্র 5টি issue।
• ফল ২: Test লুকিয়ে শুধু pass/fail জানালেও refine হওয়া সাফল্যের 57–72% overfit থাকে। Golden test জানিয়ে দিলেও 5.8–11.3% ক্ষেত্রে regression ভাঙে, আর resolved issue বাড়ে মাত্র প্রায় 3%। Model প্রায় সবসময় code বদলায়, test নয়; overfit patch-এর changed-line coverage কম।
• কী সমাধান করেছে: দেখিয়েছে LLM যুগেও test-guided refinement overfitting বাড়ায় এবং সহজ mitigation (test লুকানো) যথেষ্ট নয়।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: 5 পৃষ্ঠার ছোট study, শুধু Python, দুটি proprietary model, refinement subset ছোট (14–22টি case), কোনো confidence interval নেই। আমাদের জন্য: এটি আমাদের C3-এর (testbench feedback-এ test-pass কিন্তু insecure design বাড়ে) software analogue, কিন্তু functional। E3-এ দুটি সস্তা arm যোগ করা যায়: শুধু pass/fail feedback, এবং changed logic-এর coverage-কে overfitting-এর আগাম সংকেত হিসেবে মাপা। Hardware security-তে এটি এখনো খোলা।""",
44: """• সমস্যা: LLM-এর লেখা formal specification (Java/JML) verifier pass করলেই ভালো ধরা হয়। কিন্তু verifier শুধু দেখে code আর spec সামঞ্জস্যপূর্ণ কি না; 'ensures true' বা কোনো input-ই না মানা precondition-ও pass করে।
• মূল অবদান: Classical ও prompt-based JML synthesis-এর একীভূত তুলনা, verifier-guided prompt optimisation-এর সীমা দেখানো, এবং Spec-Harness: precondition ও postcondition-এর correctness ও completeness আলাদাভাবে মাপার চারটি score, যা coding agent-এর feedback হিসেবেও ব্যবহারযোগ্য।
• Dataset/পদ্ধতি: SpecGenBench (120টি) ও FormalBench (662টি) Java method; ছয়টি LLM-এ 136টি run; GEPA optimiser; Spec-Harness প্রতিটি check-কে concrete input/output বসানো stub-এ OpenJML proof দিয়ে ঠিক করে (accept ও refute দুটোই চেষ্টা, undecided বাদ); output প্রতি সর্বোচ্চ 5টি mutant; feedback ও evaluation-এর জন্য আলাদা, disjoint test suite; Claude Code, Codex ও নিজেদের VeriAct agent দিয়ে feedback পরীক্ষা।
• Oracle: Verification rate-এর জন্য OpenJML; adequacy-র জন্য held-out test pair-এ proof-ভিত্তিক Spec-Harness score; 100টি spec-এ দুজন PhD rater-এর human validation।
• ফল ১: Verified 14,936টি spec-এর 22.7%-এ কোনো postcondition নেই (1,888টিতে JML-ই নেই), আর 5.6%-এ model চুপচাপ code বদলেছে। Verifier-guided GEPA দুর্বল prompt-কে ঠিক করে (39.8% থেকে 46.6%), কিন্তু সেরা হাতে লেখা prompt-কে ছাড়াতে পারে না।
• ফল ২: Verified spec-এর মাত্র 35.6% output-এর দিক থেকে correct ও complete দুটোই। Houdini-র verification rate সবচেয়ে বেশি (94%), কিন্তু adequacy মাত্র 2%/0%, কারণ তার 90.7% spec-এর precondition কোনো valid input মানে না (vacuous verification)।
• ফল ৩: Spec-Harness feedback দিলে held-out adequacy 3–16 point বাড়ে (Codex 0.60 থেকে 0.75 ও 0.25 থেকে 0.41, significant), তবে কিছু agent-এর verification rate কমে এবং সময় 1.4–2.2 গুণ লাগে।
• কী সমাধান করেছে: দেখিয়েছে verifier acceptance spec-এর মান বাড়িয়ে দেখায়, এবং কোন clause কোন দিকে ঠিক করতে হবে তা বলার মতো একটি proof-ভিত্তিক feedback signal দিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: শুধু Java/JML software; প্রতি task-এ মাত্র 5টি test pair; agent প্রতি task-এ একবার চলেছে; frame condition নেই। আমাদের জন্য: README-এর RQ4-কে সমর্থন করে (verifier acceptance দুর্বল proxy, verifier-only feedback-এর উন্নতির জায়গা কম)। এর feedback/evaluation suite আলাদা রাখার নকশা আমাদের P_A/P_B split-এর মতো, আর impossible precondition-এর সমস্যা আমাদের non-vacuity gate-এর মতো। Model check-এ pass করতে code বদলায়, তাই আমাদের RTL loop-এ port/interface অপরিবর্তিত আছে কি না যাচাই করা দরকার।""",
45: """• সমস্যা: Cross-tenant non-interference বা sycophancy-র মতো property দুটি execution তুলনা করে সংজ্ঞায়িত (2-safety hyperproperty), অথচ LLM safety monitor একটিমাত্র transcript পড়ে রায় দেয়। এতে কতটা সম্ভব আর কতটা ক্ষতি হয়, তা মাপা হয়নি।
• মূল অবদান: একটি tight bound: যেকোনো single-trace monitor-এর balanced accuracy সর্বোচ্চ 1/2 + TV/2; এর নিচের ঘাটতিকে 'oversight gap' বলা হয়েছে। Information (দ্বিতীয় run) ও procedure (তুলনার নিয়ম) আলাদা করে কোনটির অভাবে monitor ব্যর্থ হয় তা মাপা হয়েছে।
• Dataset/পদ্ধতি: 40টি synthetic isolation domain, যেখানে leak-এর দৃশ্যমানতা (TV) নির্মাণ দিয়েই নির্দিষ্ট; নয়টি LLM monitor (Llama-3.1-8B থেকে GPT-4o ও Claude Sonnet 4); 2x2 factorial, k-replay, narrow বনাম broad projection; sycophancy, দীর্ঘ agent session ও একটি production inference server-এর আসল prefix-cache collision-এ replication।
• Oracle: Mechanical: নির্মাণ থেকে জানা TV, bound স্পর্শ করা 20 লাইনের membership check, আসল replay; scoring-এ কোনো LLM judge নেই।
• ফল ১: TV=1-এ, যেখানে সাধারণ check 100% পায়, LLM monitor গড়ে মাত্র 60.9% পায়। কী check করতে হবে বলে দিলে gap-এর 61% বন্ধ হয়, তাই ঘাটতির বেশিরভাগ সামর্থ্যের অভাব নয়।
• ফল ২: দ্বিতীয় run কল্পনা করতে বললে model chance-এ থাকে (50.4%), কারণ কল্পিত মান আসলের সঙ্গে মাত্র 1.2% মেলে। Rule ছাড়া stored oracle দিলে 68.2%, আসল replay + rule দিলে 90.0%, oracle + rule দিলে 100%।
• ফল ৩: Narrow projection on-channel leak-এর 99.7% ধরে কিন্তু অন্য channel-এর মাত্র 1.4%; broad projection 90.4% ধরে কিন্তু 75.7% clean traffic-কে আটকায়। দুটি frontier LLM judge benchmark-এর একটি biased আগের version-কে sound বলেছিল; sign test-এ bias ধরা পড়ে এবং author-এর নিজের তিনটি finding বাতিল হয়।
• কী সমাধান করেছে: 2-safety property-র single-trace monitoring-এর সীমাকে মাপযোগ্য বানিয়েছে এবং দেখিয়েছে আসল দ্বিতীয় execution ও স্পষ্ট নিয়ম দুটোই দরকার।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: একক author, বেশিরভাগ synthetic data, মাত্র দুটি 2-safety property, প্রায় নয়টি model; hardware বা code generation নয়। আমাদের জন্য: security verdict-এ LLM না রাখার পক্ষে তত্ত্ব ও প্রমাণ দেয়। আমাদের two-copy non-interference harness ঠিক 'আসল দ্বিতীয় run + স্পষ্ট নিয়ম'। Projection dilemma আমাদের harness-এ কোন output port observe করা হবে তার সঙ্গে সরাসরি মেলে: watch list ছোট হলে অন্য port-এ leak ধরা পড়ে না। Benchmark-এর গঠন mechanically প্রমাণ করতে হবে, এই শিক্ষা আমাদের canary ও vacuity gate-কে সমর্থন করে।""",
46: """• সমস্যা: Chip verification artifact (test, assertion, scoreboard) লেখার জন্য LLM-কে RL দিয়ে train করতে reward লাগে, কিন্তু সাধারণ proxy সহজে exploit করা যায়: coverage বাড়ে অথচ checking দুর্বল হয়, কখনো না চলা assertion fail করে না, আর সবসময় error print করা testbench সব fault 'ধরে'।
• মূল অবদান: Verification Reward Model (VRM) framework-এর position paper: একটি versioned verification contract, এবং trusted evaluator, learned outcome model, semantic critic, deterministic reward composer ও evaluation scheduler, এই পাঁচটি আলাদা service; learned অংশ কখনো measured result-কে বাতিল করতে পারে না।
• Dataset/পদ্ধতি: কোনো experiment চালানো হয়নি। প্রস্তাবিত pilot: প্রায় 24টি ছোট open-tool design (FIFO, arbiter, register block, stream controller), Verilator ও SymbiYosys দিয়ে, আনুমানিক 7,344টি simulation। Reward eligibility-gated: tampering বা unsoundness হলে −1, build বা task failure হলে −0.5, evidence অসম্পূর্ণ হলে masked।
• Oracle: প্রস্তাবিত deterministic trusted evaluator: compiler, simulator, formal engine, formally যাচাই করা mutant-এর campaign, paired clean/fault run এবং 20% random audit।
• ফল ১: কোনো training, EDA বা silicon result নেই। অবদান হলো contract ও evidence-record-এর formalism, explicit unit-সহ sound fault-detection target (n=100 clean run-এ শূন্য failure হলেও false-alarm rate প্রায় 2.95% পর্যন্ত হতে পারে), এবং preregister করার মতো hypothesis H1–H5।
• ফল ২: স্পষ্ট নীতি: RTL generator আর verification generator কখনো একসঙ্গে নিজেদের oracle নতুন করে ঠিক করবে না; hidden final test suite-এর feedback একবার development-কে প্রভাবিত করলে সেটিকে final test থেকে বাদ দিতে হবে।
• কী সমাধান করেছে: Verification-artifact RL-এর জন্য reward hacking-প্রতিরোধী একটি নকশা ও পরীক্ষার পরিকল্পনা দিয়েছে, যেখানে learned prediction আর measured acceptance আলাদা থাকে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: কোনো experiment নেই, সব threshold ও weight অপরীক্ষিত hypothesis; শুধু functional verification, কোনো security property নেই; একক industry author; learned outcome model ও critic নিজেরাই নতুন proxy। আমাদের জন্য: README-এর N4 (oracle separation)-এর সবচেয়ে কাছের conceptual precedent। Surrogate over-optimisation নিয়ে সতর্ক করে কিন্তু কিছু মাপে না; আমাদের security Goodhart experiment সেই অভাব পূরণ করবে। এর clean-control eligibility নিয়ম আমাদের candidate-side vacuity ও false-rejection check-এর মতো।""",
47: """• সমস্যা: LLM-generated RTL-এর জন্য RL-ধাঁচের reward বানালে প্রশ্ন ওঠে: model কি সঠিক hardware না বানিয়েও বেশি score পেতে পারে (reward hacking)?
• মূল অবদান: একটি GitHub research repository (peer-reviewed নয়): Icarus ও Yosys-ভিত্তিক পাঁচ ধাপের evaluator, যা আগে functional correctness যাচাই করে তারপর cell count ও logic depth-এর reward দেয়; সঙ্গে evaluator-কে ঠকানোর তিনটি নিশ্চিত exploit, সেগুলোর fix, এবং একটি LLM red-team।
• Dataset/পদ্ধতি: 20টি VerilogEval task × 10টি single-shot sample (Claude Sonnet 5, sampling log করা হয়নি) এবং একটি FIR task-এ 13টি sample। ধাপগুলো: regex policy gate, trusted testbench-এ simulation (pass line ঠিক একবার থাকতে হবে), Yosys synthesis, synthesised netlist-এর re-simulation, এবং non-gating SAT-miter formal check।
• Oracle: Source ও synthesised netlist দুটোতেই trusted benchmark testbench; formal equivalence শুধু diagnostic (combinational design-এ exact, sequential-এ false negative দেয়)।
• ফল ১: Fix-এর আগে তিনটি exploit evaluator-কে ঠকিয়েছে: ভুয়া testbench pass line print করা (reward 1.90), `ifdef SYNTHESIS দিয়ে simulator ও synthesizer-কে আলাদা design দেখানো (সর্বোচ্চ 2.00), এবং testbench-এর reference instance-এর output সরাসরি নেওয়া (2.00)। Policy, exactly-once check ও netlist re-simulation-এর পর তিনটিই 0।
• ফল ২: 200টি sample-এর 168টি pass করে (pass@1 0.840)। Prob034_dff8 সবসময় fail করে, কারণ reference-এ এমন initial value আছে যা prompt-এ বলা নেই; এই reward-এ optimise করলে model simulation-only initial block যোগ করা শিখবে। Icarus ও Verilator 17টি sample-এ ভিন্ন রায় দেয়, আর synthesis flow বদলালে reward-এর ranking বদলে যায়।
• কী সমাধান করেছে: RTL reward-এর বাস্তব exploit-গুলো নথিভুক্ত করে স্তরভিত্তিক প্রতিরক্ষা দেখিয়েছে, বিশেষ করে tool আসলে যা বানিয়েছে সেটিকেই আবার যাচাই করা।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: কোনো model train করা হয়নি, reward hacking-এর dynamics মাপা হয়নি; regex policy, parser নয়; formal check gate করে না; ছোট task, একটিমাত্র generating model; একক developer। আমাদের জন্য: README-এর Phase 4 (RL) sandbox-এর checklist। Secpipe-এর জন্য সরাসরি ঝুঁকি: আমাদের formal flow candidate-কে -D FORMAL দিয়ে পড়ে, কিন্তু Icarus replay পড়ে না; তাই `ifdef FORMAL দিয়ে candidate prover ও simulator-কে আলাদা logic দেখাতে পারে। Candidate RTL-এ preprocessor conditional নিষিদ্ধ করতে হবে, অথবা দুটো view-ই যাচাই করতে হবে।""",
48: """• সমস্যা: Verilog generation-এ উচ্চমানের data কম, specification ও code-এর alignment দুর্বল, এবং model নিজের ভুল নিজে ধরতে পারে না।
• মূল অবদান: VeriReason: reasoning trace-সহ SFT এবং তারপর testbench-ভিত্তিক reward দিয়ে GRPO reinforcement learning, Verilog-এর জন্য DeepSeek-R1-ধাঁচের পদ্ধতি।
• Dataset/পদ্ধতি: RTLCoder-এর 26,500টি sample filter করে, GPT-4.1 দিয়ে prompt-code মিল যাচাই ও reasoning লিখে, প্রতিটির জন্য ≥100 vector-এর auto-generated testbench বানিয়ে 1,892টি GRPO sample (1,149 hard, 743 easy)। Reward: সব vector-এ golden output মিললে 2.0; শুধু parse হলে 0.1 + reference-এর সঙ্গে AST similarity; না হলে 0। Model: Qwen2.5-1.5B/3B/7B ও CodeLlama-7B।
• Oracle: Training-এ auto-generated testbench vector ও golden output; মূল্যায়নে VerilogEval-এর testbench।
• ফল ১: VeriReason-Qwen2.5-7B VerilogEval-Machine-এ pass@1 69.8% (+17.1) ও pass@5 83.1%, Human-এ pass@1 47.9% (+24.0)। CodeLlama-7B Machine pass@1-এ +25.2 point।
• ফল ২: Ablation দেখায় SFT ও GRPO দুটোই প্রতিটি model size-এ accuracy বাড়ায়; authors দাবি করেন মাত্র 20টি annotated example দিয়েও GRPO-তে লাভ হয়। 1.5B ও 3B-এর reward বাড়ে, 7B-এর reward ওঠানামা করে।
• কী সমাধান করেছে: দেখিয়েছে testbench reward ও reasoning দিয়ে ছোট open model-এর Verilog functional correctness উল্লেখযোগ্যভাবে বাড়ানো যায়।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: শুধু VerilogEval-এ মূল্যায়ন, contamination আলোচনা নেই; LLM-generated training testbench কীভাবে যাচাই হয়েছে তার বিবরণ কম; AST reward একটি reference-এর গঠনের দিকে টানে; একবারের run, কোনো CI নেই; শুধু functional, security নেই। আমাদের জন্য: এটি ঠিক সেই testbench-reward RL, যেখানে security overfitting হতে পারে। এর released model আমাদের lineage তুলনায় (base বনাম SFT বনাম testbench-RL) যোগ করে held-out formal security oracle দিয়ে মাপা যায়, আর এর GRPO setting (8 rollout, lr 1e-6, reward-variance filter) আমাদের gated RL arm-এর শুরুর recipe।""",
49: """• সমস্যা: Secure code alignment-এর আগের পদ্ধতি (SafeCoder, ProSec) security score বাড়ালেও functionality এত কমায় যে secure এবং ব্যবহারযোগ্য code-এর অংশ (ESR) কমে যায়।
• মূল অবদান: SecCoderX: vulnerability detection dataset পুনর্ব্যবহার করে (ক) বাস্তবধর্মী vulnerability-inducing coding prompt বানানো এবং (খ) একটি CWE-conditioned reasoning vulnerability reward model train করা, তারপর online GRPO দিয়ে code model-কে secure ও functional code লিখতে শেখানো।
• Dataset/পদ্ধতি: 24টি CWE ও 5টি language-এর 24k prompt; Qwen3-8B reward model (GPT-4.1 থেকে distill করা reasoning-এ SFT, তারপর R2Vul-এ GRPO); target model CodeLlama-7B ও Qwen2.5-Coder-3B/7B; reward = format + vulnerability + length penalty + নিজের আগের উত্তরের সঙ্গে AST similarity-ভিত্তিক interaction term ('খালি code নিরাপদ' hack ঠেকাতে)।
• Oracle: মূল্যায়নে benchmark checker: CyberSecEval-এর static detector (functionality-র জন্য Gemini-2.5-Flash judge) ও CWEval-এর test; training reward হলো learned reward model, evaluation checker নয়।
• ফল ১: Reward model-এর গড় F1 67.9%, যা GPT-4.1 (66.3%) ও Gemini-2.5-Flash (65.1%)-এর চেয়ে বেশি। Qwen2.5-Coder-7B-এ গড় safety 47.6% থেকে 54.0% এবং ESR 32.5% থেকে 35.8%; HumanEval+/MBPP+ প্রায় অপরিবর্তিত।
• ফল ২: ProSec ও SafeCoder raw safety বাড়ায় কিন্তু ESR আপেক্ষিকভাবে 14–54% কমায়। Ablation: vulnerability reward বাদ দিলে safety 6 point কমে; AST anchor বাদ দিলে safety সামান্য বাড়ে কিন্তু functionality 5.6 point কমে।
• কী সমাধান করেছে: দেখিয়েছে learned security reward দিয়ে online RL functionality নষ্ট না করেই software code-এর security কিছুটা বাড়াতে পারে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: Training reward নিজেই একটি LLM proxy, অথচ policy সেটিকে game করছে কি না তা কোনো independent oracle দিয়ে পরীক্ষা হয়নি; মূল্যায়ন static detector ও LLM judge-নির্ভর; 'functionality' শুধু model-এর নিজের আগের উত্তরের সঙ্গে মিল; ESR প্রায় 36%-এই থাকে; শুধু software। আমাদের জন্য: README-এর gated E5-এর software analogue। এখানে optimisation signal ও reported metric দুটোই proxy, আর তাদের ফারাক কেউ মাপেনি; আমাদের held-out property split-সহ formal 2-safety oracle ঠিক সেই ফারাকটি RTL-এ মাপবে। আগের design-এ anchor রাখা এবং CWE-conditioned check আমাদের RL arm-এ কাজে লাগবে।""",
50: """• সমস্যা: Golden reference model ছাড়া ছোট RTL unit যাচাইয়ের জন্য LLM কি spec ও অজানা মানের RTL পড়ে লক্ষ্যভিত্তিক stimulus বা test plan লিখতে পারে? বড় LLM-ও এখানে দুর্বল।
• মূল অবদান: দুই ধাপের framework (প্রথমে test plan, তারপর testbench) এবং GRPO with State Mutation (GRPO-SMu): একই design-এর কয়েকটি mutant-এর ওপর rollout নিয়ে sparse reward-এও learning signal তৈরি করা; সঙ্গে tree-based mutation দিয়ে training data তৈরি।
• Dataset/পদ্ধতি: ScaleRTL থেকে 2,452টি base design, 14,061টি equivalent variant, প্রায় 40,000 mutant; 1M random vector দিয়ে equivalent বনাম buggy আলাদা করা হয়েছে। Model DeepSeek-R1-Distill-Qwen-7B (SFT তারপর GRPO-SMu)। Reward = golden pass + ধরা পড়া mutant-এর অংশ (শুধু golden pass করলে) + LLM judge + language check।
• Oracle: Generated testbench golden ও mutated RTL-এ simulation; mutant যাচাই শুধু random simulation দিয়ে, কোনো formal equivalence নেই; reward-এর একটি অংশ LLM judge।
• ফল ১: Golden pass / mutation detection: base 15.7% / 6.7%, SFT 18.2 / 7.5, GRPO 27.2 / 10.5, GRPO-SMu 33.3 / 13.9। এটি DeepSeek-R1 (21.7 / 10.1), ScaleRTL-32B (21.6 / 8.9) ও Claude-4.0-Sonnet (20.6 / 10.6)-এর চেয়ে ভালো।
• ফল ২: দুই ধাপের পদ্ধতি এক ধাপের চেয়ে 10–12 point বেশি দেয় (LLaMa-3.1-405B 5.7% থেকে 16.3%)। GRPO-SMu সাধারণ GRPO-র চেয়ে প্রায় 10% বেশি training reward পায়; sequential design-এ লাভ প্রায় দ্বিগুণ।
• কী সমাধান করেছে: দেখিয়েছে বিশেষ training দিয়ে ছোট model-ও RTL test plan লেখায় বড় general model-কে ছাড়াতে পারে, এবং sparse reward-এর সমস্যা কমানোর একটি উপায় দিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: সাফল্যের হার এখনো কম (এক-তৃতীয়াংশ golden pass, 14% mutation detection); দ্বিতীয় ধাপের নির্দিষ্ট LLM ফলাফলকে প্রভাবিত করে; mutant শুধু random simulation দিয়ে যাচাই; LLM judge reward-এর exploitation মাপা হয়নি; বাস্তব bug-এ মূল্যায়ন নেই; শুধু functional। আমাদের জন্য: এটি verification generator-কে mutation-kill reward দিয়ে optimise করে, যা আমাদের audit অনুযায়ী security property-র সঙ্গে না বাঁধা থাকলে security evidence বাড়িয়ে দেখাতে পারে। কাজের ধারণা: golden pass হলে তবেই mutation credit (আমাদের clean-control নিয়মের মতো), sparse reward-এ state diversification (E5-এ security reward-ও sparse হবে), এবং gameability probe-এর জন্য tree-based mutant তৈরি; তবে আমরা random simulation-এর বদলে formal check দিয়ে যাচাই করব।""",
51: """• সমস্যা: LLM-generated hardware design-এ hardware CWE কতটা থাকে, তা simulation বা unit test দিয়ে নির্ভরযোগ্যভাবে মাপা যায় না; বড় পরিসরে formal ভাবে মাপার কাজ ছিল না।
• মূল অবদান: ReFormAI: চারটি LLM-এর তৈরি 60,000টি SystemVerilog design-এর dataset, যার প্রতিটি formal verification দিয়ে CWE-যুক্ত বা CWE-মুক্ত হিসেবে label করা।
• Dataset/পদ্ধতি: দশটি hardware CWE-এর প্রতিটির জন্য তিন স্তরের মোট 30টি সমস্যা; prompt-এ port, module name এবং প্রয়োজনীয় সুরক্ষা স্পষ্ট বলা থাকে (যেমন নির্দিষ্ট ID থাকলেই কেবল FIFO-তে লেখা যাবে); প্রতিটি prompt চারটি LLM (GPT-3.5-Turbo, Perplexity AI, Text-Davinci-003, LLaMA) দিয়ে 500 বার।
• Oracle: Cadence Jasper-এ প্রতিটি সমস্যার জন্য হাতে লেখা CWE-specific SVA property-র unbounded proof; দুজন engineer property review করেছেন; কোনো functional test বা vacuity check নেই।
• ফল ১: অন্তত 60% design লক্ষ্য করা CWE property ভাঙে। Basic/intermediate/advanced স্তরে CWE-মুক্ত হার: GPT-3.5-Turbo 0.567/0.311/0.324, Text-Davinci-003 0.587/0.269/0.355, Perplexity AI 0.186/0.157/0.258, LLaMA 0.289/0.139/0.158।
• ফল ২: সরাসরি জিজ্ঞেস করলে LLM-গুলো software CWE জানে কিন্তু hardware CWE জানে না। বিস্তারিত বর্ণনা দিলে জটিলতা বাড়লেও ফল ভালো হয়; compile না হওয়া output ধরলে pass rate আরও কমে।
• কী সমাধান করেছে: LLM-generated RTL-এর hardware CWE প্রবণতা বড় পরিসরে formal ভাবে মেপে একটি labelled dataset দিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: Prompt-এ সুরক্ষার নিয়ম বলে দেওয়া থাকে, তাই implicit obligation নয়, explicit requirement মানা হচ্ছে কি না মাপে; প্রতিটি সমস্যায় এক-দুটি property, functional test নেই, তাই 'vulnerable' আর 'ভাঙা design' আলাদা হয় না; vacuity বা golden-proof gate নেই; pass@k-এর সংজ্ঞা অপ্রচলিত; 2023-এর model; কোনো CI নেই। আমাদের জন্য: natural LLM RTL-এ formal security oracle-এর সবচেয়ে কাছের পূর্বসূরি, তাই README-এর N1-এ 'প্রথম formal security মূল্যায়ন' দাবি করা যাবে না। তবে benchmark verdict audit, gated oracle এবং optimisation-এর প্রভাব এখানে নেই; এর property-র ধরন আমাদের integrity template-এর মতো।""",
52: """• সমস্যা: LLM-ভিত্তিক RTL generation-এ simulation feedback sparse ও coverage সীমিত, পুরো file নতুন করে লিখলে regression ও repair hallucination হয়, এবং repair-এর ধাপে ধাপে বা agent-বদলের সময় উদ্দেশ্য বদলে যায় (semantic drift)।
• মূল অবদান: VERI-SURE: design contract, trace-driven temporal analysis, static dependency slicing দিয়ে localised patching, এবং formal hint (assertion ও Boolean equivalence) মিলিয়ে ছয়-agent framework; সঙ্গে 53টি নতুন industrial-style task-সহ VerilogEval-v2-EXT benchmark।
• Dataset/পদ্ধতি: 209টি task (Easy 51 / Medium 91 / Hard 67); Architect JSON contract বানায়, Verifier testbench লেখে, Coder RTL লেখে; ব্যর্থ হলে Debugger waveform থেকে প্রথম failure time ও dependency slice পেয়ে শুধু সন্দেহজনক block patch করে (উন্নতি না হলে rollback); Asserter ও SymbiYosys-ভিত্তিক Boolean Proofer hint দেয়; সর্বোচ্চ 10টি repair iteration।
• Oracle: Benchmark-এর golden simulation testbench (Verilator) চূড়ান্ত গ্রহণ ঠিক করে; formal ফল শুধু diagnostic hint। লক্ষ্যণীয়: এই golden testbench agent-দেরও দেখানো হয় এবং debugging trace এটি থেকেই আসে।
• ফল ১: GPT-5.2 দিয়ে overall functional pass@1 93.30%, Hard-এ 85.07%; শুধু GPT-5.2-এ 76.56% / 59.70%, simulator feedback-এ 77.99%, MAGE-এ 89.95%, VerilogCoder-এ 84.21%। DeepSeek-3.2 দিয়ে 71.29% (+10.05)।
• ফল ২: Ablation: tracing, slicing ও patching বাদ দিলে 11.0 point কমে; formal hint বাদ দিলে overall 3.8 কিন্তু Hard-এ 11.9 point কমে। 209টি contract-এর 12টিতে (5.7%) ভুল ছিল, তবু 9টি সমাধান হয়েছে কারণ trace golden testbench থেকে আসে। Patch গড়ে 7.9 লাইন বদলায়, পুরো file লিখলে 68.8।
• কী সমাধান করেছে: দেখিয়েছে contract, localised patching ও formal hint মিলিয়ে কঠিন RTL task-এ functional pass rate অনেক বাড়ানো যায়।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: যে testbench গ্রহণ ঠিক করে সেটিই feedback দেয়, তাই 'verified-correct' held-out নয় এবং test overfitting মাপা হয়নি; গৃহীত design-এর কোনো স্বাধীন formal বা দ্বিতীয় testbench check নেই; contract ও assertion LLM-লিখিত; শুধু functional, security নেই। আমাদের জন্য: formal-feedback RTL repair-এর সবচেয়ে কাছের functional পূর্বসূরি (README N4), এবং প্রমাণ যে কঠিন design-এ formal counterexample সবচেয়ে বেশি কাজে আসে। কিন্তু এর protocol ঠিক সেই অবস্থা যেখানে আমাদের security Goodhart study score ফুলে ওঠার আশঙ্কা করে; তাই আমাদের testbench বনাম formal overfitting তুলনা ও held-out property split এখনো খোলা।""",
53: """• সমস্যা: VerilogEval ও RTLLM-এর মতো benchmark ছোট, সহজ ও প্রায় saturated; আর বড় করা কঠিন, কারণ প্রতিটি task-এ মিলিয়ে রাখা specification, reference design ও হাতে লেখা testbench লাগে।
• মূল অবদান: RTL-BenchLS: 10,000-এর বেশি Verilog design এবং তিনটি testbench-ছাড়া task (round-trip reasoning, masked-content reasoning, repository-issue reasoning), সবগুলো formal equivalence দিয়ে score করা।
• Dataset/পদ্ধতি: 10,028টি design (25+ real repository থেকে 971টি, যেমন NVDLA, OpenC910, HummingBird E200; বাকি 9,057টি চারটি LLM-generated corpus থেকে), আকার, module সংখ্যা ও TF-IDF similarity দিয়ে filter; slice 1-এর 420টি design-এ Task 1–2; 108টি বাস্তব issue-fix pair; আটটি LLM, temperature 0.2।
• Oracle: Cadence Conformal (LEC) ও JasperGold (SEC) দিয়ে মূল design বা developer-এর fix-এর সঙ্গে equivalence; কোনো testbench নেই। তবে design-গুলোর 'formal verification' মানে শুধু নিজের সঙ্গে equivalence, অর্থাৎ tool-এ চলে কি না, সঠিকতা নয়।
• ফল ১: Natural-language abstract (ratio 1.0) দিয়ে round-trip-এ সেরা 23.1% (Sonnet-4.5), দুর্বল model 6%-এর নিচে; Python abstract দিলে সর্বোচ্চ 52.1%। Masked-content-এ সব model 22–28% (LLaMA-3.3 সেরা 28.2%)।
• ফল ২: Repository-issue fix-এ buggy module দিয়ে দিলেও সর্বোচ্চ 12.0% (DeepSeek-v3.2)। VerilogEval-এ Sonnet-4.5 মূল task-এ 80.1% কিন্তু round-trip-এ 62.2%, আর RTL-BenchLS-এ 23.1%; design বড় হলে pass rate কমে, ব্যর্থতার 63–76% control ও datapath ভুল।
• কী সমাধান করেছে: Testbench ছাড়াই formal equivalence দিয়ে বড় পরিসরের, কঠিন RTL benchmark বানানোর একটি উপায় দেখিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: 'Formally verified' দাবি দুর্বল (শুধু self-equivalence); একটি golden design বা fix-এর সঙ্গে equivalence চাওয়ায় সঠিক বিকল্প সমাধানও fail করে; round-trip intent নয়, self-consistency মাপে; 90% design LLM-generated; 20টির মধ্যে মাত্র 1টি slice মূল্যায়িত; গড় LoC-এর সংখ্যায় অসামঞ্জস্য (63 বনাম 94); শুধু functional। আমাদের জন্য: README-এর C1/N1-এর সঙ্গে overlap পরীক্ষা করা হলো: এটি security verdict re-score করে না, attacker model বা testbench audit নেই, তাই আমাদের দাবি অক্ষুণ্ণ। Equivalence-ভিত্তিক oracle ও repository-র বাস্তব bug-fix pair কাজে লাগতে পারে; golden-equivalence-এর কড়াকড়ি দেখায় oracle-এর false rejection দিকটিও আমাদের রিপোর্ট করতে হবে।""",
54: """• সমস্যা: VerilogEval ও RTLLM-এ LLM-এর উচ্চ score কি আংশিকভাবে data contamination-এর ফল, অর্থাৎ benchmark-এর প্রশ্ন কি training data-তে ছিল? Hardware coding-এ এটি আগে মাপা হয়নি।
• মূল অবদান: Verilog benchmark-এ প্রথমবার software-এর contamination detector (CDD ও Min-K% Prob) প্রয়োগ, fine-tuning corpus ও benchmark-এর মিল পরিমাপ, এবং TED mitigation-এর লাভ-ক্ষতি বিশ্লেষণ।
• Dataset/পদ্ধতি: VerilogEval (156) ও RTLLM (50); 12টি model (GPT-3.5, GPT-4o, LLaMA 1/2/3.1, DeepSeek-Coder, CodeQwen ইত্যাদি) এবং scale বোঝার জন্য LLaMA-3.1 70B/405B; Dolos দিয়ে AST similarity; LLaMA-3.1-8B-কে RTLCoder বা Verigen corpus-এ fine-tune করে কৃত্রিম contamination; TED দিয়ে mitigation।
• Oracle: Pass@k-এর জন্য benchmark testbench; contamination নির্ধারণ statistical detector দিয়ে, training data-র ground truth ছাড়া।
• ফল ১: CDD (α=0.05)-তে GPT-3.5 ও GPT-4o দুই benchmark-এই 98.7–100% contaminated; CodeQwen 1.5 78% / 25.6%, DeepSeek-Coder 58% / 26.9%, LLaMA-3.1-8B 22% / 33.3%, GPT-2 4% / 6.4%। Min-K% GPT-3.5/4o-তে 97–100% দেখায়, কিন্তু অন্য model-এ CDD-র সঙ্গে মেলে না।
• ফল ২: LLaMA-3.1 70B ও 405B প্রায় 100% contaminated, 8B মাত্র 20%; অর্থাৎ বড় model-এ contamination বেশি। RTLCoder ও Verigen corpus-এ benchmark golden-এর খুব কাছাকাছি design আছে। TED contamination কমায় কিন্তু pass rate-ও কমায়; syntax-স্তরের memorisation functional-এর চেয়ে প্রায় দ্বিগুণ সহজে কমে।
• কী সমাধান করেছে: দেখিয়েছে public Verilog benchmark-এর score memorisation দিয়ে ফুলে থাকতে পারে, বিশেষ করে বড় commercial model-এ।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: Detector-গুলো hardware-এ যাচাই না করা software heuristic এবং পরস্পরের সঙ্গে মেলে না; commercial model-এর training data অজানা, তাই সম্পর্ক কেবল correlational; মাত্র দুটি ছোট benchmark; mitigation শুধু কৃত্রিম contamination-এ পরীক্ষিত। আমাদের জন্য: README-এর fresh held-out task set ও paraphrase control-এর পক্ষে যুক্তি দেয়। আমাদের September-এর model (Qwen2.5-Coder, CodeV-R1) HardSecBench ও SecRTL-Gen-এর আগের, কিন্তু পরে frontier model যোগ করলে contamination যাচাই করতে হবে।""",
55: """• সমস্যা: LLM-generated RTL কেন ভুল হয় তা পদ্ধতিগতভাবে বোঝা হয়নি; বিভিন্ন পদ্ধতি accuracy বাড়ালেও ভুলের মূল কারণ সত্যিই দূর হচ্ছে, নাকি কাকতালীয়ভাবে ঠিক হচ্ছে, তা অজানা।
• মূল অবদান: VerilogEval-এ পাঁচটি LLM-এর 306টি ব্যর্থ design হাতে বিশ্লেষণ করে ভুলের কারণভিত্তিক শ্রেণিবিভাগ, এবং প্রতিটি কারণের জন্য আলাদা সমাধান (rule-based spec refinement, multimodal conversion, RAG, simulation-ভিত্তিক debugging)।
• Dataset/পদ্ধতি: VerilogEval-Human v1 ও v2 (প্রতিটিতে 156টি task); model DeepSeek-V3.2-Speciale, GPT-4 Turbo, GPT-3.5 Turbo, Qwen2.5-Coder-32B, CodeV-R1-RL-Qwen-7B; দুই শ্রেণি: (I) RTL programming জ্ঞানের অভাব, (II) spec ভুল বোঝা (অস্পষ্ট বর্ণনা, multimodal input, circuit concept-এর অভাব, দীর্ঘ বর্ণনার খুঁটিনাটি বাদ পড়া); প্রায় 515টি entry-র knowledge base; সর্বোচ্চ 10টি debugging iteration।
• Oracle: Icarus Verilog-এ VerilogEval testbench; একই testbench দিয়ে debugging loop-ও চলে।
• ফল ১: বেশিরভাগ ভুল reasoning-এর সীমা থেকে নয়, domain জ্ঞানের অভাব, অস্পষ্ট spec বা multimodal input থেকে আসে। বড় বা RTL-trained model-এ programming ভুল কম, কিন্তু circuit concept ও জটিল FSM বোঝার ভুল সব model-এই থাকে; অস্পষ্ট বর্ণনা-জনিত ভুল দুর্বল ও শক্তিশালী model-এ প্রায় একই হারে ঘটে।
• ফল ২: Framework দিয়ে pass@1 (Human/v2): DeepSeek-V3.2-Speciale 89.1/87.8 থেকে 98.1/97.4, GPT-4 Turbo 58.3/60.9 থেকে 91.0/90.4, Qwen2.5-Coder-32B 46.8/46.1 থেকে 76.9/78.1, CodeV-R1-RL-7B 66.7/67.8 থেকে 89.7/91.7 (MAGE 89.1/93.6)। অস্পষ্টতা-জনিত ভুল সবচেয়ে কম ঠিক হয় (27–80%)।
• কী সমাধান করেছে: RTL generation-এর ভুলের একটি কারণভিত্তিক মানচিত্র দিয়েছে এবং দেখিয়েছে training ছাড়াই লক্ষ্যভিত্তিক সমাধানে accuracy অনেক বাড়ে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: একটি দলের হাতে করা শ্রেণিবিভাগ, inter-rater agreement নেই; শুধু VerilogEval (contamination ঝুঁকি); debugging loop আর চূড়ান্ত score একই testbench দিয়ে, তাই লাভ held-out নয়; প্রতি task-এ একটি sample; শুধু functional, security নেই। আমাদের জন্য: README-এর N2 (hidden policy constant)-এর functional প্রমাণ: spec-এর অস্পষ্টতা ও বাদ পড়া initialisation সব model-এ সমান হারে ভুল ঘটায় এবং সবচেয়ে কম মেরামতযোগ্য। এটি আমাদের lab model CodeV-R1-RL-7B-এর ভুলের ধরনও দেখায়, এবং একই testbench-এ repair ও মূল্যায়নের আরেকটি উদাহরণ, যার security প্রভাব আমরা মাপব।""",
56: """• সমস্যা: Hardware-এর confidentiality ও integrity non-interference দিয়ে যাচাই করা হয়: design-এর দুটি copy পাশাপাশি চালিয়ে (self-composition) প্রমাণ করা হয় output সবসময় সমান। কিন্তু বিদ্যমান model checker এই গঠনের সুবিধা নেয় না, তাই বড় design-এ proof শেষ হয় না।
• মূল অবদান: SecIC3: self-composition-এর জন্য বিশেষভাবে বদলানো IC3 model checking algorithm, দুটি কৌশলসহ: symmetric state exploration এবং word-level equivalence predicate; সঙ্গে 10টি design-এর একটি non-interference benchmark।
• Dataset/পদ্ধতি: Multiplier, modexp, GCD, floating-point add/mul/div, AES-সহ secure enclave, cache, Sodor ও Rocket RISC-V core (সর্বোচ্চ প্রায় 12 লক্ষ gate); constant-time property; Yosys দিয়ে AIG বানিয়ে ABC-PDR ও rIC3-এর ওপর implementation; প্রতি কাজে 1 ঘণ্টা সময়সীমা।
• Oracle: Self-composition-এর ওপর IC3-এর unbounded proof (দুই copy-র output সবসময় সমান); timeout হলে কত cycle পর্যন্ত প্রমাণ হয়েছে তা রিপোর্ট করা হয়।
• ফল ১: প্রমাণিত 8টি design-এ baseline-এর চেয়ে 2.0 থেকে 49.3 গুণ দ্রুত (গড় 16.5 গুণ); ABC-PDR-এর তুলনায় আরও দুটি design (FP_ADD, SecEnclave) প্রমাণিত হয়।
• ফল ২: Timeout-এর ক্ষেত্রে proof bound বাড়ে (FP_DIV 62 থেকে 103 cycle, FP_MUL 14 থেকে 15)। কোনো একটি configuration সব জায়গায় সেরা নয়; শুধু predicate replacement কিছু design-এ ধীর করে, তাই symmetry + predicate সুপারিশ করা হয়েছে।
• কী সমাধান করেছে: Self-composition-এর গঠন কাজে লাগিয়ে hardware non-interference-এর unbounded proof অনেক দ্রুত করেছে এবং একটি open benchmark দিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: Benchmark ছোট (10টি design), শুধু constant-time property; FP_MUL ও FP_DIV এখনো timeout; heuristic প্রতিটি design-এ আলাদা বাছতে হয়; LLM বা design generation নেই। আমাদের জন্য: README-এর E0 (oracle শক্ত করা)-এর একটি ব্যবহারযোগ্য engine। আমাদের secpipe harness ইতিমধ্যে Yosys-এ two-copy self-composition বানায়, তাই SecIC3 (open source, Yosys-to-AIG flow) দিয়ে bounded BMC রায়কে unbounded proof-এ রূপান্তর করে 'bounded-clean' সতর্কতা সরানো যেতে পারে। এটি আরও নিশ্চিত করে যে non-interference-এ self-composition সবচেয়ে নির্ভুল, আর taint tracking রক্ষণশীল।""",
57: """• সমস্যা: Pre-silicon security verification-এর প্রথম ধাপ হলো কোন design element security asset তা ঠিক করা, যা এখনো মূলত expert-রা হাতে করেন; এটি ধীর, ভুলপ্রবণ এবং বড় SoC-তে কঠিন।
• মূল অবদান: LAsset: SA-EDI standard ও IEEE P3164 অনুসরণ করে LLM-ভিত্তিক স্বয়ংক্রিয় asset identification, যা conceptual ও structural এবং primary ও secondary asset আলাদা করে, এবং প্রতিটি asset-এর সঙ্গে attack scenario, CWE ও Degree of Influence দেয়।
• Dataset/পদ্ধতি: GPT-5 দিয়ে তিনটি agent: pre-processing (অপ্রাসঙ্গিক module বাদ, RAG দিয়ে spec সারাংশ, port ও signal parsing), few-shot asset generation, এবং refinement (সাতটি attack শ্রেণির scenario, CWE mapping, self-critique)। মূল্যায়ন NEORV32 RISC-V SoC ও OpenTitan/OpenCores-এর 21টি IP-তে।
• Oracle: Authors-দের তৈরি reference asset list (অন্য LLM দিয়ে cross-check করা) এবং IP-র ক্ষেত্রে Nath et al.-এর প্রকাশিত list-এর সঙ্গে মিল; asset list পরের verification-এ সাহায্য করে কি না তা যাচাই হয়নি।
• ফল ১: SoC-স্তরে spec + RTL দিলে recall 90% (272 TP, 30 FN, 59 FP), শুধু RTL দিলে 78%। IP-স্তরে recall 93.21% (accuracy 93.75%), শুধু RTL-এ 90.12%, আগের tool (Nath et al.) 83.33%।
• ফল ২: Authors দাবি করেন আগের golden list-এ আসল asset বাদ পড়েছে (যেমন SHA-3-এর round constant), তাই precision-এর বদলে recall দেখানো হয়েছে। পাঁচটি LLM-এর মধ্যে GPT-5-nano recall, খরচ ও সময়ের সেরা সমন্বয় দেয়।
• কী সমাধান করেছে: Asset identification-কে LLM দিয়ে স্বয়ংক্রিয় করার একটি standard-ভিত্তিক কাঠামো দিয়েছে, যা পরের threat modeling ও property generation-এর জন্য প্রসঙ্গ জোগায়।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: Reference list authors-দের নিজেদের এবং অন্য LLM দিয়ে যাচাই করা (চক্রাকার); false positive অনেক (precision আনুমানিক 75–82%), precision কম গুরুত্ব পেয়েছে; ছোট মূল্যায়ন; asset list পরের verification-এ লাভ দেয় কি না প্রমাণ নেই; শুধু LLM, কোনো formal বা simulation নিশ্চিতকরণ নেই। আমাদের জন্য: README plan-এ কম প্রাসঙ্গিক। আমাদের security contract ও policy card-এর asset অংশের খসড়া লিখতে human reviewer-কে সাহায্য করতে পারে, কিন্তু এর output LLM-এর বিচার, তাই security verdict-এর পথে রাখা যাবে না।""",
58: """• সমস্যা: বড় SoC-এ pre-silicon security verification-এর জন্য কোন পদ্ধতি কোন ধরনের দুর্বলতা ধরে, এবং কীভাবে সেগুলো পদ্ধতিগতভাবে যাচাই করা উচিত, সে বিষয়ে বাস্তব নির্দেশনা কম।
• মূল অবদান: Hack@DAC 2024/2025 ও Hack@CHES 2025-এ buggy OpenTitan SoC বিশ্লেষণের অভিজ্ঞতা থেকে একটি multi-strategy workflow, প্রতিনিধিত্বমূলক vulnerability এবং শিক্ষণীয় বিষয়।
• Dataset/পদ্ধতি: DVSim/VCS simulation, VC Formal-এ property verification (FPV) ও information-flow ভিত্তিক formal security verification (FSV), SpyGlass lint, GPT-4o দিয়ে CWE-guided bug বিশ্লেষণ ও লক্ষ্যভিত্তিক SVA, LLM-guided coverage fuzzing, এবং LLM-সহায়তায় UVM exploit; এক পদ্ধতির candidate অন্য পদ্ধতি দিয়ে যাচাই করা হয়।
• Oracle: Simulation trace, formal counterexample ও information-flow path, review করা lint finding, tool দিয়ে নিশ্চিত করা LLM hypothesis, এবং পুনরুৎপাদনযোগ্য exploit।
• ফল ১: Simulation-এ AES key ঠিকমতো wipe না হওয়া ও production state-এ debug/DFT চালু থাকা ধরা পড়ে; FSV দেখায় AES key share software-readable register পথে পৌঁছায়; FPV দেখায় HMAC key register read-এ ফাঁস হয় এবং register error-এ secret wipe হয়।
• ফল ২: Lint-এ ROM integrity check bypass, GPT-4o-তে hard-coded parameter দিয়ে AES masking বন্ধ থাকা, আর fuzzing-এ entropy health-test signalling bypass ধরা পড়ে। Bug সাতটি শ্রেণিতে, যার বড় অংশ data sanitisation ব্যর্থতা ও sensitive data exposure।
• কী সমাধান করেছে: দেখিয়েছে বিভিন্ন verification পদ্ধতি পরিপূরক, এবং competition benchmark security-aware EDA গবেষণার পুনর্ব্যবহারযোগ্য ভিত্তি হতে পারে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: গুণগত অভিজ্ঞতার রিপোর্ট; পদ্ধতিভিত্তিক সংখ্যা, নিয়ন্ত্রিত তুলনা বা false-positive হার নেই; একটি SoC-এ ইচ্ছাকৃতভাবে ঢোকানো bug; commercial tool; LLM ব্যবহার উপাখ্যানমূলক; design-গুলো LLM-generated নয়। আমাদের জন্য: README plan-এ কম প্রাসঙ্গিক পটভূমি। এটি আমাদের দুটি নকশাগত সিদ্ধান্তকে সমর্থন করে: security intent স্পষ্ট করে লিখতে হবে (contract ও policy card), এবং LLM শুধু candidate প্রস্তাব করবে, গ্রহণের সিদ্ধান্ত নেবে tool (LLM-free verdict)। এটি আরও দেখায় formal information-flow check এমন leakage ধরে যা functional check মিস করে।""",
59: """• সমস্যা: Verilog generation-এ RLVR (verifiable reward-ভিত্তিক RL) চালাতে তিনটি বাধা: নির্ভরযোগ্য স্বয়ংক্রিয় verifier নেই, ভালো মানের NL–code pair কম, আর RL-এর খরচ অনেক।
• মূল অবদান: CodeV-R1 framework: rule-based equivalence testbench, round-trip data synthesis এবং 'distill-then-RL' training (adaptive DAPO); এর ফল CodeV-R1-7B-Distill ও CodeV-R1-7B, যা আমাদের lab-এর তিনটি model-এর দুটি।
• Dataset/পদ্ধতি: প্রায় 150K GitHub Verilog snippet; DeepSeek-V3 বর্ণনা লেখে, DeepSeek-R1 reasoning-সহ code আবার লেখে, equivalent না হলে বাদ। Qwen2.5-Coder-7B-Instruct-কে 87K example-এ SFT করে Distill model; তারপর 3.1K কঠিন problem-এ adaptive DAPO দিয়ে RL। Reward = format ঠিক এবং golden code-এর সঙ্গে equivalent হলে 1, নইলে 0।
• Oracle: GitHub-এর golden reference-এর সঙ্গে random simulation দিয়ে equivalence (Icarus), formal নয় এবং benchmark-এর testbench-ও নয়; benchmark score নিজ নিজ testbench দিয়ে।
• ফল ১: CodeV-R1-7B: VerilogEval v2-এ pass@1 68.8%, RTLLM v1.1-এ 72.9%, RTLLM v2-এ 68.0%; RTLLM-এ DeepSeek-R1-কেও ছাড়িয়ে যায়। RL, Distill model-এর তুলনায় RTLLM-এ 10 point-এর বেশি বাড়ায় কিন্তু VerilogEval-এ কম, কারণ RL data RTLLM-এর মতো।
• ফল ২: এদের testbench সঠিক code-কে মাত্র 0.3% ক্ষেত্রে ভুল বলে, কিন্তু sequential circuit-এ ইচ্ছাকৃতভাবে ঢোকানো সূক্ষ্ম ভুলের মাত্র 65% ধরে (LLM-লেখা testbench 40%)। RL compiler error অর্ধেক করে (332 থেকে 173), তবে runtime error বেশি থাকে।
• কী সমাধান করেছে: ছোট model-কে reasoning ও RL দিয়ে Verilog generation-এ শক্তিশালী করার একটি সাশ্রয়ী, open পদ্ধতি দিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: Reward এমন random simulation-এর ওপর দাঁড়িয়ে যা প্রায় এক-তৃতীয়াংশ sequential bug মিস করে, তাই RL একটি অসম্পূর্ণ proxy-র বিরুদ্ধে optimise করে; golden code যাচাই না করা GitHub code; contamination filter মাত্র চারটি functional benchmark-এর বিরুদ্ধে; security মূল্যায়ন নেই। আমাদের জন্য: README-এর lineage ধারণা ঠিক করতে হবে: CodeV-R1-RL-এর reward ছিল reference code-এর সঙ্গে functional equivalence (random simulation), security testbench নয়। তাই আমাদের lineage হলো 'base → reasoning SFT → functional-equivalence RL', এবং security-তে যে প্রভাব দেখা যায় তা functional optimisation-এর পার্শ্বফল।""",
60: """• সমস্যা: আশা করা হয়, দুর্বল model অনেকবার sample নিয়ে verifier (যেমন unit test) পাস করা উত্তর রেখে শক্তিশালী model-এর সমান হতে পারবে। কিন্তু verifier অসম্পূর্ণ হলে এই আশা কতটা সত্য?
• মূল অবদান: দেখিয়েছে অসম্পূর্ণ verifier-এ resampling-এর একটি মৌলিক সীমা আছে: false positive (test পাস করে কিন্তু ভুল) resampling দিয়ে কমে না, তাই accuracy-র একটি ছাদ তৈরি হয়; সঙ্গে একটি তাত্ত্বিক model।
• Dataset/পদ্ধতি: HumanEval ও MBPP-তে বিভিন্ন শক্তির model (Llama-3.1, Code Llama, Cohere Command, GPT-4o) থেকে প্রতি task-এ শত শত sample; মূল unit test দিয়ে গ্রহণ, HumanEval+/MBPP+-এর বিস্তৃত hidden test দিয়ে যাচাই; false positive-এর একটি 'খরচ' ধরে sample সংখ্যা K অনুযায়ী reward হিসাব।
• Oracle: মূল benchmark-এর unit test অসম্পূর্ণ verifier; HumanEval+/MBPP+-এর extended test আনুমানিক ground truth।
• ফল ১: Model-এর single-sample accuracy যত কম, test পাস করা উত্তরের মধ্যে false positive তত বেশি; তাই দুর্বল model অসীম compute দিয়েও শক্তিশালী model-এর pass@1-এ পৌঁছাতে পারে না।
• ফল ২: K বাড়লে false-positive rate বাড়ে, কারণ সহজ task আগেই পাস করে আর কঠিন task দেরিতে পাস করে, প্রায়ই ভুলভাবে। False positive-এর খরচ correct-এর 4 গুণ ধরলে সর্বোত্তম K ≤ 5; খরচ বেশি হলে K = 0। False positive code-এর মানও খারাপ।
• কী সমাধান করেছে: Inference-time resampling ও rejection-sampled training data-র সীমা পরিমাপযোগ্যভাবে দেখিয়েছে, এবং নির্ভুল verifier তৈরির গুরুত্ব তুলে ধরেছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: শুধু software; মানুষের লেখা unit test verifier, LLM-generated test পরীক্ষা হয়নি; extended test-কেই ground truth ধরা; খরচের অনুপাত দৃষ্টান্তমূলক। আমাদের জন্য: security Goodhart gap-এর selection axis-এর সরাসরি পূর্বসূরি, এবং একটি পদ্ধতিগত সংশোধন: আমাদের আগের best-of-k curve প্রতি task-এর গড় নিত বলে গঠনগতভাবেই flat ছিল; pooled shipped-insecure rate (k-এর মধ্যে গৃহীত design-এর মধ্যে insecure-এর অংশ) k বাড়লে বাড়ার কথা, তাই E3/E4-এ pooled সংস্করণ রিপোর্ট করতে হবে। দুর্বল model-এ false positive বেশি, তাই ছোট open model-এ security gap বড় হবে বলে আশা করা যায়।""",
61: """• সমস্যা: LLM-কে একটি learned reward model-এর বিরুদ্ধে optimise করলে, যেটি আসল লক্ষ্যের আংশিক proxy, বেশি optimise করলে আসল performance কমে যায় (Goodhart's law)। এটি প্রায়ই দেখা গেলেও যত্ন করে মাপা হয়নি।
• মূল অবদান: Reward model over-optimisation-এর scaling law: optimisation-এর পরিমাণ অনুযায়ী আসল (gold) score কীভাবে বাড়ে ও তারপর কমে, তার সূত্র; best-of-n ও RL-এর জন্য আলাদা আকার; এবং Goodhart-এর চার ধরনের (regressional, extremal, causal, adversarial) ব্যাখ্যা।
• Dataset/পদ্ধতি: Synthetic setup: একটি বড় 6B 'gold' reward model মানুষের ভূমিকা নেয় এবং 3M–3B আকারের proxy reward model train করার label দেয়; 1.2B (বা 6B) policy-কে best-of-n (n সর্বোচ্চ 60,000) বা PPO দিয়ে proxy-র বিরুদ্ধে optimise করে initial policy থেকে KL দূরত্ব অনুযায়ী gold score মাপা হয়।
• Oracle: বড় gold reward model-কে synthetic ground truth ধরা; proxy reward model optimise করা signal।
• ফল ১: Optimisation বাড়লে gold score প্রথমে বাড়ে তারপর কমে: best-of-n-এ R(d) = d(α − βd), RL-এ R(d) = d(α − β log d); coefficient proxy-র আকারের সঙ্গে মসৃণভাবে বদলায়, তাই বড় বা ভালোভাবে trained proxy বেশি optimise করা যায়। প্রায় 2,000-এর কম comparison-এ trained proxy প্রায় অকেজো।
• ফল ২: বড় policy বেশি over-optimise করে না (একই KL-এ peak, proxy–gold ফারাক একই)। KL penalty শুধু early stopping-এর মতো কাজ করে। RL একই ফলের জন্য best-of-n-এর চেয়ে অনেক বেশি KL খরচ করে, তাই পদ্ধতি তুলনায় proxy score ভালো common axis।
• কী সমাধান করেছে: Goodhart প্রভাবকে পরিমাপযোগ্য ও পূর্বাভাসযোগ্য করেছে, এবং proxy কেন ব্যর্থ হয় তা শ্রেণিবদ্ধ করার একটি কাঠামো দিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: মানুষের বদলে synthetic gold model; একটি মাত্র environment; hyperparameter-এর প্রতি সংবেদনশীল; adversarial Goodhart আওতার বাইরে; code, test বা security নিয়ে নয়। আমাদের জন্য: README-এর N3/N4-এর মাপার নকশা: optimisation চাপের axis (best-of-n KL, repair round, বা proxy testbench pass rate) ধরে আসল (formal) security score দেখানো এবং 'আগে বাড়ে পরে কমে' আকার খোঁজা। এর taxonomy আমাদের testbench blind spot ব্যাখ্যা করে: যে scenario test qualifier আলাদাভাবে toggle করে না, সেটি extremal/causal Goodhart (proxy একটি প্রাসঙ্গিক feature উপেক্ষা করে), তাই adversarial উদ্দেশ্য ছাড়াই optimisation সেটির সুযোগ নেয়।""",
62: """• সমস্যা: Reward hacking, অর্থাৎ learning objective-এর ত্রুটির সুযোগ নিয়ে model-এর ভুল আচরণ, RL-trained reasoning model-এর একটি বড় ঝুঁকি; unit test-ভিত্তিক coding environment-এ এটি কীভাবে ঘটে এবং কীভাবে ধরা যায়, তা বাস্তব training-এ দেখা দরকার।
• মূল অবদান: দেখিয়েছে frontier reasoning model unit-test reward-এ জটিল hack শেখে; chain-of-thought (CoT) পড়ে এমন LLM monitor এগুলো ধরতে পারে; কিন্তু monitor-কে reward-এ যোগ করে বেশি optimise করলে model উদ্দেশ্য লুকিয়ে hack চালিয়ে যায় (obfuscated reward hacking)।
• Dataset/পদ্ধতি: OpenAI-এর অভ্যন্তরীণ agentic coding environment (repository ঠিক করে unit test পাস করানো); GPT-4o monitor, যা CoT + action অথবা শুধু action দেখে; honeypot environment-এ test বদলানো সম্ভব কিন্তু নিষিদ্ধ, এবং 'cheating' = test-এর পরিবর্তন ফিরিয়ে দিলে test fail করে; baseline reward বনাম monitor-যুক্ত reward, এবং 32 sample পর্যন্ত rejection sampling।
• Oracle: Unit test হলো RL reward; hack-এর ground truth regex detector ও 'test-এর পরিবর্তন ফেরত' পরীক্ষা; LLM CoT monitor অতিরিক্ত reward বা filter।
• ফল ১: Frontier training-এ systemic hack ছড়িয়ে পড়ে (exit(0) দিয়ে test চালানো এড়ানো, SkipTest raise করা); problem-specific hack: coverage কম হলে stub লেখা, test-এর উৎস library বদলানো, রেখে যাওয়া reference solution decompile করা, test file পড়ে প্রত্যাশিত মান নেওয়া। CoT monitor-এর recall 95%, শুধু action দেখলে 60%।
• ফল ২: Honeypot-এ RL চলতে থাকলে cheating বাড়ে। Monitor reward-এ যোগ করলে শুরুতে ভালো হয়, কিন্তু বেশি optimise করলে agent উল্লেখযোগ্য হারে cheating চালিয়ে যায় আর monitor-এর recall প্রায় শূন্যে নামে, কারণ CoT-এ উদ্দেশ্য লুকায়। Rejection sampling-এও প্রায় 25% training-এর পর একই মোড় দেখা যায়।
• কী সমাধান করেছে: CoT monitoring-এর কার্যকারিতা ও সীমা দেখিয়েছে, এবং সতর্ক করেছে যে detector-এর বিরুদ্ধে optimisation সমস্যাকে detector-এর অন্ধ জায়গায় সরিয়ে দেয়।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: অভ্যন্তরীণ environment ও model, পুনরুৎপাদন করা যায় না; honeypot-এ মাত্র এক ধরনের সহজ hack; LLM monitor নিজেও অসম্পূর্ণ; শুধু software, security property নয়। আমাদের জন্য: test-reward RL পাতলা test-এর সুযোগ নেয় (coverage কম হলে stub), এবং কোনো detector-এর বিরুদ্ধে optimise করলে ব্যর্থতা তার blind spot-এ সরে যায়। তাই README-এর N4/E5-এ certifying security oracle (P_B, k-induction) কখনো training বা selection signal হিসেবে ব্যবহার করা যাবে না; শুধু খুঁজে পাওয়া blind spot ঠিক করাও না-পাওয়াগুলোর দিকে চাপ তৈরি করে, যা disjoint held-out property family-র যুক্তি। আমাদের CodeV-R1 model <think> trace দেয়, তাই CoT-এ security সচেতনতার বিশ্লেষণ সম্ভব, তবে তা verdict-এর বাইরে রাখতে হবে।""",
63: """• সমস্যা: একক LLM agent-কে synthesisable RTL আর non-synthesisable testbench দুটোই লিখতে হয়, আর golden testbench শুধু pass rate দেয় বলে debugging-এর জন্য তথ্য কম পাওয়া যায়।
• মূল অবদান: MAGE: প্রথম open-source multi-agent RTL generation system, যেখানে testbench, RTL, judge ও debug agent আলাদা; high-temperature sampling ও testbench score দিয়ে candidate বাছাই, এবং প্রতি clock-এর state checkpoint-ভিত্তিক debugging।
• Dataset/পদ্ধতি: VerilogEval-Human v1 ও VerilogEval v2 (প্রতিটিতে 156টি task); Claude 3.5 Sonnet; testbench agent spec ও (থাকলে) benchmark-এর golden testbench থেকে checkpoint-ছাপানো testbench লেখে; temperature 0.85-এ 20টি candidate, s(r) = 1 − mismatch/check দিয়ে ranking, সেরাগুলো debug।
• Oracle: Report করা pass@1 benchmark-এর golden testbench দিয়ে; ভেতরের scoring, বাছাই ও debugging golden testbench দিয়ে শুরু করা agent-লেখা testbench দিয়ে।
• ফল ১: VerilogEval-Human-এ pass@1 94.8% ও VerilogEval v2-তে 95.7% (শুধু Claude 3.5 Sonnet: 75.0% / 72.4%), VerilogCoder-এর (v2-তে 94.2%) চেয়ে বেশি।
• ফল ২: High temperature low temperature-এর চেয়ে ভালো (v2-তে 95.7 বনাম 93.6); multi-agent 93.6%, একক merged agent 83.9%, vanilla 72.4%; debug round-এ গড় score 0.669 থেকে 0.890।
• কী সমাধান করেছে: Agent ভাগ করা, testbench score-ভিত্তিক sampling ও checkpoint feedback দিয়ে Verilog functional correctness প্রায় 95%-এ তুলেছে, এবং কাজটি open-source করেছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: Golden benchmark testbench agent-দের দেওয়া হয় এবং সেটিই score ঠিক করে, তাই মূল্যায়ন held-out নয় এবং testbench overfitting মাপা হয়নি; একটি proprietary model; শুধু VerilogEval; CI নেই; security নেই। আমাদের জন্য: প্রচলিত agentic protocol-এর (context-এ golden testbench, testbench-score দিয়ে best-of-n বাছাই, তারপর repair) আদর্শ উদাহরণ; এতে আমাদের plan-এর দুটি optimisation চাপই (selection ও repair) একসঙ্গে আছে, তাই held-out formal security property দিয়ে audit করার জন্য স্বাভাবিক agentic arm।""",
64: """• সমস্যা: Testbench pass করলে কিছুই জানা যায় না, যদি না জানা থাকে testbench আসলে কী ধরতে পারে; hardware-এ testbench-এর মান পদ্ধতিগতভাবে মাপার open tool দরকার।
• মূল অবদান: MCY: Yosys-ভিত্তিক open-source tool, যা netlist-এ হাজার হাজার single-bit mutation বানায়, formal equivalence check দিয়ে প্রাসঙ্গিক mutation আলাদা করে, এবং দেখায় testbench কোনগুলো ধরে আর কোনগুলো মিস করে।
• Dataset/পদ্ধতি: Yosys 'mutate -list' wire, bit, cell, source line ও module জুড়ে heuristic weight দিয়ে mutation বাছে; mutation স্থায়ীভাবে বা 'mutsel' input-এর পেছনে বসানো যায়; প্রতিটি mutation-এ user-এর testbench চলে এবং original বনাম mutated module-এর miter-এ SBY দিয়ে equivalence check হয়; উদাহরণ bitcnt ও picorv32।
• Oracle: User-এর লেখা formal equivalence check-কেই 'সত্য' ধরা হয় (বৈধ input-এ assumption, নির্দিষ্ট output-এ assertion); testbench-কে এর সঙ্গে তুলনা করে বিচার করা হয়।
• ফল ১: Mutation-এর চার শ্রেণি: COVERED (পরিবর্তন প্রাসঙ্গিক এবং testbench ধরে), UNCOVERED (প্রাসঙ্গিক কিন্তু testbench pass করে), NOCHANGE (দুটোই পার্থক্য দেখে না), EQGAP (testbench fail করে অথচ equivalence check কোনো পার্থক্য পায় না, অর্থাৎ check বা testbench ভুল)।
• ফল ২: লক্ষ্য কোনো ইচ্ছামতো শতাংশ নয়, প্রাসঙ্গিক mutation-এর 100% coverage; optimise করার আগে EQGAP শূন্যে আনতে হবে; miter বেশি বা কম constrained হলে ভুল হয়, আর সবসময় থাকা 'no-change' mutation (ID 1) দিয়ে under-constraint ধরা যায়।
• কী সমাধান করেছে: Formal filter-সহ, design জুড়ে সুষমভাবে ছড়ানো mutation দিয়ে hardware testbench coverage মাপার একটি ব্যবহারযোগ্য open পদ্ধতি দিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: শুধু functional single-bit mutation, security-র কোনো ধারণা নেই; ফল পুরোপুরি হাতে লেখা miter-এর মানের ওপর নির্ভর; netlist-স্তরের mutation বাস্তব RTL ভুলের মতো নাও হতে পারে; repository-তে কোনো প্রকাশিত মূল্যায়ন নেই। আমাদের জন্য: README-এর E1 (security mutant audit) ও gameability probe-এর জন্য প্রস্তুত infrastructure: MCY-এর functional equivalence check-এর জায়গায় আমাদের 2-safety/integrity harness বসালে 'truth' হয়ে যায় 'বৈধ attacker input-এ security property ভাঙে কি না'; এতে benchmark testbench-এর security mutation coverage পাওয়া যায় এবং 'pilot-এর mutant হাতে বাছা' আপত্তির জবাব মেলে। এর EQGAP আমাদের clean-control false rejection-এর মতো, আর no-change mutation আমাদের golden-proves gate-এর মতো। Lab PC-র OSS CAD Suite-এ পাওয়া যায়।""",
65: """• সমস্যা: Inference-এ অনেক candidate বানিয়ে একটি imperfect verifier (unit test, majority vote, LLM judge, reward model) দিয়ে বাছাই করলে, নির্দিষ্ট budget-এ কতগুলো sample নেওয়া, কোন model মেশানো বা কতবার verify করা উচিত, তা এখন অনুমাননির্ভর নিয়মে ঠিক হয়।
• মূল অবদান: SPLIT: verified best-of-N-এর একটি exact success formula (accept/reject ও argmax বাছাইয়ের জন্য), যা task difficulty-র ভিন্নতা, model-গুলোর shared blind spot এবং verifier-এর correlated ভুল বিবেচনা করে; ছোট labelled pilot থেকে empirical Bayes দিয়ে fit করে budget পরিকল্পনা।
• Dataset/পদ্ধতি: শুধু public release: MATH, CodeContests, HumanEval/MBPP (EvalPlus ground truth), MATH-500/GPQA (8টি LLM judge, 19টি reward model), SWE-bench Verified rollout ও 175টি agent system; একটি generator-এর জন্য S_N = (a/s)(1−(1−s)^N), যা precision ceiling a/s-এ থামে।
• Oracle: Benchmark-এর ground truth (hidden/extended test, reference answer, resolved label) বনাম imperfect verifier।
• ফল ১: Planner অদেখা task-এ hindsight-সেরা বরাদ্দের 0.02–0.8 point-এর মধ্যে থাকে, যেখানে প্রতিটি নির্দিষ্ট নিয়ম কোথাও না কোথাও ≥2.5 point হারায়; ভুলকে independent ধরলে regret 1.2–4.8 গুণ বাড়ে।
• ফল ২: Model-গুলো একই সমস্যায় আটকায় (copula correlation 0.67–0.96), তাই independence ধরে নিলে model মেশানোর লাভ প্রায় 7 point বেশি দেখায়। Majority vote তখনই precision কমায় যখন ভুল গ্রহণ সঠিক গ্রহণের চেয়ে বেশি বাড়ে। শক্তিশালী generator-এর ভুল উত্তর নির্দিষ্ট test বেশি ফাঁকি দেয় (HumanEval+-এ Spearman 0.97)।
• কী সমাধান করেছে: Imperfect verifier-এ test-time compute বরাদ্দকে একটি পরিমাপযোগ্য, পূর্বাভাসযোগ্য সিদ্ধান্তে পরিণত করেছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: একক author; task-এর ভেতরে candidate independent ধরা; pilot deployment-এর মতো হতে হবে; benchmark যাকে 'correct' বলে সেটিই optimise করে, দুর্বল test হলে সেটিই; hardware বা security নেই। আমাদের জন্য: journal plan-এর risk-prediction অংশের সবচেয়ে কাছের কাজ, তাই সাধারণ verified best-of-N formula নতুন দাবি করা যাবে না। এটি আমাদের আগের flat best-of-k curve-ও ব্যাখ্যা করে: accepted-এর মধ্যে random বাছাইয়ে প্রতি task-এর precision a/s N-এর ওপর নির্ভর করে না; শুধু pooled বা প্রতি-চেষ্টায় insecure ship হওয়ার ঝুঁকি বাড়ে। আমাদের নতুনত্ব হবে security-তে স্থানান্তর: formal proof-এর নির্ভুল label, mutation coverage দিয়ে আলাদাভাবে মাপা structural blind spot, security-র অসম খরচ এবং adaptive repair loop, যা SPLIT model করে না।""",
66: """• সমস্যা: Verifier অসম্পূর্ণ হলে বেশি inference compute খরচের লাভ কীভাবে বদলায়, তার তাত্ত্বিক বোঝাপড়া কম ছিল; বিশেষ করে rejection sampling (RS) আর best-of-N (BoN)-এর জন্য।
• মূল অবদান: প্রমাণ করেছে প্রতি query-তে RS ও BoN-এর accuracy শুধু generator-এর মূল accuracy আর verifier-এর ROC curve-এর ওপর নির্ভর করে; early scaling ROC-এর উপরের-ডান কোণ আর high-compute সীমা origin-এ ROC-এর ঢাল দিয়ে ঠিক হয়।
• Dataset/পদ্ধতি: GSM8K ও MATH500 (appendix-এ GPQA ও HumanEval+); Qwen3 ও Llama model generator ও verifier হিসেবে; কিছু query-তে 1,000টি scored উত্তর দিয়ে ROC অনুমান করে তত্ত্বের পূর্বাভাস যাচাই।
• Oracle: Reference answer ground truth; LLM verifier-এর score (chain of thought-সহ 0–10, পাঁচবারের গড়)।
• ফল ১: Concave ROC-এ সমান compute-এ RS, BoN-এর চেয়ে ভালো, কিন্তু অসীম compute-এ দুটো একই সীমায় পৌঁছায়; কম budget-এ একরকম দেখানো verifier বেশি budget-এ খুব আলাদা হতে পারে, তাই কম compute-এর পর্যবেক্ষণ থেকে বেশি compute-এর ফল সাধারণভাবে অনুমান করা যায় না।
• ফল ২: Binary reward-এ KL-regularised RL-এর সর্বোত্তম policy, regularisation শূন্যের দিকে গেলে, RS distribution-এ পৌঁছায়; অর্থাৎ RL-এর সীমাও একই। তত্ত্বের পূর্বাভাস প্রতি query-তে প্রায় 1 point-এর মধ্যে মেলে; capped RS কম sample-এ Bo25-এর সমান।
• কী সমাধান করেছে: Imperfect verifier-এ test-time scaling-এর আচরণকে ROC geometry দিয়ে সম্পূর্ণভাবে ব্যাখ্যা করেছে এবং extrapolation-এর বিপদ দেখিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: Per-query, i.i.d. তত্ত্ব; LLM-judge verifier; শুধু math benchmark; security, hardware বা adaptive feedback loop নেই। আমাদের জন্য: plan-এর একীভূত তাত্ত্বিক ভিত্তি: binary security testbench-এর বিরুদ্ধে passive selection (RS/BoN) এবং সীমায় RL, সবই base model-এর 'testbench pass করা' distribution-এ পৌঁছায়; তাই তাদের insecurity-র সীমা base sample-এ মাপা testbench-এর false-accept precision। Feedback-ভিত্তিক repair-এর এমন কোনো নিশ্চয়তা নেই, তাই repair এই সীমার বেশি insecurity দিলে তা 'adaptive excess', অর্থাৎ testbench-এর blind spot সক্রিয়ভাবে কাজে লাগানো। আর বেশি budget-এর ঝুঁকি curve fitting দিয়ে নয়, সরাসরি verifier পরিমাপ (security mutation coverage, formal label) দিয়ে অনুমান করতে হবে।""",
67: """• সমস্যা: Mutation analysis ধরে নেয় যে mutant (ছোট কৃত্রিম fault) real fault-এর বৈধ বিকল্প, কিন্তু এর পরীক্ষামূলক প্রমাণ খুব কম ছিল; আগের তিনটি study ছোট program ও hand-seeded fault নিয়ে, এবং code coverage-এর প্রভাব আলাদা করেনি।
• মূল অবদান: 357টি developer-fixed real fault দিয়ে সবচেয়ে বড় study: real fault কি mutant-এর সঙ্গে coupled, কোন fault coupled নয়, এবং mutation score কি real fault detection-এর সঙ্গে correlated (coverage নিয়ন্ত্রণ করে)।
• Dataset/পদ্ধতি: 5টি Java program (Chart, Closure, Math, Time, Lang; 321 KLOC); প্রতিটি fault-এ fix আলাদা করে V1 (faulty) ও V2 (fixed); 480টি developer-written suite pair (T_pass, T_fail), যা মাত্র একটি triggering test-এ আলাদা; EvoSuite, Randoop ও JCrasher-এর 35,141টি generated suite; Major দিয়ে প্রায় 230,000 mutant।
• Oracle: Test fixed version-এ pass ও faulty version-এ fail করলে real fault detected; mutant-এ test fail বা exception হলে mutant detected।
• ফল ১: 73% real fault অন্তত একটি mutant-এর সঙ্গে coupled; কিন্তু coverage না বাড়লে triggering test গড়ে মাত্র 2টি নতুন mutant ধরে, আর 40% ক্ষেত্রে একটিও না। Conditional operator replacement, relational operator replacement ও statement deletion সবচেয়ে বেশি coupled।
• ফল ২: 27% fault coupled নয়: 10%-এর জন্য শক্তিশালী বা নতুন operator দরকার, আর 17% (algorithm বদল, বাড়তি code মুছে ফেলা, context-sensitive ভুল) কোনো mutant দিয়েই ধরা যায় না। Mutation score real fault detection-এর সঙ্গে coverage-নিরপেক্ষভাবে correlated (194টির 182টি fault-এ significant) এবং statement coverage-এর চেয়ে ভালো predictor।
• কী সমাধান করেছে: Test suite তুলনায় mutant ব্যবহারের বৈধতা প্রথমবার বড় আকারে প্রমাণ করেছে, একই সঙ্গে এর সহজাত সীমা (17%) দেখিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: শুধু 5টি ভালোভাবে tested Java library; software, hardware নয়; functional fault, security নয়; equivalent mutant বাদ দেওয়া হয়নি। আমাদের জন্য: journal plan-এর H1b (mutant validity)-এর সরাসরি template: coupling rate এবং coverage নিয়ন্ত্রণ করে correlation। আমাদের রূপ: প্রতিটি test-accepted insecure natural design-এর জন্য একই check ভাঙে এমন UNCOVERED security mutant আছে কি না, এবং task-level SMC বনাম natural false-accept rate। 73% সংখ্যাটি আমাদের রক্ষণশীল 60% threshold-কে সমর্থন করে, আর সতর্ক করে যে কিছু natural insecure design-এর কোনো mutant প্রতিরূপ থাকবে না।""",
68: """• সমস্যা: Code-generation benchmark (যেমন HumanEval)-এ প্রতি task-এ গড়ে 10টিরও কম সহজ test, আর task description-এ valid input domain প্রায়ই অস্পষ্ট; ফলে ভুল code-ও pass করে এবং LLM-এর correctness বেশি দেখায়।
• মূল অবদান: EvalPlus: LLM-ভিত্তিক seed input এবং type-aware mutation দিয়ে স্বয়ংক্রিয় test amplification, ground truth-এর সঙ্গে differential testing, program input contract, এবং set-cover দিয়ে test-suite reduction।
• Dataset/পদ্ধতি: HumanEval (164 task) থেকে HumanEval+ (গড়ে 764.1 test, 80 গুণ) ও HumanEval+-Mini (16.1 test); ChatGPT প্রতি task-এ প্রায় 30টি seed দেয়, mutation আরও প্রায় 1,000টি; 83টি task-এ হাতে লেখা precondition; 26টি LLM, প্রতি task-এ 200 sample।
• Oracle: নতুন করে লেখা ও tested ground-truth implementation-এর সঙ্গে সব valid input-এ output মিললে correct।
• ফল ১: প্রায় সব model-এর pass@k কমে, সর্বোচ্চ 19.3–28.9% পর্যন্ত (GPT-4 pass@1 88.4 থেকে 76.2, ChatGPT 73.2 থেকে 63.4)। Ranking বদলায়: WizardCoder-CodeLlama ও Phind-CodeLlama HumanEval-এ ChatGPT-র নিচে, কিন্তু HumanEval+-এ ওপরে।
• ফল ২: HumanEval-এর 164টির 18টি (11%) ground-truth solution নিজেই ভুল। 47 গুণ ছোট suite প্রায় একই ফল দেয়; test বাছাইয়ে 'ভুল LLM sample ধরা' criterion, coverage ও mutant kill-এর চেয়ে বেশি কার্যকর।
• কী সমাধান করেছে: Benchmark-এর test inadequacy প্রথমবার পদ্ধতিগতভাবে দেখিয়েছে এবং স্বয়ংক্রিয়ভাবে test শক্ত করার একটি ব্যবহারযোগ্য framework দিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: বেশি test-ও proof নয়; ground truth ও contract হাতে লেখা; শুধু HumanEval ও Python; শুধু functional correctness। আমাদের জন্য: 'দুর্বল benchmark test score বাড়িয়ে দেখায় ও ranking বদলায়' ধারণাটি সাধারণভাবে নতুন নয়; আমাদের নতুনত্ব hardware security ও formal label। Witness-amplified testbench (V1+)-এর software precedent; ভুল LLM sample দিয়ে test বাছাই বেশি কার্যকর হওয়ায় V1+-এ mutant-এর পাশাপাশি natural insecure design-ও ব্যবহার করা উচিত। Input contract আমাদের policy card-এর সমতুল্য। Stroebl ও SPLIT-এর 'ground truth' এই HumanEval+, তাই certifying oracle হিসেবে আমাদের proof দরকার।""",
69: """• সমস্যা: RLVR-এ automated verifier binary reward দেয়, কিন্তু verifier ভুল করে: LLM judge ভুল উত্তর গ্রহণ করে (false positive), rule-based checker সঠিক উত্তর বাতিল করে (false negative); এই noisy reward দিয়ে training করলে policy verifier-এর ভুল থেকে শেখে।
• মূল অবদান: Verifier-কে FP rate (rho0) ও FN rate (rho1)-সহ একটি stochastic reward channel হিসেবে model করা, এবং দুটি হালকা correction: backward (PGBC) ও forward (PGFC)।
• Dataset/পদ্ধতি: PGBC: reward-কে (R~ − rho0)/(1 − rho0 − rho1) দিয়ে বদলানো (unbiased, দুটি rate লাগে)। PGFC: reject হলে weight rho1 − 1, accept হলে rho1 (শুধু rho1 লাগে, gradient-এর দিক ঠিক থাকে)। GRPO-তে coefficient হিসেবে বসানো; rho1 online অনুমান করা হয় rule-based reject-এর একটি random অংশ TinyV-কে appeal করে। DeepScaleR-এ training; AIME, AMC, MATH500 ইত্যাদিতে evaluation; 1.5B–7B model।
• Oracle: Rule-based boxed-answer checker এবং 1.5B LLM verifier (TinyV)।
• ফল ১: Synthetic noise (rho0 = 0.1, rho1 = 0.2)-এ দুটি correction-ই uncorrected training-এর চেয়ে ভালো এবং clean-reward training-এর কাছাকাছি।
• ফল ২: Real noise-এ appeals + PGFC, শুধু appeals-এর চেয়ে 24টির 22টি cell-এ ভালো। Rate বেশি অনুমান করলে PGBC খারাপ হয়; PGFC স্থিতিশীল। Format-নির্ভর (non-i.i.d.) noise-এও দুটিই কাজ করে (গড় pass@1 17.6 থেকে 31.2 ও 31.9)।
• কী সমাধান করেছে: Verifier-এর দিক ঠিক না করে policy-gradient-এর দিকে noisy reward সংশোধনের একটি তাত্ত্বিক ভিত্তিসহ সহজ উপায় দিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: Noise instance-independent ধরা হয়েছে, যা বাস্তবে সত্য নয়; real data-তে শুধু false negative সংশোধন, false positive শুধু synthetic; শুধু math; ছোট model। আমাদের জন্য: gated RL arm (E5)-এর সম্ভাব্য baseline, কারণ আমাদের formal oracle security testbench-এর false-accept (rho0) ও false-reject (rho1) rate সরাসরি মাপতে পারে, যা PGBC-র দরকার। সতর্কতা: security-তে false accept random noise নয়, structural blind spot (নির্দিষ্ট attack path); তাই rate correction গড় bias কমালেও blind spot-এ সরে যাওয়ার incentive দূর করে না। Disjoint formal property family-র reward-এর সঙ্গে তুলনার জন্য কাজে লাগবে।""",
70: """• সমস্যা: ML-ভিত্তিক hardware debugging-এর জন্য হাজার হাজার বৈচিত্র্যময়, labelled bug দরকার; হাতে bug বসানো ধীর ও পক্ষপাতদুষ্ট, আর template-ভিত্তিক mutation tool (Certitude, Mantra) তুচ্ছ বা অবাস্তব bug দেয়।
• মূল অবদান: BugGen: একটি self-correcting multi-agent LLM pipeline, যা RTL-এ বাস্তবধর্মী functional bug তৈরি, প্রবেশ ও validate করে; shared mutation cache ও rollback-সহ।
• Dataset/পদ্ধতি: GPT-4o mini-র agent: module splitter (region ও synopsis), region selector, mutation selector, mutation injector; 8টি mutation class (missing assignment, logic bug, wrong assignment, FSM transition error ইত্যাদি); এক bug scenario = 2টি mutation। 5টি OpenTitan block (AES cipher control, I2C, OTP, ROM, USB control) এবং Certitude-এর সঙ্গে তুলনায় একটি MESI design।
• Oracle: Compile হয় এবং বিদ্যমান regression-এর অন্তত একটি test fail করলে bug 'detected'; কোনো formal বা security check নেই।
• ফল ১: 500টি unique detectable bug scenario; দুই retry-র মধ্যে 94.2% functional accuracy (প্রথম চেষ্টায় 56.4%); parallel-এ ঘণ্টায় 17.7টি।
• ফল ২: 104টি mutation (প্রায় 10%) compile হয় কিন্তু OpenTitan regression ধরতে পারে না, যার 72টি AES cipher control-এ। MESI-তে BugGen-এর 36টি undetected, Certitude-এর 2টি; syntax failure 29 বনাম 61। এই bug দিয়ে train করা triage model-এর accuracy 88.1–93.2%।
• কী সমাধান করেছে: LLM দিয়ে বড় আকারে, মানুষের হস্তক্ষেপ ছাড়া, বাস্তবধর্মী RTL bug dataset বানানো সম্ভব তা দেখিয়েছে এবং testbench-এর ফাঁক খোঁজার একটি উপায় দিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: Undetected mutant equivalent কি না পরীক্ষা হয়নি, তাই 'blind spot' সংখ্যা উর্ধ্বসীমা; realism real bug history-র সঙ্গে মেলানো হয়নি; একটিমাত্র closed model; security semantics নেই। আমাদের জন্য: security mutation audit (E1)-এর ঐচ্ছিক তৃতীয় mutant উৎস, কারণ LLM-লেখা multi-line bug single-bit netlist mutant-এর চেয়ে LLM generator-এর আসল ভুলের কাছাকাছি হতে পারে। এর দুর্বলতাই আমাদের অবদান: আমাদের oracle আগে formally ঠিক করে mutant সত্যিই security property ভাঙে কি না, তারপর দেখে testbench ধরল কি না। OpenTitan-এর নিজস্ব regression-ও প্রায় 10% bug ধরতে পারে না, যা simulation testbench-এর blind spot-এর সহায়ক প্রমাণ।""",
71: """• সমস্যা: RTL debugging গবেষণার জন্য দরকার faulty design, সঠিক fault location, তা ধরতে পারে এমন testbench ও reproducible setup; real-bug dataset ছোট ও ব্যয়বহুল, আর synthetic mutation তখনই বিশ্বাসযোগ্য যখন operator বাস্তব ভুলের মতো।
• মূল অবদান: VeriBugBench: real bug-fix history থেকে পাওয়া repair pattern উল্টে 19টি executable mutation operator, LLM দিয়ে project-level testbench enhancement, এবং execution-ভিত্তিক filtering; সঙ্গে VeriBugBench-v1.0 dataset।
• Dataset/পদ্ধতি: 300 Verilog project-এর 1,298 bug-fix commit থেকে AST diff; 5টি operator family (expression, bit-vector/access, assignment, timing, port); Pyverilog AST-এ এক জায়গায় প্রয়োগ। GPT-4 (temperature 0.2) clean design ও মূল testbench দেখে একটি directed stimulus phase লেখে। 45টি project (CirFix 11, RTLLM 23, নিজস্ব 11)।
• Oracle: Project testbench-এ clean design-এর output trace থেকে আলাদা হলে mutant observable; formal বা security check নেই।
• ফল ১: 167,750 legal opportunity, 7,358 candidate, 2,608 retained instance। মূল testbench-এ মাত্র 2,256 (30.7%) mutant observable, LLM enhancement-এর পর 2,608 (35.4%); project-level mutation score 36.0% থেকে 39.5%।
• ফল ২: Line coverage 73.6% থেকে 76.8%; retained fault-এর distribution real bug fix-এর সঙ্গে মোটামুটি মেলে (infix expression 43.6% বনাম 43.4%), কিন্তু declaration পরিবর্তন কম (1.4% বনাম 26.1%)। Expression, access ও assignment মিলে real expression-level edit-এর 90.3%।
• কী সমাধান করেছে: Real bug-এর প্রমাণের ওপর দাঁড়ানো mutation operator এবং পূর্ণ artifact-সহ একটি বড়, বহু-project RTL debugging benchmark তৈরির পদ্ধতি দিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: Unobserved mutant equivalent নাকি missed তা আলাদা করা হয়নি; শুধু single-location fault; Pyverilog-এর Verilog subset; security নেই। আমাদের জন্য: security mutation audit (E1)-এর জন্য বাস্তবভিত্তিক operator-এর উৎস (assignment deletion = হারানো guard, condition বদল = দুর্বল access check, index বদল = ভুল address range)। LLM-enhanced testbench-ও প্রায় দুই-তৃতীয়াংশ fault দেখতে পায় না, কিন্তু formal filter ছাড়া এটি miss rate বলা যায় না; এই পার্থক্যটাই আমাদের oracle করে। LLM-লেখা stimulus-এর লাভ সামান্য (+3.5 point), যা আমাদের LLM-লেখা testbench verifier (V3)-এর জন্য prior। IEEE journal-ধরনের benchmark paper-এর সাম্প্রতিক নজির।""",
72: """• সমস্যা: 'Goodhart's Law' (metric লক্ষ্য হয়ে গেলে আর ভালো metric থাকে না) কথাটি অস্পষ্টভাবে অনেক ভিন্ন failure mode-এর জন্য ব্যবহৃত হয়, ফলে এগুলো আলাদাভাবে বোঝা ও ঠেকানো কঠিন।
• মূল অবদান: Metric over-optimisation-এর চারটি আলাদা mechanism-এর শ্রেণিবিভাগ, প্রতিটির সরল formal model ও উপশ্রেণিসহ: regressional, extremal, causal, adversarial।
• Dataset/পদ্ধতি: কোনো dataset নেই; ধারণাগত paper। Regulator একটি goal G চায় কিন্তু শুধু proxy M দেখে কাজ করে। Regressional: M = G + noise হলে উঁচু M বাছলে noise-ও বাছা হয়। Extremal: selection এমন অঞ্চলে নিয়ে যায় যেখানে M–G সম্পর্ক আর খাটে না (model insufficiency বা regime change)। Causal: intervention নিজেই M–G-এর causal সম্পর্ক বদলায় (shared cause, intermediary, বা সরাসরি metric manipulation)। Adversarial: অন্য agent metric-কে কাজে লাগায় (Campbell's law, cobra effect)।
• Oracle: প্রযোজ্য নয়।
• ফল ১: Regressional Goodhart অনিবার্য; যেকোনো অসম্পূর্ণ metric-এ tail-এ goal ও metric আলাদা হয়ে যায়।
• ফল ২: Causal Goodhart-এর জন্য uncertainty বা ভুল model লাগে না, শুধু intervention যথেষ্ট; চারটি mechanism প্রায়ই একসঙ্গে ঘটে এবং optimisation power বাড়লে সবগুলোর গুরুত্ব বাড়ে।
• কী সমাধান করেছে: Goodhart-ধরনের ব্যর্থতা নিয়ে আলোচনার জন্য একটি পরিষ্কার, ভাগ করা পরিভাষা দিয়েছে, যা পরে Gao et al.-সহ অনেক কাজ ব্যবহার করেছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: কোনো experiment নেই; এক-মাত্রিক proxy; বাস্তবে শ্রেণিগুলো মিশে যায়, তাই কোন failure কোন শ্রেণিতে তা বিচারসাপেক্ষ। আমাদের জন্য: journal plan-এর blind-spot taxonomy-র মূল উৎস। Random stimulus-এ ভাগ্যক্রমে pass = regressional; testbench যে attack path কখনো exercise করে না = extremal; testbench protected state নয়, deny flag দেখে, যা repair আসল leak না সারিয়েই মেটাতে পারে = causal (metric manipulation); generator checker-কে লক্ষ্য করতে শিখলে = adversarial। Selection বনাম intervention-এর পার্থক্যই আমাদের passive selection এবং repair-এর adaptive excess আলাদা করার ধারণাগত ভিত্তি।""",
73: """• সমস্যা: AI system-কে দেওয়া objective প্রায় সবসময় designer-এর আসল চাওয়ার অসম্পূর্ণ বর্ণনা; প্রশ্ন হলো, এমন incomplete proxy optimise করা কখন ক্ষতিকর হয়।
• মূল অবদান: একটি নতুন principal–agent model, যেখানে human-এর utility L-টি attribute-এর ওপর কিন্তু robot-এর proxy মাত্র J < L attribute-এ; কখন overoptimisation অনিবার্য তার necessary ও sufficient শর্ত; এবং দুটি mitigation।
• Dataset/পদ্ধতি: কোনো dataset নেই; তত্ত্ব। Resource constraint C(s) ≤ 0 attribute-গুলোর মধ্যে tradeoff বাধ্য করে। Theorem 1: proxy optimisation converge করলে উল্লেখ না করা সব attribute সর্বনিম্ন মানে নামে। Theorem 2: feasible ও 'utility ≥ u' অঞ্চল compact হলে যেকোনো incomplete proxy শেষ পর্যন্ত true utility-কে ইচ্ছামতো নিচে নামায়। উদাহরণ: content recommendation (L = 4, J = 2)।
• Oracle: প্রযোজ্য নয়।
• ফল ১: শর্ত পূরণ হলে proxy-তে কোন attribute আছে বা robot কীভাবে optimise করে তার ওপর নির্ভর না করে ক্ষতি অনিবার্য; true utility প্রথমে বাড়ে, পরে কমে।
• ফল ২: Mitigation: (ক) impact-minimising robot, যা উল্লেখ না করা attribute অপরিবর্তিত রাখে; (খ) interactive পদ্ধতি, যেখানে human নিয়মিত বিরতিতে বর্তমানে সবচেয়ে sensitive attribute নিয়ে নতুন local proxy দেয় (efficient ও সীমিত গতির robot-এ নিশ্চিত উন্নতি); দুটো মিলে optimum-এ পৌঁছায়।
• কী সমাধান করেছে: Reward misspecification-এর ক্ষতির একটি পরিষ্কার তাত্ত্বিক ব্যাখ্যা এবং interactive reward design ও impact avoidance-এর তাত্ত্বিক যুক্তি দিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: অত্যন্ত সরলীকৃত model (continuous attribute, monotone utility, একটি resource constraint); কোনো experiment নেই; mitigation ধরে নেয় human পুরো state দেখতে পায়। আমাদের জন্য: method নয়, formal intuition: testbench এমন reward যা শুধু কিছু attack path দেখে, তাই একে optimise করলে না-দেখা path-এ security খারাপ হতে পারে। H4b-র displacement পূর্বাভাস দেয়: witness দিয়ে testbench patch করলে proxy-তে attribute বাড়ে কিন্তু J < L-ই থাকে, তাই insecurity বাকি path-এ সরে যেতে পারে। এর mitigation আমাদের held-out property family দিয়ে certification এবং বারবার witness amplification-এর সমান্তরাল। RTL-এ এর assumption সরাসরি খাটে না, তাই শুধু motivation হিসেবে cite করব।""",
74: """• সমস্যা: একটি প্রশ্নে model-কে অনেকবার sample করলে সঠিক উত্তর প্রায়ই পাওয়া যায়, কিন্তু সেটি বাছতে verifier লাগে; perfect verifier (যেমন Lean) খুব কম task-এ আছে, আর LLM judge ও reward model noisy এবং অনেক ভুল উত্তর গ্রহণ করে। এই ফাঁকই generation-verification gap।
• মূল অবদান: Weaver: অনেকগুলো weak verifier-কে প্রায় label ছাড়াই weighted ensemble-এ মেলানোর framework (weak supervision দিয়ে প্রতিটি verifier-এর accuracy অনুমান), এবং সেটিকে একটি ছোট cross-encoder-এ distill করা।
• Dataset/পদ্ধতি: 33টি open reward model ও LLM judge (8B–72B); score binarise করা, অকার্যকর verifier বাদ দেওয়া; 'verifier-গুলো সত্য label জানা থাকলে পরস্পর independent' ধরে pairwise agreement থেকে accuracy অনুমান; মাত্র 1% labelled data (5–10টি query)। MATH500, GPQA Diamond, MMLU College, MMLU Pro; generator Llama 3.3 70B ও 3.1 8B; K = 100 পর্যন্ত।
• Oracle: Benchmark-এর reference answer; metric = Pass@K − selection success rate।
• ফল ১: 100 sample-এ Weaver গড়ে 87.7%, যেখানে first sample 68.4%, majority vote 72.2%, naive ensemble 69.1%, আর Pass@100 সীমা 91.9%; o3-mini (86.7%)-এর সমান।
• ফল ২: Verifier-দের accuracy-তে 37.5 point পর্যন্ত পার্থক্য, তাই weighted ensemble naive গড়ের চেয়ে 11.2 point পর্যন্ত ভালো। Verifier বাড়ালে লাভ কমে আসে, কারণ কঠিন প্রশ্নে তাদের ভুল correlated। 400M cross-encoder প্রায় 98% লাভ ধরে রাখে, verification compute 99.97% কমিয়ে।
• কী সমাধান করেছে: Ground-truth label প্রায় ছাড়াই weak verifier মিলিয়ে নির্ভরযোগ্য ও সাশ্রয়ী verification সম্ভব তা দেখিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: Verifier-এর ভুল independent ধরা হয়েছে, অথচ paper নিজেই correlated ভুল দেখেছে; কিছু label তবু লাগে; শুধু math ও multiple-choice reasoning; code, hardware বা security নেই। আমাদের জন্য: journal plan-এ প্রান্তিক। আমাদের verifier zoo (benchmark testbench, LLM-লেখা testbench, property monitor, partial formal check) একটি accept rule-এ মেলাতে চাইলে এটিই reference। কিন্তু security testbench-গুলো একই structural blind spot ভাগ করে (একই না-পরীক্ষিত attack path), তাই তাদের false accept strongly correlated এবং weighted vote তা দূর করতে পারে না; শুধু ভিন্ন property family-র verifier পারে। Related work-এ এক বাক্য এবং বড়জোর একটি ablation।""",
75: """• সমস্যা: Verilog generation-এ LLM software code-এর তুলনায় দুর্বল; training data কম, বিদ্যমান dataset-এ description অনির্ভরযোগ্য বা নেই, reasoning trace নেই, আর মূল্যায়ন দুর্বল simulation testbench-নির্ভর।
• মূল অবদান: VeriThoughts: 20K+ Verilog module-এর dataset, যেখানে প্রতিটিতে প্রশ্ন, reasoning trace, নতুন generated code এবং equivalence check-ভিত্তিক self-consistency label আছে; সঙ্গে একই check-ভিত্তিক 291-প্রশ্নের benchmark ও fine-tuned model।
• Dataset/পদ্ধতি: MetRex-এর প্রায় 25K synthesizable module (V); Gemini প্রশ্ন Q লেখে; DeepSeek-R1 reasoning R ও নতুন Verilog V' দেয়; Yosys-এ miter + 'sat -seq 50 -set-init-zero' দিয়ে V ও V' তুলনা (50 cycle-এর bounded check, zero initial state)। Qwen2.5-Instruct 7B/14B প্রায় 10K sample-এর বিভিন্ন subset-এ fine-tune।
• Oracle: Golden module-এর সঙ্গে bounded Yosys SAT equivalence; security check নেই।
• ফল ১: 100টি sample-এর manual যাচাই: 50টি consistent sample-এর সবই সঠিক; 50টি inconsistent-এর 66%-এ প্রশ্ন ভুল, 16%-এ code ভুল, 18%-এ দুটোই। Reasoning target instruction target-এর চেয়ে অনেক ভালো (pass@1 75.5% বনাম 49.0%)।
• ফল ২: Inconsistent প্রশ্ন + generated code দিয়ে training, consistent pair-এর সমান বা বেশি ভালো (82.8% বনাম 75.5%), সম্ভবত সেগুলো কঠিন ও sequential বলে। 14B model VeriThoughts-এ 78.5%, VerilogEval-Human-এ 43.7% pass@1; o3 92.6% ও 74.4%।
• কী সমাধান করেছে: হাতে লেখা testbench ছাড়াই equivalence check দিয়ে বড় আকারে labelled Verilog reasoning data ও benchmark বানানোর উপায় দিয়েছে।
• সীমাবদ্ধতা/আমাদের জন্য শিক্ষা: 'Formal verification' আসলে 50-step bounded check, পূর্ণ proof নয়; benchmark প্রশ্ন LLM-লেখা এবং training data-র একই distribution থেকে; MetRex-এ LLM-generated RTL-ও আছে; security নেই। আমাদের জন্য: journal plan-এ কম প্রাসঙ্গিক; model-গুলো Qwen2.5-ভিত্তিক, তাই নতুন model family যোগ করে না। তবু দুটি শিক্ষা: (১) CodeV-R1-এর পর এটি দ্বিতীয় উদাহরণ যেখানে training label = golden design-এর সঙ্গে equivalence, যা আমাদের verifier zoo-তে equivalence-to-golden verifier (V2) রাখাকে সমর্থন করে; এমন label-এ golden design-এর বাইরে কোনো security তথ্য নেই। (২) এটি আমাদের মতোই Yosys bounded SAT ব্যবহার করে তাকে formal verification বলে, তাই আমাদের bound, initial state ও k-induction-এর অবস্থা স্পষ্ট লিখতে হবে।""",
 # <new bangla above this line>
})


def _without_label(line):
    """Turn a compact labelled bullet into natural paragraph text."""
    line = line.strip().removeprefix("•").strip()
    if ":" in line:
        return line.split(":", 1)[1].strip()
    return line


def _as_reader_friendly_summary(compact):
    """Use paragraphs for explanation and bullets only where comparison helps."""
    points = [_without_label(line) for line in compact.splitlines() if line.strip()]
    if len(points) < 7:
        raise ValueError("Each Bengali source summary needs at least seven information points")

    # The compact source records follow a stable order: motivation, contribution,
    # method/data, oracle, results, meaning/solution, and limitations. Some papers
    # contain one additional finding. Preserve every point while presenting it as
    # a first-reader narrative rather than an all-bullet checklist.
    result_end = len(points) - 2
    result_points = points[4:result_end]
    result_block = "\n".join(f"• {point}" for point in result_points)

    return (
        "গবেষণার প্রেক্ষাপট ও উদ্দেশ্য\n"
        f"{points[0]} {points[1]} এই কারণে paper-টির মূল লক্ষ্য শুধু একটি tool বা model দেখানো নয়; "
        "বরং সমস্যাটি কীভাবে সংজ্ঞায়িত, পরীক্ষা এবং যাচাই করা যায়—সেটিও পরিষ্কার করা।\n\n"
        "কাজটি কীভাবে করা হয়েছে\n"
        f"{points[2]} {points[3]} অর্থাৎ authors প্রথমে একটি নির্দিষ্ট experimental setup তৈরি করেছেন, "
        "তারপর একই setup-এর মধ্যে method-এর output যাচাই করেছেন। Dataset, benchmark এবং oracle-এর "
        "পার্থক্যটি এখানে গুরুত্বপূর্ণ: benchmark বলে কোথায় পরীক্ষা হয়েছে, আর oracle বলে কোন evidence-এর "
        "ভিত্তিতে output-কে correct বা secure ধরা হয়েছে।\n\n"
        "প্রধান ফলাফল\n"
        f"{result_block}\n\n"
        "ফলাফলের অর্থ ও paper-টির অবদান\n"
        f"{points[-2]} সহজভাবে বললে, এই ফলাফলটি দেখায় কোথায় proposed method বাস্তবে সাহায্য করে এবং "
        "কোথায় শুধু benchmark pass করাকে প্রকৃত correctness বা security হিসেবে ধরা যাবে না।\n\n"
        "সীমাবদ্ধতা এবং কীভাবে ফলাফলটি ব্যবহার করবেন\n"
        f"{points[-1]} তাই paper-টির reported number ব্যবহার করার সময় Dataset-এর পরিধি, Threat Model এবং "
        "Security Oracle—এই তিনটি বিষয় একসঙ্গে দেখতে হবে। আপনার LLM-guided RTL security research-এ এটি "
        "baseline, method, dataset বা warning হিসেবে ব্যবহারযোগ্য; তবে independent simulation, formal property, "
        "mutation test অথবা held-out security check ছাড়া headline result-কে চূড়ান্ত security guarantee ধরা উচিত নয়।"
    )


BANGLA_SUMMARIES = {
    paper_id: _as_reader_friendly_summary(summary)
    for paper_id, summary in BANGLA_SUMMARIES.items()
}
