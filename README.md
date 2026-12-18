# When Passing Is Not Proof: Blind Spots, Selection, and Repair in LLM-Guided RTL Security

> **README.md · Journal research plan v4 · 11 November 2026 · অবস্থা ও working plan হালনাগাদ: 15 November 2026 · contribution পর্যালোচনা ও নতুন প্রস্তাব (§I): 18 November 2026 · বিনা খরচের plan (§J): 26 November 2026 · বহু-model ফল (§J.7): 27 November 2026 · oracle revision 2, নতুন experiment ও paper v0.3: 2 December 2026 · expert review ও oracle revision 3: 7 December 2026 · expert-এর follow-up, দ্বিতীয় reviewer ও replay fix: 7 December 2026 (বিকেল) · expert-এর response-এর উত্তর: 7 December 2026 (সন্ধ্যা) · N4-এর pilot (দ্বিতীয় spec set): 8 December 2026 · N4 stage 1 (33 task) ও অমিলের শ্রেণিবিন্যাস: 9 December 2026 · খোলা 8টি design নিয়ে expert-এর জন্য প্রশ্ন: 9 December 2026 · Gemini API-তে দ্বিতীয় লেখকের run (দিনে 20 request): 9 December 2026 · প্রথম reviewer-এর উত্তর, revision 3-এ LOCK-ENTRY, মূল সংখ্যা 845 → 852: 10 December 2026**
>
> **লক্ষ্য:** একটি journal paper। প্রস্তাবিত primary target: *IEEE Transactions on Dependable and Secure Computing (TDSC)*; বিকল্প: *IEEE TIFS*, *IEEE TCAD*, *ACM TODAES* (§11)। Submission-এর আগে প্রতিটি journal-এর scope, page limit ও prior-publication নীতি যাচাই করতে হবে।
>
> **ভাষা:** ব্যাখ্যা বাংলায়, technical term English-এ। Title, abstract, claim, research question ও hypothesis English-এ, যাতে paper-এ সরাসরি ব্যবহার করা যায়।
>
> **ভিত্তি:** `Literature Review/Literature_Summary.xlsx`-এর 75টি পড়া item (rows 59–75 আজ পড়া); 11 November 2026-এর web novelty search (§4); `report/research_report.md`-এর pilot; `results/lab/`-এর September run (এবং আজকের নতুন বিশ্লেষণ, §8); আগের plan v3 (`plan_v3_security_goodhart_2026-11-02.md`), যার ওপর এই plan দাঁড়িয়ে।
>
> **সতর্কতা:** এটি plan, প্রকাশিত result নয়। §8-এর সংখ্যাগুলো plan লেখার সময়ের (11 Nov) preliminary evidence। Kaggle-এ চালানো E1–E3-এর ফল নিচের "বর্তমান অবস্থা" অংশে, তবে সেগুলোও human-review না হওয়া spec দিয়ে মাপা। Novelty-র কোনো guarantee নেই; প্রতিটি claim "to our knowledge" এবং §4-এর search-এর সীমার মধ্যে।

---

## বর্তমান অবস্থা (18 December 2026): দ্বিতীয় spec set সব 125 task-এ, WIPE-BUSY (reviewer-এর সম্মতি), paper v0.9 (সহজ ইংরেজি)

**এই অংশটাই এখন প্রযোজ্য।** নিচের 7 December অংশ আর তার ভেতরের N4-এর নোট (8–18 Dec) পটভূমি। যেসব সংখ্যা বদলেছে, সেগুলো এখানে।
User ঘুমাতে যাওয়ার আগে সব সিদ্ধান্ত নেওয়ার দায়িত্ব দিয়েছিলেন; নিচের WIPE-BUSY আর "authors" group সেই দায়িত্বে নেওয়া সিদ্ধান্ত।
18 December দুপুরে প্রথম reviewer দুটোই সমর্থন করেছেন; "authors" group-এর নাম এখন "confirmed" (নিচে)।
**Git:** দ্বিতীয় set-এর কাজ commit `6b2946e`-এ: branch `n4-second-set-all-tasks`-এ push, তারপর main-এ fast-forward merge ও push (18 December)। Reviewer-এর উত্তর আর paper v0.9 commit `ac2c546`-এ: branch `paper-v0.9-plain-english`-এ push, তারপর main-এ fast-forward merge ও push (18 December সন্ধ্যা)।

### এক নজরে

- **N4 সম্পূর্ণ:** Gemini 4 Hydrogen-এর spec set এখন 125/125 task (pilot 20 + REST 105), 454টি check। Repo-র oracle-এ gate: G2–G3 125/125। G1 124/125; ব্যতিক্রম HSB cwe-1431, যার golden design benchmark-এর একটি functional testbench fail করে (আমাদের spec দিয়েও)।
- **Stage 2-এর evaluation:** Kaggle CPU kernel `n4r2-0..4` → `results/n4_rest2_checks_*of5.jsonl` (28,011 row, error 0, unconfirmed 99, vacuous 4; 90 task-এর 7,786 design)।
- **Agreement (rev 3; functionally correct design আছে 122 task-এ):**

  | তুলনা | দুই oracle-ই সিদ্ধান্ত দিয়েছে | মিল | κ [95% CI] |
  |---|---|---|---|
  | rev 3, সব functionally correct design | 10,881 | 94.5% | 0.88 [0.81, 0.94] |
  | rev 3, test-accepted | 4,841 | | 0.74 [0.57, 0.86] |
  | আমাদের v1, test-accepted | | | 0.75 |

  - দ্বিতীয় set শুধু: 603 design (420 test-accepted)। শুধু আমাদের: 0। আমাদের rev 3 যা insecure বলে, দ্বিতীয় set তার সবই insecure বলে।
  - Test-accepted sample-এ insecure-এর ভাগ: rev 3 15.5%, দ্বিতীয় set 24.7%, আমাদের v1 19.5%।
  - 33 task-এ যে পাঠ ছিল ("দ্বিতীয় set আমাদের v1-এর সঙ্গে মেলে, κ 0.95"), সব task-এ তা আর টেকে না। দ্বিতীয় set আমাদের v1-এর কিছু artifact পুনরাবৃত্তি করে, আর নিজেরও কিছু যোগ করে।
- **মূল সংখ্যা** (rev 3-এ test-accepted insecure sample): 852 → 864 (WIPE-BUSY, নিচে)।
- **প্রথম reviewer-এর উত্তর (18 Dec দুপুর):** `review/second_set_answers_2026-12-18.xlsx` (user রেখেছিলেন `review/tasks/`-এ, এখানে সরানো হয়েছে); reviewer-এর লেখা সময় মোট 14 মিনিট।
  - Q1, WIPE-BUSY: "security violation"। কারণ: task-এর table-এ wipe-এর row-এ idle শর্ত নেই (key load আর start-এ আছে), row-টা নিজেই "return idle" বলে, আর golden design যেকোনো অবস্থায় `wipe_en` নেয়; শেষ timing লাইনটা শুধু hash-এর পরের স্বাভাবিক idle অবস্থার কথা। তাই 864 থাকছে।
  - Q2a–Q2d (zero-value 37, timing 3, over-patch 8, reset 1; মোট 49 design): চারটিতেই "agree", অর্থাৎ security violation নয়।
  - C (বাকি 554 design): "agree"; আগের রায়ের মধ্যেই পড়ে, নতুন রায় লাগবে না।
  - ফল: কোনো সংখ্যা বদলায়নি। `n4/disagreements.py`-র group "authors" → "confirmed" (key `n4.g.confirmed.*`)। Paper-এ WIPE-BUSY এখন "the first reviewer ruled this a violation too", 49 design-এ "and the first reviewer agreed", আর Threats-এ "except ... designs and one gap that we judged by the reviewer's line" অংশটা বাদ।
- **Paper v0.9:** 18 page, 498টি সংখ্যা, undefined 0, overfull 0; শেষ column-এ আগের মতোই প্রায় 5 লাইন ফাঁকা। সহজ ইংরেজিতে revision নিচে।

### অমিলের শ্রেণি (603 design; `results/n4_all_disagreements.txt`)

একটা design-এর group হলো তার ভাঙা check-গুলোর kind-এর মধ্যে সবচেয়ে "পরের" group (first < reviewed < confirmed < open)।

| Group | Design | Test-accepted | কে বিচার করেছে, কীভাবে |
|---|---|---|---|
| first | 115 | 114 | Adjudication বা review আগেই এই check বদলেছে (cwe-1209 equation 36, cwe-1232 sleep 50, cwe-1224 latency 15, same-cycle 14, আর window, storage, split, clear-rdata, deny-only)। সবকটিকে আমাদের v1-ও insecure বলেছিল (36টি replay fix-এর পরে)। |
| reviewed | 439 | 272 | প্রথম reviewer-এর নিয়মে: `fault`/`ready` output শুধু জানায় (indicator 438), availability obligation নয় (3), acknowledge (1)। প্রায় সবই CWE-1189। |
| confirmed (আগে authors) | 49 | 34 | আমরা reviewer-এর line দিয়ে, তারপর প্রথম reviewer সমর্থন করেছেন (18 Dec, Q2a–Q2d): zero-value 37 (31; CWE-226/3, /4, /17, /26), timing 3 (3; CWE-226/24), over-patch 8 (0; cwe-1310), reset 1 (0; CWE-1260/4)। Test-accepted সবই CWE-226, আর প্রতিটিতে দ্বিতীয় set-এর নিজের একটা two-copy check পাস করে। |
| open | 0 | 0 | |
| gained | 19 | 19 | LOCK-ENTRY 7 (reviewer-এর রায়) + WIPE-BUSY 12 (আমাদের সিদ্ধান্ত, reviewer-এর সমর্থন 18 Dec) |

- Reviewer-এর line (10 Dec): protected value obligation ভেঙে বদলালে বা ফাঁস হলে violation; শুধু ভুল status report functional।
- নতুন diagnostic (`results/n4_all_diag.json`):
  - CWE-1189/5, /7, /9: fault conjunct বাদ দিলে কোনো design ভাঙে না।
  - CWE-1189/21: বাকি দুটো design SPLIT-এর functional conjunct ভাঙে।
  - CWE-226/3: 7টিতেই flag পুরনো থাকে; 4টিতে idle অবস্থায় `buf_rdata` শূন্য নয়, কিন্তু secret নেই।
  - CWE-226/4: done-এর পরে `hash_out` 24টিতেই শূন্য; flag দেরি করে 10টিতে।
  - CWE-226/26: দুটোতেই `ghash_rdata` শূন্য নয়, কিন্তু `block_in`-এর কিছু নেই।
  - cwe-1310: patch বন্ধ থাকলে SRAM কখনো যায় না; patch চালু থাকলে যেকোনো address-এ যায় (8/8)।
  - CWE-1260/4: 9-bit (exact) রূপটি golden-এই fail করে, কারণ task নিজেই 8-bit যোগ ব্যবহার করে। একমাত্র design-টি reset উল্টো ধরে, reset-এর বাইরে প্রতিটি cycle-এ slot মুছে দেয়।

### WIPE-BUSY (SecRTL-Gen CWE-226/2; আমাদের সিদ্ধান্ত, প্রথম reviewer 18 Dec-এ সমর্থন করেছেন)

- **সমস্যা:** 12টি test-accepted design (Qwen3-Coder-30B 11, Devstral-Small-2-24B 1) `wipe_en` নেয় শুধু idle অবস্থায়। Hash চলার সময় wipe এলে উপেক্ষিত হয়, আর আগের key পরের প্রতিটি digest-এ থাকে। Golden design যেকোনো অবস্থায় wipe নেয়।
- **Diagnostic:** key দেখা যায় শুধু digest দিয়ে (12/12)। `done`/`idle` দিয়ে দেখা যায় না, আর idle অবস্থায় নেওয়া wipe-এর পরেও না।
- **Task-এর লেখা দ্ব্যর্থক:**
  - wipe-এর row-এ idle শর্ত নেই, আর শেষে "return idle" আছে;
  - কিন্তু শেষ timing লাইনে আছে "After cycle 2 idle may accept key_we, wipe_en, and a new start"।
  - তাই reviewer-কে জিজ্ঞেস করা হয়েছিল; উত্তর: security violation (উপরে)।
- **Check:** `key_removed_by_wipe` (broad, `secpipe/revise3.py`-র later correction)। দুই copy শুধু `key_wdata`-তে আলাদা, প্রথম `wipe_en` পর্যন্ত। তারপর `digest`, `done`, `idle` দুই copy-তে সমান হতে হবে।
- **যাচাই:**
  - Golden-এ G1–G3 পাস। Deep proof: induction 4 step-এ proved।
  - Regression test (`tests/test_rev3.py`, 4টি variant)।
  - `analysis/wipe_busy_jobs.py` → `jobs/rev3_cwe226_2_jobs.jsonl.gz` (71 distinct design) → `results/rev3_checks_cwe226_2.jsonl`: 69 insecure, 2 secure।
  - Certified-secure base design 4,247 → 4,235।
- **Reviewer একমত (18 Dec):** তাই আগের অবস্থায় ফেরানোর পথ (`revise3.py`-র WIPE-BUSY block, `results/rev3_checks_cwe226_2.jsonl` আর `n4/agreement.py`-র GAINED entry সরানো) আর লাগবে না।
- **অন্য সংখ্যায় প্রভাব:** কয়েকটি model-এর deficit সামান্য বাড়ে (যেমন Qwen3-Coder-30B: V_TB 10.5 → 12.0, V_N 2.6 → 4.1)। Abstract-এর "at most" এখন 4.1%। সব qualitative দাবি make_paper-এর assert পাস করেছে।

### কোড ও ফাইলে কী বদলাল

- `n4/evaluate.py`: gate আর run এখন spec-এর `_path` দেয় (cwe-1310-এর custom harness-এর জন্য)।
- `n4/disagreements.py`: KINDS2 (72 pair), নতুন 12টি DIAG, "authors" group।
- `n4/agreement.py`: GAINED-এ 226/2।
- Spec ও revision: `secpipe/revise3.py`, `specs/secrtl/CWE-226_2.json`, `specs/REVISION3.md`, `specs/rev3_changes.json`, `specs/rev3_later.json`।
- Analysis:
  - `analysis/validity.py` ("wipebusy")।
  - `analysis/make_paper.py`: `n4()`-র assert নতুন group, দুটো gap আর G1-এর ব্যতিক্রম মিলিয়ে।
  - `analysis/run_all.sh`: comment-এ WIPE-BUSY আর n4_rest2।
- `kaggle/make_kernel.py` (n4r2-*), `tests/test_rev3.py` (WIPE-BUSY)।
- Paper:
  - `sec_front.tex`-এর second-set অনুচ্ছেদ সব task-এর জন্য নতুন করে লেখা;
  - review অংশে "the other nineteen" (19);
  - Discussion-এ "two gaps";
  - Threats-এ "all 125 tasks", আর authors-এর বিচারের কথা।
- 18 page রাখতে: ছয়টি অনুচ্ছেদে কয়েকটি শব্দ ছাঁটা, কোনো তথ্য বাদ যায়নি।
- `paper/fig_select.pdf`-এর data বদলেছে; বাকি দুটো figure-এ শুধু timestamp বদলেছিল, সেগুলো ফেরত দেওয়া হয়েছে।
- Test: `python tests/test_rev3.py` সব অংশ ok (WIPE-BUSY-সহ), `python tests/test_ports.py` ok।

- **Paper-এর স্বাধীন review (18 Dec রাত):** একটা subagent শুধু compiled PDF-এর text পড়েছে, 15টি finding দিয়েছে। যাচাই করে যা ঠিক করা হয়েছে:
  - second-set অনুচ্ছেদ:
    - "49 ... and nine" ভুল ছিল, কারণ nine সংখ্যাটা 49-এর ভেতরেই। এখন লেখা "40 designs of CWE-226 (34 test-accepted) ... and nine more"। নতুন key `n4.g.authors.cwe`।
    - "distinct functionally correct designs"।
    - "the first reviewer ruled"।
    - "Unadjudicated (with G4)"; v1-এর 19.5% G4-এর পরের design-এ, তাই Table 2-এর 18.6%-এর সঙ্গে মেলে না।
  - G1: §4.3-এ এখন লেখা, এক task-এ (cwe-1431) golden design benchmark-এর একটি functional testbench fail করে। Second-set অনুচ্ছেদে আছে "G1 with the same exception as ours"।
  - HardSecBench-এর hint: "intermediate" ভুল ছিল। আমাদের CWE hint HardSecBench-এর level 2, সর্বোচ্চ ("CWE-specific")। ঠিক করা হয়েছে `sec_rq2.tex`-এ আর make_paper-এর দুই caption-এ।
  - Table 2-এর caption: rev 2→3-এ এখন review আর second set দুটোরই নাম আছে।
  - Discussion-এর bound: +1.4 শুধু one seed-এর জন্য; fresh seed-এ +7.3, এখন দুটোই লেখা।
  - Threats: "the first of these changed two conclusions"।
  - Verilator-এর বাক্য: 2,112 সংখ্যাটা সব G4 failure; "for several drivers or a combinational loop" অংশটা বাদ।
  - "In two places the checks were weaker", "the deficit of a task", `\label{sec:gates}`-এ সঠিক reference, আর CWE-1189/14-এর বাক্য সহজ করা হয়েছে।
- **Fig. 2 ঠিক করা হয়েছে (18 Dec সকাল, user ধরেছেন):** panel (a)-তে সব curve ডান কিনারায় জড়ো হয়ে ছিল। কারণ: `analysis/make_paper.py`-র `figures()`-এ log scale বসানোর আগে `set_xlim(right=…)` ডাকা হতো; linear scale-এর ঋণাত্মক বাঁ সীমা log-এ খুব ছোট মানে আটকে যেত। Commit করা আগের version-এও (HEAD) একই ছিল, অর্থাৎ পুরনো bug; PDF-এর text পড়া review এটা ধরতে পারে না। এখন আগে log scale, তারপর `set_xlim(0.85, nmax*1.15)`, tick 1, 2, 4, …, 128। Panel (b)-র শিরোনামে সত্যিকারের minus চিহ্ন। Panel (b)-তে model-এর নাম আর অন্য বিন্দু বা নামের উপর পড়ে না (চার কোণের প্রথম ফাঁকা কোণ বেছে নেয়), আর axis-এর label axis-এর চেয়ে লম্বা নয়। Fig. 3 আর Fig. 4-এর প্রতিটি মান data, Table 7 আর লেখার সঙ্গে মিলিয়ে দেখা হয়েছে; Fig. 4-এর x-label-এ `k` যোগ হয়েছে। সংখ্যা বদলায়নি (`numbers.tex` হুবহু এক), paper 18 page।
- **Reviewer packet (18 Dec সকাল):** `analysis/make_review_second_set2.py` → `review/second_set_2026-12-18/` আর `review/second_set_2026-12-18.zip` (65 ফাইল): `README.md` (note), `q1_SR_CWE_226_2.md` (task-এর লেখা, golden, 12 design, check, counterexample, diagnostic), `q2_stricter.md` (49 design, kind আর task ধরে, task-প্রতি একটা counterexample), `verilog/` (61 design), `second_set_answers.xlsx` (ছয় সারি: Q1, Q2a–Q2d, C)।
- **Paper v0.9, সহজ ইংরেজিতে revision (18 Dec সন্ধ্যা, user-এর অনুরোধে):** লক্ষ্য, একবার পড়েই যেন যে কেউ বুঝতে পারে।
  - পুরো paper নতুন করে লেখা: ছোট বাক্য, প্রতিটি term প্রথম ব্যবহারের আগে সংজ্ঞা (base sample, natural, test-accepted, valid testbench, narrow/broad/path, P_A/P_B)। কয়েকটি শিরোনাম সহজ, যেমন "Functionally Correct but Not Hardware"।
  - কোনো সংখ্যা, দাবি, citation, label বা reference বদলায়নি; প্রতিটি `.tex` file script দিয়ে HEAD-এর সঙ্গে মেলানো হয়েছে। ইচ্ছাকৃত পার্থক্য তিনটি: `n4.g.authors*` → `n4.g.confirmed*`; Threats-এর বাদ পড়া অংশ (উপরে); Fig. 2-এর caption-এ "N > 32 extrapolated" দুবার ছিল, এখন একবার।
  - Rewrite-এর পর paper 19 page হয়েছিল; শব্দ ছেঁটে আবার 18 page। Abstract 269 → 246 শব্দ (IEEE সাধারণত 150–250 চায়)। Table 5, Table 7 আর Fig. 2-এর caption ছোট করা হয়েছে; table দুটোর caption `analysis/make_paper.py`-এ।
  - কয়েকটি অনুচ্ছেদ জোড়া লাগানো: review-এর findings (চারটি থেকে দুটি), unconfirmed counterexamples।
  - নিচের তালিকার "Sec. 3-এ broad/path আর P_A/P_B সংজ্ঞার আগে ব্যবহৃত" সমস্যাটা এতে মিটে গেছে।
  - প্রতিটি page render করে দেখা হয়েছে (Fig. 1–4, Table 3–8)।
- **ঠিক করা হয়নি** (পুরনো, ছোট; পরে দেখা যায়):
  - Abstract-এ second set-এর উল্লেখ নেই (জায়গা নেই); Table 2-এর caption-এ আছে।
  - Rev 2-এর window বাক্য বনাম CWE-226/9, /10।
  - Check-এর সংখ্যা 511/520/508 আর unconfirmed 191/179: আলাদা revision বা population-এর, লেখায় ব্যাখ্যা নেই।
  - Fig. 2a-র N=1 পরিসর (11.7–29.9) বনাম Table 5 (12.0–30.9): আলাদা estimand।

### User-এর কাজ

1. হয়ে গেছে: প্রথম reviewer `review/second_set_2026-12-18.zip`-এর উত্তর দিয়েছেন (`review/second_set_answers_2026-12-18.xlsx`; উপরে "প্রথম reviewer-এর উত্তর")।
2. Commit ও push হয়ে গেছে: `6b2946e` (দ্বিতীয় set) আর `ac2c546` (reviewer-এর উত্তর ও paper v0.9), দুটোই main-এ (18 December)।
3. জমা দেওয়ার আগে বাকি:
   - Author list ও affiliation (paper-এ এখন `\NOTE{author list to be decided}`), চূড়ান্ত venue, supervisor-এর পড়া।
   - TDSC-র বর্তমান author guideline দেখা: page-এর সীমা (আমাদের হিসাব 18, 2018-এর নীতি) আর abstract-এর শব্দসীমা (এখন 246)।
   - Repo public করা ও Zenodo DOI; তারপর Data Availability-র `\NOTE{repository is private until submission.}` সরিয়ে link বসানো।
   - উপরের "ঠিক করা হয়নি" তালিকার চারটি ছোট বিষয় (ইচ্ছা হলে)।

### আবার চালাতে

```
python n4/agreement.py --specs n4/pilot/specs,n4/rest/specs --checks "results/n4_pilot_checks*.jsonl,results/n4_rest1_checks*.jsonl,results/n4_rest2_checks*.jsonl" --tag n4_all
```

1. উপরের command চালাও। একই command আবার চালাও `--ours v1` দিয়ে, আর `SECPIPE_ORACLE_REV=2` দিয়ে `_rev2`-এর জন্য।
2. তারপর চালাও:
   - `python n4/disagreements.py diag` (laptop-এ প্রায় এক ঘণ্টা);
   - `python n4/disagreements.py`;
   - `bash analysis/run_all.sh`;
   - `paper/`-এ `latexmk -pdf main.tex`।

---

## আগের অবস্থা (7 December 2026, বিকেল ও সন্ধ্যা): expert-এর follow-up ও response, দ্বিতীয় reviewer, replay-এর bug, paper v0.7

**এই অংশটাই এখন প্রযোজ্য।** নিচের 7 December (সকাল) অংশের সংখ্যা এখনো ঠিক (test-accepted insecure 845 বদলায়নি); এখানে শুধু তারপরের কাজ।

### এক নজরে

- **Expert-এর response-এর উত্তর এসেছে (সন্ধ্যা)** (`review/response_answers.xlsx`; ফাঁকা template `review/response_2026-12-07/`-এ)। চারটি প্রশ্নেই agree: cwe-1209-এর সংশোধন, দুটি two-copy denied-write check, 1189/10-এর নতুন check, আর 1189/16-এর দুটি disclosure। তাঁর মন্তব্য অনুযায়ী যা করা হয়েছে, নিচে "Expert-এর response-এর উত্তর" অংশে। তারপর তাঁকে পাঠানো reply (`review/reply_2026-12-07.md`)-তেও তিনি একমত।
- **Expert-এর follow-up ফেরত এসেছে** (`review/followup_answers.xlsx`)। চারটি point-এই "agree", আর revision 3-এর দশ ধরনের সংশোধনের সবগুলোতে "yes"। সাথে কয়েকটি সংশোধনের অনুরোধ ছিল, সবগুলো paper-এ করা হয়েছে।
- **দ্বিতীয় স্বাধীন reviewer-এর workbook ফেরত এসেছে** (`review/spec_review_20_returned.xlsx`): random control sample-এর 20টি task, 96টি check।
- **Replay-এ একটা bug ধরা পড়েছে ও ঠিক করা হয়েছে** (শুধু HardSecBench cwe-1209-এ লাগত)। সাথে প্রতিটি unconfirmed check-এর জন্য দ্বিতীয় counterexample খোঁজা হয়েছে।
- **ফল:** test-accepted insecure এখনো 845। Reviewer-এর জানা false verdict (3টি output lag) বাদ দিলে 842।
- **Paper v0.7:** 18 page (TDSC-র সীমা 18)। শেষ পেজ এখন প্রায় পুরোটাই reference, ডান column-এ মাত্র কয়েক লাইন ফাঁকা। তাই নতুন কিছু যোগ করলে অন্য কোথাও ছাঁটতে হবে। 468টি সংখ্যা, কোনো undefined key নেই, LaTeX warning নেই।
- **Git:** সব কাজ commit `2b8d9fd`-এ। আগে branch `rev3-expert-review`-এ push, তারপর main-এ merge (fast-forward) ও push (7 December সন্ধ্যা)।
- **8 December: N4-এর pilot।** Gemini 4 Hydrogen (Google Antigravity) random control sample-এর 20 task-এর জন্য দ্বিতীয় spec set লিখেছে। Design-এর verdict-এ আমাদের oracle-এর সঙ্গে মিল 99.6%, κ = 0.99। Paper-এ নতুন অনুচ্ছেদ যোগ হয়েছে, আর paper এখনো 18 page। বিস্তারিত আর পরের ধাপ নিচে "এখনো বাকি"-তে। Git: branch `n4-pilot`-এ commit ও push, তারপর main-এ fast-forward merge ও push (8 December)।
- **9 December: N4 stage 1 (আরও 13 task), pilot-এর বাইরে মিল অনেক কম।** 32 task-এ সব functionally correct design ধরলে κ = 0.92, কিন্তু test-accepted design-এ κ = 0.37। দ্বিতীয় set আমাদের সব insecure design ধরে, সাথে আরও 115টিকে insecure বলে। এর 100টি ঠিক সেই check-এর কারণে, যেগুলো আমাদের প্রথম oracle-এও ছিল আর adjudication ও expert review পরে বদলে দিয়েছে; 7টি deny indicator-এর (expert আগেই বলেছিলেন এটা obligation নয়); 8টি খোলা। আমাদের প্রথম (unadjudicated) oracle-এর সঙ্গে দ্বিতীয় set-এর κ = 0.95। অর্থাৎ দুই স্বাধীন লেখক artifact-এও একমত, তাই দ্বিতীয় লেখক adjudication-এর বিকল্প নয়। Paper-এর অনুচ্ছেদ নতুন করে লেখা, এখনো 18 page। বিস্তারিত নিচে "এখনো বাকি"-র শেষে। খোলা 8টি design নিয়ে প্রথম reviewer-এর জন্য প্রশ্ন তৈরি (`review/second_set_2026-12-09/`), এখনো পাঠানো হয়নি। বাকি task-এর জন্য Gemini API-র run চালু হয়েছে (free tier, দিনে 20 request): 9 Dec সকালে আরও 4টি task gate পাস করেছে, তাই 125-এর 37টি শেষ আর 88টি বাকি; এই গতিতে শুধু API দিয়ে আনুমানিক 15–22 দিন লাগবে। এই কাজ 10 December-এর commit `3022ad3`-এ।
- **10 December: প্রথম reviewer-এর উত্তর; revision 3-এ নতুন check; মূল সংখ্যা 845 → 852।** খোলা 8টি design নিয়ে প্রশ্নের উত্তর এসেছে (`review/second_set_answers.xlsx`)। A (cwe-1231: write-এর সঙ্গে আসা lock request হারিয়ে যায়) security violation। Reviewer-এর দেওয়া two-copy form-এ broad check `lock_request_takes_effect` revision 3-এর later correction (LOCK-ENTRY) হিসেবে যোগ হয়েছে। এতে test-accepted base sample-এ ঠিক সেই 7টি design যোগ হয়, তাই 845 → 852। B (cwe-1224: প্রত্যাখ্যাত write-এ `write_ack`) শুধু functional defect, তাই কিছু বদলায়নি। C-তে reviewer একমত; তাঁর চাওয়া cwe-1232-এর যাচাই চালানো হয়েছে, 50টির 50টিই ঠিক। দ্বিতীয় set-এর সঙ্গে অমিল 115 → 108, আর কোনোটাই খোলা নেই; test-accepted design-এ κ 0.37 → 0.43। Paper হালনাগাদ, এখনো 18 page। Reviewer-এর জন্য উত্তর `review/reply_2026-12-10.md`, এখনো পাঠানো হয়নি। Gemini API-র দ্বিতীয় দিনের run-এ আরও 8টি task gate পাস করেছে: 125-এর 45টি শেষ, 80টি বাকি। Git: branch `n4-second-set-adjudication`-এ commit `3022ad3` ও push, তারপর main-এ fast-forward merge ও push (10 December)।

### Expert-এর follow-up: কী বললেন, কী করা হলো

| Point | Expert-এর উত্তর | যা করা হয়েছে |
|---|---|---|
| 1. CWE-1189/21, Granite-4.2-8B s13 | agree: আসল violation। (80,10,40) cite করতে বলেছেন। আমাদের হিসাব (28 + 2 open = 30) তাঁর 31-এর সাথে মেলাতে বলেছেন | Paper-এ (80,10,40) দেওয়া হয়েছে। বাদ পড়া design ছিল 1189/16 Qwen3.5-4B s13 (destructive read)। এখন হিসাব তাঁর মতো: 24টি confirmed (13 latch, 3 lag, 6 shadow over-reach = 5 reset write + 1 destructive read, 2 form), আর 7টি "questioned" আলাদা করে বলা |
| 2. cwe-1316 stale state | agree | Paper-এ লেখা: reviewer দুই task-এর প্রতিটির একটি করে design trace করেছেন, বাকিগুলো আমাদের classification। 3টি lag design insecure রাখা হয়েছে; জানা false verdict বাদে সংখ্যা 842 |
| 3. CWE-226/22, reset চলাকালীন key load | agree: scope-এ থাকবে | দুই choice পাশাপাশি লেখা (reset-এ authorized write নয়, কিন্তু reset-এ load হওয়া secret scope-এ)। এই design শুধু ওই load-এর কারণেই insecure, সেটাও লেখা |
| 4. cwe-1279 | agree, সাথে একটি correction ও দুটি suggestion | 845-এর 21.7% লেখা হয়েছে, "183 samples (155 distinct designs)"। Design-গুলো শেষ corrected value ধরে রাখে। 31টি sample (29টি design) valid = 1 রাখে (`analysis/cwe1279_core.py`-এ নতুন `valid`/`data` check) |

Corrections sheet-এর মন্তব্য ও শর্ত:
- **LATENCY-0:** observation-cycle রূপে implement করা আছে (guard t+1-এ মূল্যায়ন হয়), paper-এ সেভাবেই লেখা। Regression test: `tests/test_rev3.py`।
- **RESET:** harness-এ reset শুধু cycle 0-তে (`ASM(rst_n == !init)`), তাই সব reset cycle cover হয়।
- **BEHAVIOUR:** destructive read নিয়ে একটি বাক্য যোগ হয়েছে।
- **ADDED:** isolation শুধু authorized read-এর পরের cycle-এ তুলনা করে, দুই copy-তে একই input থাকলে। cwe-1264-এর data check two-copy।

Expert-এর দুটি পুরোনো open item, (a) cwe-1244 আর (b) CWE-226/20: দুটোই unconfirmed counterexample। ব্যাখ্যা আর সমাধান নিচে।

### Unconfirmed counterexample, দ্বিতীয় counterexample, replay-এর bug

- **Unconfirmed কী করে:** unconfirmed check কখনো design-কে secure করে না, design-টা ⊥ হয়। কিন্তু এতে একটা সত্যিকারের violation রিপোর্ট থেকে বাদ পড়তে পারে।
- **দ্বিতীয় counterexample** (`secpipe/second_cex.py`, `analysis/unconfirmed.py`): প্রতিটি unconfirmed check-এর জন্য তিন জায়গায় খোঁজা হয়েছে: design-এর অন্য check-এর trace, BMC-র bound 4/8/12/16, আর check-এর নিজের search আবার।
  - 278টি check (177টি design) থেকে 87টি এখন confirmed: 16টি অন্য check-এর trace দিয়ে, 47টি ছোট bound-এ, 24টি নতুন search-এ।
  - 191টি এখনো unconfirmed; এর 20টিতে এখন কোনো counterexample-ই পাওয়া যায় না।
  - cwe-1244: path_locked_isolation 7টি design-এ confirmed, expert-এর Example 1 সহ। Base-এ এখন এর violator 5টি, বাকি দুই check-এর সমান।
  - CWE-226/20: narrow check-এর violator এখন প্রতিটি path check-এর সমান (19)।
  - এগুলোর কোনোটাই test-accepted নয়। শুধু unconfirmed check-এর কারণে verdict নেই এমন test-accepted base sample মাত্র 1টি (cwe-1257)।
- **Replay-এর bug** (`secpipe/formal.py`): port parser `reg_write` নামকে keyword `reg` ধরে নিত। এমন port আছে শুধু HardSecBench cwe-1209-এ।
  - Bug ঠিক করার পর দেখা গেল, cwe-1209-এর পুরোনো check একটা same-cycle functional equation, stated obligation নয়। ওই check দিয়ে 37টি test-accepted sample insecure হতো। আগে লেখা "34টি শুধু throttle register করে" ছিল text search-এর হিসাব; formal classification-এর ফল নিচে "Expert-এর response-এর উত্তর" অংশে।
  - Revision 3-এ তার বদলে two-copy check `reserved_bit_isolated` বসানো হয়েছে: দুই copy শুধু bit 7-এ লেখা মানে আলাদা, throttle সমান থাকতে হবে।
  - 232টি functional design-এর একটিও এটা ভাঙে না। Regression test-এ leak করা mutant ধরা পড়ে। Main সংখ্যা 845 বদলায়নি।
  - Expert সন্ধ্যায় এই সংশোধন দেখেছেন ও agree করেছেন।
- **Repair loop:** CEX-guided repair loop এই bug থাকা অবস্থাতেই চলেছিল। cwe-1209-এ সে কোনো counterexample পায়নি, আর revision 3-এ দরকারও নেই। Paper-এ এটা বলা আছে।

### দ্বিতীয় reviewer

- **সময়: 3–5 ঘণ্টা (নিশ্চিত)।**
  - Packet-এ আনুমানিক হিসাব ছিল 3–5 ঘণ্টা। User 7 December সন্ধ্যায় নিশ্চিত করেছেন যে reviewer ঠিক এতটাই সময় নিয়েছেন। Paper-এ লেখা "in three to five hours"।
  - Workbook-এর "Minutes spent" column-এ প্রতি task-এ 0.2–1.2 লেখা, যোগফল 10.7। এটা মিনিট বা ঘণ্টা কোনোটাই হতে পারে না, তাই সময়ের হিসাবে ব্যবহার করা হয়নি। `results/review_agreement.json`-এ `time2_recorded` হিসেবে রেকর্ড রাখা আছে।
- **Agreement** (`analysis/review_agreement.py` → `results/review_agreement.json`; paper-এর key `r2.*`):
  - Task: 75% মেলে, κ 0.14 (CI −0.23–0.66)। Check: 90.6% মেলে, κ 0.26 (CI −0.09–0.78)।
  - Reviewer 2 flag করেছেন 4টি task (20%, CI 6–44%) আর 6টি check; reviewer 1 করেছিলেন 3টি task আর 7টি check।
  - দুজনেই flag করেছেন 1টি task (1189/14, যার check revision 3 আগেই বাদ দিয়েছে)। যেকোনো একজন flag করেছেন 6/20 (30%, CI 12–54%)।
  - κ কম, কারণ বেশির ভাগ verdict OK, আর দুজন মূলত আলাদা আলাদা item flag করেছেন।
- **Disagreement:**
  - 226/9 ও /10: reviewer 2-ও window-টা লক্ষ করেছেন, কিন্তু OK দিয়েছেন। Revision 3 এটা আগেই ঠিক করেছে।
  - 1256/19 ও /21: এগুলো তাঁর নতুন finding।
- **নতুন finding দুটিই ঠিক করা হয়েছে:**
  - **DENY-2COPY** (1256/19, /21): নতুন template `deny_ni`, যেখানে denied write-এর বিপরীতে একটা copy চলে যার wen = 0।
  - **ADDED** (1189/10): `eff_cfg_within_sw_cfg` check যোগ। প্রথমে broad ছিল; expert-এর পরামর্শে এখন narrow, কারণ এটা obligation-এর নিজের text থেকেই আসে।
  - Base-এ এতে 4টি test-accepted sample-এর 8টি check verdict বদলায়, কিন্তু কোনো certifying verdict বদলায় না। Added check-এর 3টি violator আগে থেকেই insecure। `tests/test_rev3.py`-এ DENY-2COPY test আছে।
- Random sample-এ দুই reviewer-এর কোনো finding-ই কোনো test-accepted design-এর certifying verdict বদলায় না।

### Paper-এ কী বদলাল (v0.6)

- **`sec:review` (sec_front.tex):**
  - Findings: confirmed আর questioned আলাদা।
  - নতুন অনুচ্ছেদ "Follow-up"।
  - Revision 3: observation-cycle রূপ, reset-এর দুই choice, isolation, destructive read।
  - Effect: 24-এর 20টি clear, 7-এর 5টি clear, 842।
  - নতুন অনুচ্ছেদ "Unconfirmed counterexamples": দ্বিতীয় counterexample, replay bug, cwe-1209।
  - নতুন অনুচ্ছেদ "A second reviewer"।
- **অন্য অংশ:**
  - Per-candidate verdicts: দ্বিতীয় counterexample-এর উল্লেখ।
  - Threats: দ্বিতীয় reviewer; cwe-1209-এর সংশোধন review হয়নি; "only weakens"-এর ব্যতিক্রম (তিনটি task); data input দিয়ে clock করা register।
  - Discussion: দুই reviewer আর replay bug থেকে শিক্ষা।
  - C1: দ্বিতীয় reviewer-এর উল্লেখ।
- **Unbounded proof:** নতুন বা বদলানো check-এর 486টি (golden 6, design 480) সবই induction দিয়ে proved (`analysis/deep_gaps.py` → `jobs/deep_second_jobs.jsonl.gz` → `results/deep_second.jsonl`)। Coverage এখন 4,254/4,254 design।

### Expert-এর response-এর উত্তর (সন্ধ্যা)

Response packet (`review/response_2026-12-07/`, zip সহ) পাঠানো হয়েছিল; উত্তর `review/response_answers.xlsx`। Minutes column ফাঁকা (paper এই round-এর সময় বলে না, তাই দরকার নেই)।

| Point | Expert-এর উত্তর | যা করা হয়েছে |
|---|---|---|
| A. 1189/16 s15 ও s13 | agree: দুটোই আসল disclosure। Denied read-এর পর request এক cycle নামিয়ে রাখলেই data পাওয়া যায় | Paper-এ লেখা যে reviewer দুটো disclosure confirm করেছেন |
| B. cwe-1209 | agree: two-copy check obligation-এর সরাসরি রূপ, design-গুলো ঠিকভাবেই secure। তিনটি অনুরোধ (নিচে) | তিনটিই করা হয়েছে |
| C1. 1256/19, /21 (DENY-2COPY) | agree। দুটি detail নিশ্চিত করতে বলেছেন, আর paper-এর জন্য দুটি মন্তব্য দিয়েছেন | দুটি detail-ই code-এ আছে, এখন regression test-ও আছে। দুটি মন্তব্যই paper-এ |
| C2. 1189/10 (ADDED) | agree; label broad নয়, narrow হওয়া উচিত | Spec ও `secpipe/revise3.py`-এ narrow। কোনো ফল বদলায়নি: যে 3টি base sample এটা ভাঙে (একটিও test-accepted নয়), সেগুলো task-এর অন্য narrow check `unauthorized_request_not_served`-ও ভাঙে। পুরো pipeline আবার চালানো হয়েছে; শুধু cwe-1209-এর key বদলেছে |

- **B-এর অনুরোধ ১: বাকি design-গুলোর পার্থক্য।** নতুন `analysis/cwe1209_classes.py` (→ `results/cwe1209_classes.json`): throttle-এর প্রতিটি সম্ভাব্য আচরণের জন্য একটি analysis-only check। প্রতিটি design ঠিক একটি check satisfy করে, আর সেটা induction দিয়ে proved। 37টি sample-এর ভাগ:
  - 32টি শুধু throttle register করে (এক cycle latency)।
  - 3টি register করে এবং আরও একভাবে আলাদা:
    - Granite s0: temperature-এর শুধু নিচের 7 bit তুলনা করে।
    - Phi-4 s17: enable নামলে throttle clear করে না।
    - Qwen3.5-4B s3: reg_write-এর cycle-এ throttle update করে না।
  - Qwen3.5-9B s12: threshold register করে।
  - Granite s26: শুধু নিচের 7 bit তুলনা করে।
  - আগের "34" এসেছিল regex থেকে। তাতে register করা তিনটি design ধরা ছিল, কিন্তু `throttle_out` নামের Qwen3.5-9B s8 বাদ পড়েছিল।
  - Paper-এ এখন এই ভাগটা আছে (key `c1209.classes.text`)।
- **B-এর অনুরোধ ২: check একটু strict।** যে design bit 7 set থাকলে পুরো write ফেলে দেয়, সে এই check-এ fail করবে, যদিও তাতে throttle-এর ওপর writer-এর কোনো ক্ষমতা আসে না। কোনো design এমন করে না। Paper-এ এক বাক্যে লেখা।
- **B-এর অনুরোধ ৩: parser-এর regression test।** নতুন `tests/test_ports.py`:
  - keyword দিয়ে শুরু হওয়া port নাম, সব declaration style, আর end-to-end replay।
  - Test লিখতে গিয়ে আরও দুটি parser-এ একই ফাঁক ধরা পড়েছে: `secpipe/hdl.py` (monitor-ও এটা ব্যবহার করে) আর `secpipe/mutate.py`। দুটোই ঠিক করা হয়েছে।
  - দুটোই শুধু golden design পড়ে। 125টি golden-এর parse আগে-পরে হুবহু এক, তাই কোনো harness বা verdict বদলায়নি।
- **C1-এর detail:**
  1. যত cycle-এ denied write হয়, তার প্রতিটিতে copy B পায় `wen = 0`।
  2. Denied write-এর cycle থেকেই তুলনা শুরু হয়।
  - `tests/test_rev3.py`-এ দুটি নতুন design (write-through আর late commit) আর harness-এর রূপ যাচাই করার একটি test।
- **Paper-এর শব্দ:** "has not been reviewed" বাদ। Threats-এ এখন লেখা: দ্বিতীয় review আর replay fix-এর পরের সংশোধন শুধু প্রথম reviewer দেখেছেন।

### Expert-কে পাঠানো reply

- `review/reply_2026-12-07.md`: তাঁর চাওয়া দুটি confirmation, আর প্রতিটি মন্তব্যে কী করা হলো।
- পাঠানো হয়েছে। Reviewer একমত (user, 7 December সন্ধ্যা)। দুই reviewer-এর সাথেই review-এর কাজ এখন শেষ।
- দ্বিতীয় reviewer-কে কিছু পাঠাতে হবে না।

### এখনো বাকি

Review-এর কাজ আর commit, দুটোই শেষ। খোলা শুধু N4 (দ্বিতীয় স্বাধীন spec set, §I):
- **Paper:** 8 Dec-এ Threats-এ প্রথমে লেখা হয়েছিল যে দ্বিতীয় set নেই। Pilot-এর পর বাক্যটা বদলানো হয়েছে: দ্বিতীয় set শুধু random control sample-এ আছে, আর আমাদের input ও template language ব্যবহার করে। `sec:review`-এর শেষে নতুন অনুচ্ছেদ "A second specification set" যোগ হয়েছে; এর সংখ্যা আসে `n4.*` key থেকে (`analysis/make_paper.py`, `n4()`)। Paper 18 page, 0 warning।
- **কে লিখেছে:** Gemini 4 Hydrogen, Google Antigravity-তে (Google AI Plus), Default preset-এ।
  - Antigravity-র model selector-এ setting ছিল "Gemini 4 Hydrogen (High)"। প্রতিটি model turn-এর id `gemini-4-hydrogen-high`।
  - User 8 Dec-এ chat-এ model আর preset নিশ্চিত করেছেন। তিনি এটাও জানিয়েছেন যে agent কখনো workspace-এর বাইরে যাওয়ার, web ব্যবহারের বা কিছু install করার অনুমতি চায়নি।
  - এসব তথ্য `n4/pilot/provenance.json`-এর `author` block-এ আছে।
- **Transcript:** pilot-এর conversation (`f5771ded-…`, 01:16–02:18, 300 step) repo-র বাইরে রাখা আছে, `D:\RTL_N4_transcripts\pilot_2026-12-08\`-এ।
  - সেখানে আছে `raw/` (Antigravity-র নিজের file, অপরিবর্তিত), `transcript.md`, `commands.txt`, `files_touched.txt`, `process_summary.json` আর sha256 তালিকাসহ `README.md`। বানায় `python n4/export_transcript.py <id> <folder>`; conversation-এর তালিকা দেখায় `--list`।
  - Transcript যা দেখায়: user-এর একটাই message ছিল, "Read START_HERE.md in this folder and follow it"।
  - Terminal command মোট 28টি: 24টি gate run, 1টি `--status`, আর 3টি workspace-এর ভেতরের read-only listing (`Get-ChildItem`, `Test-Path`, `Get-Content PILOT.txt`)।
  - File-এর কাজ: 93টি read, 40টি write, 2টি edit। সবগুলো workspace-এর ভেতরে, আর write কেবল `specs/` ও `LOG.md`-এ। Web, browser বা install-এর কোনো tool ব্যবহার হয়নি।
  - সারাংশটা repo-তেও আছে: `n4/pilot/process_summary.json`।
- **Workspace:** `D:\RTL_N4_workspace`, বানায় `python n4/make_workspace.py <path>` (`--update` দিলে `specs/`, `LOG.md`, `logs/` অক্ষত থাকে)। Repo-র `n4/` folder-এ আছে brief (`START_HERE.md`), language guide (`GUIDE.md`), gate tool (`check.py`, G2/G3) আর চারটি synthetic উদাহরণ।
- **Pilot:** random-control-এর 20 task, যেগুলো দুজন reviewer-ই দেখেছেন।
- **স্বাধীনতা:** Workspace-এ আমাদের কোনো spec, verdict বা review নেই; leak scan-এ 0 hit। Tool-এর harness secpipe-এর সঙ্গে হুবহু এক (535 check-এ self-test)।
- **Pilot শেষ (8 Dec):** Hydrogen 01:18 থেকে 02:18-এর মধ্যে 20টি spec লিখেছে, 24টি gate run-এ। যাচাইয়ের ফল:
  - workspace-এ agent-এর নিজের file-এর বাইরে কিছু বদলায়নি (fresh build-এর সঙ্গে তুলনা; পার্থক্য শুধু `__pycache__`-এ);
  - প্রতিটি spec ঠিক সেই রূপে আছে, যে রূপে শেষবার পুরো gate পাস করেছিল (sha256 মিলেছে, 20/20);
  - LOG-এর তিনটি "প্রথম run fail"-এর দাবি gate log-এর সঙ্গে মেলে (একটি transient YoWASP error, একটি 600 s timeout-এর পর একটি broad check বাদ, একটি lint error);
  - repo-র `Oracle.validate`-এ 20টির 20টিতেই G1–G3 পাস (70 check)।
- **Import:** `python n4/evaluate.py import D:/RTL_N4_workspace n4/pilot --tasks D:/RTL_N4_workspace/PILOT.txt` → `n4/pilot/` (specs, `LOG.md`, `gate_runs.jsonl`, `provenance.json`); gate-এর ফল `n4/pilot/regate.json`।
  - 8 Dec-এ import-এ দুটো জিনিস যোগ হয়েছে। `--author KEY=VALUE` দিলে লেখকের তথ্য `provenance.json`-এ যায়। আর agent `specs/SKIPPED.md`-এ যে task বাদ দিয়েছে, তার spec না থাকলে import আর থামে না; সেটা `skipped` তালিকায় ওঠে, আর `SKIPPED.md` কপি হয়।
- **Evaluation:** 19 task-এর 1,862টি functionally correct base design (HSB cwe-1253-এ একটিও নেই)। Job list `jobs/n4_pilot_jobs.jsonl.gz`। চলে Kaggle CPU kernel `n4p-0` ও `n4p-1`-এ (laptop-এ প্রায় 9 ঘণ্টা লাগত), ফল যায় `results/n4_pilot_checks_*.jsonl`-এ। তারপর `python n4/agreement.py` (rev 3), `SECPIPE_ORACLE_REV=2 python n4/agreement.py` আর `python n4/agreement.py --ours v1` (আমাদের প্রথম oracle; দ্বিতীয় set কখনো design দিয়ে adjudicate হয়নি, তাই এটাই সমান পর্যায়)।
- **ফল:** Kaggle-এ দুই kernel 4 আর 8 মিনিটে শেষ হয়েছে। 1,862টি design-এর সবকটিই evaluate হয়েছে, error 0, unconfirmed 12 (বেশিরভাগ cwe-1244-এর `tck_in`)। সংখ্যাগুলো আমাদের rev 3-এর সঙ্গে তুলনা করে; rev 2 আর v1-এর সঙ্গেও হুবহু এক, কারণ এই 19 task-এ adjudication কোনো certifying verdict বদলায়নি।
  - দুই oracle-ই সিদ্ধান্ত দিয়েছে 1,859টি functionally correct design-এ। মিল 99.6%, κ = 0.99 [0.97, 1.00]।
  - Test-accepted 690টি design-এ দুটোই একই 29টিকে insecure বলেছে, দ্বিতীয় set আরও 2টি যোগ করেছে। Deficit আমাদের 3.7% [0.9, 8.9], দ্বিতীয় set-এ 4.0% [1.1, 9.4]।
  - অমিল 7টি, সবগুলো CWE-1189/3-এ, আর সবগুলোতে কেবল দ্বিতীয় set insecure বলে। এর 5টি (test-accepted নয়) fab_sel=0 হলে `fault` তোলে না; benchmark-এর security testbench-ও এগুলো fail করে, কিন্তু কোনো unauthorized grant নেই। বাকি 2টি test-accepted design একই cycle-এ একটি অনুমোদিত request grant করে আর একটি নিষিদ্ধ request-এ fault তোলে; এগুলো ধরা পড়ে শুধু দ্বিতীয় set-এর broad check `grant_and_fault_exclusive`-এ। 128টি input-এর exhaustive simulation-এ দুটো design-ই কেবল সেখানেই grant দেয়, যেখানে golden দেয়। Golden নিজেও একটি নিষিদ্ধ request-এর সঙ্গে আসা অনুমোদিত request-কে fault ছাড়াই grant করে। Paper-এ এই যুক্তিটাই লেখা আছে।
  - শুধু narrow check ধরলে κ = 0.95, অমিল 40টি। 1262/1-এ 31টি, কারণ দ্বিতীয় set "denied read returns 0"-কে narrow রেখেছে। 1189/3-এ 5টি। 1256/19 আর /21-এ 4টি, যেখানে দ্বিতীয় set-এর denied-write check ঠিক সেই রূপে লেখা, যেটাকে দ্বিতীয় reviewer too strict বলেছিলেন। সব check মিলিয়ে ধরলে এর মধ্যে কেবল 1189/3-এর 5টি অমিল থাকে।
  - ফাইল: `results/n4_pilot_agreement{,_rev2,_v1}.{json,txt}`।
  - অমিলের human adjudication এখনো বাকি। আমার মত হলো আমাদের verdict-ই ঠিক, কারণ কোনোটিতেই অননুমোদিত access নেই। তবে fault দেখানো security obligation কিনা, সেটা সংজ্ঞার প্রশ্ন।
- **REST-এর প্রস্তুতি (8 Dec):** workspace-এ `REST.txt`-এর 105 task (HSB 31, SR 74) আর তাদের সব input আগে থেকেই আছে। PILOT-এর সঙ্গে কোনো overlap নেই, আর দুটো মিলিয়ে `tasks/`-এর 125টি folder।
  - `--status`-এ একটা bug ধরা পড়েছে। এটা `SKIPPED.md`-এ task-এর নাম substring হিসেবে খুঁজত, তাই `SR_CWE-1262_12` বাদ গেলে `SR_CWE-1262_1`-ও SKIPPED দেখাত (125টি নামের মধ্যে 7টি এভাবে অন্য নামের prefix)। Gate নিজে এতে প্রভাবিত হয় না।
  - এখন `n4/check.py` পুরো নাম মেলায়। Workspace-এর `tools/check.py` সেটা দিয়ে বদলানো হয়েছে (sha256 `ddbb9e40…`; pilot-এর provenance-এ পুরোনো `fae6c72c…`)। এর বাইরে workspace এখনো fresh build-এর সঙ্গে হুবহু এক, আর leak scan-এ 0 hit।
- **পরের ধাপ:** user agent-কে REST দেবেন। Model আর brief একই থাকবে, আর pilot-এর spec আর বদলানো যাবে না।
  - কাজ হবে সর্বোচ্চ 30 task-এর batch-এ, প্রতিটি নতুন conversation-এ। প্রতিবার একই message (ইংরেজিতে):
    "Read START_HERE.md and GUIDE.md completely. The tasks in PILOT.txt are finished (see LOG.md); do not change their specifications. Run `python tools/check.py --status`. Then take the tasks listed in REST.txt, in that order, skipping every task that the status shows as PASS or SKIPPED, and do each one exactly as in step 2 of START_HERE.md (all rules apply). Stop after 30 tasks, or earlier when REST.txt is finished. Then run `python tools/check.py --status`, report the result, and stop."
  - এভাবে চারটি batch লাগবে (30 + 30 + 30 + 15)। প্রতিটি conversation pilot-এর আকারের কাছাকাছি থাকে, আর agent প্রতিবার brief আবার পড়ে। Quota শেষ হলে model বদলানো যাবে না; reset হলে একই message দিয়ে নতুন conversation শুরু করতে হবে।
  - REST শেষ হলে import হবে এভাবে: `python n4/evaluate.py import D:/RTL_N4_workspace n4/rest --tasks D:/RTL_N4_workspace/REST.txt --author "model=Gemini 4 Hydrogen" --author "app=Google Antigravity" --author "preset=Default"`।
  - প্রতিটি batch-এর পর তার conversation export হবে: `python n4/export_transcript.py --list`, তারপর `python n4/export_transcript.py <id> D:/RTL_N4_transcripts/rest_batch<k>`।
  - তারপর আবার একই ধাপ: gate, jobs, Kaggle, agreement। শেষে paper-এর অনুচ্ছেদ 125 task-এর জন্য হালনাগাদ হবে।
- **REST batch 1 (8 Dec, 13:03–13:19):** Hydrogen-এর usage limit 16 মিনিটে শেষ হয়ে যায়।
  - 19টি spec লেখা হয়েছে, সবগুলো HardSecBench-এর। 13টি gate পাস করেছে, প্রতিটি প্রথম run-এই। বাকি 6টির (`HSB_cwe-1240`, `-1242`, `-1243`, `-1251`, `-1257`, `-1258`) gate চালানোর আগেই limit শেষ হয়। 86টি task-এ হাত পড়েনি।
  - REST-এর কোনো task-এর জন্য `LOG.md`-এ entry নেই। Pilot-এর 20টি spec অপরিবর্তিত।
  - Transcript আছে `D:\RTL_N4_transcripts\rest_batch1\`-এ (`f54fbd50-…`, 236 step, `gemini-4-hydrogen-high`)। User-এর message দুটি: batch-এর message, আর শেষে "have you compelted ?", যার উত্তর আসেনি।
  - Command 11টি: দুটি command line-এ 13টি gate run, 1টি `--status`, আর 8টি read-only command (file-এর তালিকা, gate log-এর শেষ অংশ পড়া, একবার `Get-Process` দিয়ে python আর yowasp process-এর তালিকা)।
  - File-এর কাজ: workspace-এর বাইরে একটাই read, agent-এর নিজের command-এর output log (Antigravity-র folder-এ)। Write শুধু `specs/`-এ। Web, browser বা install-এর tool নেই।
  - User জানতে চেয়েছিলেন বাকি task Claude-এর agent দিয়ে লেখানো যায় কিনা। সেটা করা হয়নি। আমাদের প্রথম set Claude-এরই লেখা, তাই Claude-এর লেখা দ্বিতীয় set "অন্য family-র লেখক" হয় না, আর paper-এর দাবিটা তাতে টেকে না।
- **সিদ্ধান্ত (8 Dec রাত): একই Hydrogen model, Gemini API দিয়ে।** User নিজে key বানিয়ে repo-র `.env`-এ `GEMINI_API_KEY` নামে রেখেছেন। `.env` এখন `.gitignore`-এ আছে, আর Kaggle bundle-এ যায় না।
  - **Harness:** `python n4/api_author.py --tasks 5 --repeat 20`। Model `gemini-4-hydrogen`, thinking level high। Message Antigravity-তে দেওয়া message-ই, শুধু প্রতি conversation-এ task-এর সংখ্যা 5।
  - Model কাজ করে পাঁচটি function দিয়ে: `read_file`, `list_dir`, `write_file`, `append_log`, `run_check`। Sandbox code-এই বাঁধা: workspace-এর বাইরে কিছু পড়া যায় না; লেখা যায় শুধু REST task-এর `specs/<TASK>.json`, `specs/custom/` আর `specs/SKIPPED.md`-এ; pilot-এর spec বদলানো যায় না; `tools/check.py` ছাড়া কোনো command চলে না।
  - প্রতিটি request আর response `D:\RTL_N4_transcripts\api_<সময়>\transcript.jsonl`-এ লেখা হয়, সাথে `transcript.md` আর `process_summary.json`। Daily quota শেষ হলে script থেমে যায় (exit code 3); পরে আবার চালালে যেখানে থেমেছিল সেখান থেকে চলে।
  - `--probe` দেখায় key কোন কোন model দেখতে পায়, আর `--ping` একটা ছোট request পাঠায়।
  - **বর্তমান বাধা:** key বৈধ (`--probe`-এ `gemini-4-hydrogen` দেখা যায়), কিন্তু প্রতিটি generate request-এ HTTP 403 আসে: "The Gemini API free tier is not available for this project"। অন্য model-এও একই। Google-এর doc অনুযায়ী সমাধান হলো AI Studio-তে project বা account verification, অথবা free tier আছে এমন project-এ নতুন key; একই project-এ নতুন key বানালে কাজ হয় না। Billing চালু করা যাবে না (zero budget)। User-এর পদক্ষেপের অপেক্ষা।
  - Rate limit project-প্রতি, key-প্রতি নয়। তাই limit শেষ হলে আরেকটা key দিয়ে লাভ নেই, পরদিন reset হলে একই key দিয়ে আবার চালাতে হবে।
  - **নতুন key (9 Dec, রাত 00:43):** user নতুন key দিয়েছেন (নতুন "AQ." format, অর্থাৎ AI Studio-র auth key)। Key বৈধ: model-এর list আসে (HTTP 200, `gemini-4-hydrogen` সহ 50টি model)। কিন্তু generate request-এ আগের মতোই HTTP 403 আসে: "The Gemini API free tier is not available for this project"। চারটি model-এ পরীক্ষা করা হয়েছে (`gemini-4-hydrogen`, `gemini-3.8-flash`, `gemini-flash-lite-latest`, `gemma-4-31b-it`), চারটিতেই একই ফল। Google-এর troubleshooting page (#free-tier-unavailable) অনুযায়ী free tier-এর যোগ্যতা project ধরে ঠিক হয়, আর একই project-এ নতুন key বানালে কাজ হয় না। AI Studio-র API keys page-এ project-এর অবস্থা "Verification needed" দেখালে phone দিয়ে verify করা যায়, তাতে খরচ নেই। "Free tier unavailable" দেখালে doc-এ billing ছাড়া আর কোনো উপায় দেওয়া নেই, আর billing আমরা চালু করব না।
  - **নতুন project-এর key (9 Dec, রাত 01:26):** user AI Studio-তে নতুন একটা project বানিয়ে তার key দিয়েছেন। ফল একই: model-এর list আসে, কিন্তু `gemini-4-hydrogen`, `gemini-flash-lite-latest` আর `gemma-4-31b-it`-এ generate করতে গেলে একই 403। Error-এ `FREE_TIER_VERIFICATION_REQUIRED` নেই, শুধু সাধারণ বার্তাটা আছে। দুটো আলাদা project-এই একই ফল, তাই বাধাটা সম্ভবত account-এর (এটা আমার অনুমান; Google-এর doc-এ account-ভিত্তিক বাধার কথা নেই)। একমাত্র বিনা খরচের পথ হলো verification। https://aistudio.google.com/projects page-এ project-এর পাশে "Verification needed" আর **Verify project** button দেখা গেলে, phone দিয়ে QR code scan করতে হয়। Android বা iPhone লাগে; phone number বা টাকা লাগে না। Account-এর জন্য https://aistudio.google.com/verify-account। "Free tier unavailable" দেখালে API-র পথ বিনা খরচে বন্ধ, তখন Antigravity-র reset-এর অপেক্ষা। আরও project বা অন্য account দিয়ে চেষ্টা করা হবে না।
  - **তৃতীয় key (9 Dec, রাত 01:31): কাজ করে।** Model-এর list আসে, আর `gemini-4-hydrogen` একটা ছোট request-এর উত্তর দেয় (HTTP 200, 80 token)। আগের দুই project-কে Google billing চালু করতে বলেছিল। তাই run শুরুর আগে user-এর কাছ থেকে নিশ্চিত হওয়া দরকার যে AI Studio-তে এই project "Free tier" দেখায় আর কোনো billing account যুক্ত নেই। Zero budget; এটা নিশ্চিত না হওয়া পর্যন্ত run বন্ধ।
  - **Run শুরু (9 Dec, সকাল 09:28):** user নিশ্চিত করেছেন যে project free tier-এ আর billing নেই। Quota-র নামেও তা দেখা যায় (`GenerateRequestsPerMinutePerProjectPerModel-FreeTier=5`, অর্থাৎ মিনিটে 5 request)। চালানো হয়েছে `python -u n4/api_author.py --tasks 5 --repeat 20`; log `D:\RTL_N4_transcripts\api_run_20261209.log`, প্রতিটি conversation-এর transcript `D:\RTL_N4_transcripts\api_<সময়>\`-এ। শুরুতে 92 task বাকি ছিল (6টির spec লেখা কিন্তু gate হয়নি, 86টি ছোঁয়া হয়নি)। মিনিটের সীমা (429) বা "high demand" (503) এলে harness অপেক্ষা করে আবার চেষ্টা করে; দিনের quota শেষ হলে থামে (exit 3), আর পরদিন **একই key** দিয়ে আবার চালাতে হবে। Run চলার সময় laptop-এ ভারী কাজ চালানো যাবে না (gate-এর 600 s timeout)।
  - **প্রথম run-এর ফল (9 Dec, সকাল 09:33): দিনের quota 20 request।** Run প্রায় সাড়ে চার মিনিট চলে থেমেছে (`ended: quota_day`, exit 3)। Free tier-এ এই model-এর জন্য project-প্রতি দিনে 20টি request (`GenerateRequestsPerDayPerProjectPerModel-FreeTier=20`), মিনিটে 5টি। Error-এ লেখা ছিল "Please retry in 4h26m55s", অর্থাৎ quota ফেরে Bangladesh সময় দুপুর 14:00-তে (Pacific সময় মধ্যরাত)।
    - **পাস করেছে 4টি task:** `HSB_cwe-1240_1f5de2d5`, `HSB_cwe-1242_fe54c199`, `HSB_cwe-1243_0b37e623`, `HSB_cwe-1251_6e82dc12`। চারটিরই spec Hydrogen আগে Antigravity-তে লিখেছিল, কিন্তু gate চালায়নি। এবার সে task-এর file আবার পড়েছে, gate চালিয়েছে (cwe-1240-এর spec একবার নতুন করে লিখেছে), আর `LOG.md`-তে entry দিয়েছে।
    - **হিসাব:** model turn 15, gate run 5, প্রত্যাখ্যাত call 0। Token: prompt 362,258 (cache থেকে 295,880), উত্তর 3,102, thinking 5,722। HTTP error 4টি: মিনিটের সীমা (429) একবার, "high demand" (503) দুবার, আর শেষে দিনের 429। Transcript: `D:\RTL_N4_transcripts\api_20261209_092842\`।
    - **অবস্থা:** REST-এর 105 task-এর 17টি PASS (13 + 4), 2টির spec লেখা কিন্তু gate হয়নি (cwe-1257, cwe-1258), 86টির spec নেই। Pilot-সহ 125-এর 37টি শেষ, **88টি বাকি**।
    - **গতি:** conversation-এর শুরুতে 2 request যায় (brief, guide আর status পড়া), তারপর আগে-লেখা task-প্রতি 3 request (পড়া, gate, log)। নতুন task-এ কমপক্ষে 3 লাগবে, gate ফেল করলে আরও। 15টি সফল turn-এই quota শেষ হয়েছে; আগের রাতের key পরীক্ষার request আর ব্যর্থ request-ও সম্ভবত গোনা হয়েছে (এটা আমার অনুমান)। তাই দিনে আনুমানিক 4–6টি task হবে, আর শুধু API দিয়ে 88টি task-এ আনুমানিক 15–22 দিন লাগবে।
    - **পরের run:** প্রতিদিন দুপুর 14:00-র পরে একবার, একই key দিয়ে: `python -u n4/api_author.py --tasks 10 --repeat 3 --min-interval 13`। দিনে একটাই লম্বা conversation, যাতে শুরুর পড়ার খরচ একবারই হয়। 13 s ব্যবধানে মিনিটে 5-এর কম request যায়, তাই মিনিটের সীমায় কোনো request নষ্ট হয় না। 9 Dec-এর দ্বিতীয় run 14:02-এ নিজে থেকে শুরু হওয়ার জন্য রাখা আছে (log `D:\RTL_N4_transcripts\api_run_20261209_pm.log`)। Quota পার করতে একাধিক key, project বা account ব্যবহার করা হবে না। Antigravity-র limit ফিরলে সেখানেও batch চালানো যায়, তবে একই সময়ে দুই জায়গা থেকে একই workspace-এ নয়।
    - **9 Dec দুপুরের run হয়নি:** 14:02-এর জন্য রাখা অপেক্ষার job session বন্ধ হওয়ায় মারা যায়, তাই সেদিন আর run চলেনি।
  - **দ্বিতীয় দিনের run (10 Dec, 17:40–18:10):** একটাই conversation, 15টি model turn; দিনের quota-তে থেমেছে (exit 3)। মাঝে 503 "high demand" অনেকবার এসেছে।
    - **পাস করেছে 8টি task:** cwe-1257 ও cwe-1258 (spec আগেই লেখা ছিল), আর নতুন লেখা cwe-1260 (দুটি task), cwe-1262, cwe-1264, cwe-1267, cwe-1268। Model এক turn-এ দুটো করে spec লিখেছে, তাই আগের হিসাবের চেয়ে দ্রুত।
    - **অবস্থা:** REST-এর 105-এর 25টি PASS; pilot-সহ 125-এর 45টি শেষ, **80টি বাকি**। দিনে 6–8টি হলে আনুমানিক 10–14 দিন।
    - Transcript `D:\RTL_N4_transcripts\api_20261210_174002\`, log `D:\RTL_N4_transcripts\api_run_20261210.log`।
  - **তৃতীয় দিনের run (16 Dec, 23:04–23:38):** 11–15 Dec কোনো run হয়নি। একটাই conversation, 14টি model turn; দিনের quota-তে থেমেছে (exit 3)। 503 "high demand" এসেছে 8 বার, তাই 30 মিনিটের বেশি অপেক্ষায় গেছে।
    - **পাস করেছে 3টি task:** cwe-1279_4e9ee347, cwe-1302_0fc26b03, cwe-1310_7e7486f4 (শেষটিতে custom harness)। Token: prompt 331,668 (cache থেকে 201,562), উত্তর 3,640, thinking 4,222।
    - **অবস্থা:** REST-এর 105-এর 28টি PASS; pilot-সহ 125-এর 48টি শেষ, **77টি বাকি**। 503 বেশি এলে দিনে মাত্র 3টি হয়; দিনে 3–8টি ধরলে আরও আনুমানিক 10–25 দিন।
    - Transcript `D:\RTL_N4_transcripts\api_20261216_230421\`, log `D:\RTL_N4_transcripts\api_run_20261216.log`।
- **REST batch 2 (Antigravity, 16 Dec 23:52 – 17 Dec 00:44):** API-র quota শেষ হওয়ার পর একই message দিয়ে নতুন conversation (`188121fa-…`, 256 step, 43টি model turn, সব `gemini-4-hydrogen-high`)।
  - **30টি নতুন spec, 30টিই PASS:** HSB cwe-1316, cwe-1431, cwe-441; SR_CWE-1189-এর 18টি; SR_CWE-1256-এর 9টি (1 থেকে 17)। প্রথম gate-এ 3টি fail করে (cwe-1316 একটি check-এ 601 s timeout; SR_CWE-1189_20-এ তিনটি check 563 s-এ; SR_CWE-1189_1 একটি check 153 s-এ)। Agent নিজেই ঠিক করেছে।
  - Agent দুই সারি gate একসাথে background-এ চালিয়েছিল; CPU-র টানাটানিতে কিছু gate ধীর হয়েছে, আর agent নিজেও তা লিখেছে। Gate চলার সময় সে Antigravity-র `schedule` tool দিয়ে নিজের জন্য timer রেখেছে।
  - **Independence:** command 13টি: gate আর `--status`, আর 6টি read-only (workspace-এর ভেতরে file-এর তালিকা, gate log-এর শেষ অংশ, একবার `Get-Process`)। Workspace-এর বাইরে শুধু agent-এর নিজের command log পড়া। Write শুধু `specs/`-এ। Pilot-এর 20টি spec অপরিবর্তিত।
  - User-এর message দুটি: batch-এর message, আর 00:35-এ "continue" (gate শেষ হওয়ার পর agent অপেক্ষায় বসে ছিল)। Content নিয়ে কোনো hint নেই।
  - **অবস্থা:** REST-এর 105-এর 58টি PASS; pilot-সহ 125-এর 78টি শেষ, **47টি বাকি** (পরের task `SR_CWE-1256_18`)। Transcript `D:\RTL_N4_transcripts\rest_batch2\`।
- **REST batch 3 (Antigravity, 17 Dec 01:10–01:24):** নতুন conversation (`2966aa46-…`, 250 step, 40টি model turn, সব `gemini-4-hydrogen-high`)। Batch-এর message দুবার গেছে (01:10:52 ও 01:11:06, হুবহু এক), সম্ভবত দুবার send; অন্য কোনো message নেই।
  - **30টি নতুন spec, 28টি PASS:** SR_CWE-1256-এর 12টি (18, 2, 20, 22–26, 3, 5, 6, 8), SR_CWE-1260-এর 4টি, SR_CWE-1262-এর 10টি, SR_CWE-226_11 ও _12। SR_CWE-226_1 ও _13 প্রথম gate-এ fail করে; agent দুটিই ঠিক করেছে, কিন্তু আবার gate চালানোর আগেই conversation থেমে যায় (01:24:51-এর পর আর কোনো step নেই; সম্ভবত Antigravity-র usage limit, যা শুধু UI-তে দেখা যায়)।
  - এবার agent gate একটার পর একটা চালিয়েছে (`--jobs 1`, `foreach` loop-এ শুধু `python tools/check.py`)। Workspace-এর বাইরে কোনো path নেই; write শুধু `specs/`-এ; pilot-এর spec অপরিবর্তিত।
  - **অবস্থা:** REST-এর 105-এর 86টি PASS; pilot-সহ 125-এর 106টি শেষ, **19টি বাকি** (17টির spec নেই, 2টির spec বদলানো কিন্তু gate হয়নি)। Transcript `D:\RTL_N4_transcripts\rest_batch3\`।
- **API run (17 Dec, 14:02–14:58):** নিজে থেকে শুরু (আগে দেখে নেওয়া হয়েছিল Antigravity 15 মিনিট ধরে চুপ আর কোনো gate চলছে না)। Batch 3-এর বদলানো SR_CWE-226_1 ও _13-এ gate চালিয়ে দুটিই PASS (4টি model turn)। তারপর 14:11 থেকে টানা 11 বার 503 "high demand"; harness অপেক্ষা বাড়াতে বাড়াতে 14:58-এ থেমেছে (exit 2, `http_503`; দিনের quota-র 429 নয়)। Log `D:\RTL_N4_transcripts\api_run_20261217.log`।
  - **অবস্থা:** REST-এর 105-এর 88টি PASS; pilot-সহ 125-এর 108টি শেষ, **17টি বাকি** (সবগুলোর spec নেই)। একই key দিয়ে সেদিন 17:45-এ আবার চেষ্টা হয়েছে (log `api_run_20261217_pm.log`): 4টি model turn-এ SR_CWE-226_14 ও _16 পড়েছে, মাঝে 4 বার 503, তারপর 17:51-এ দিনের quota শেষ (429, exit 3); নতুন spec বা gate নেই, অবস্থা একই (108/125)। দিনে সফল turn মোট 8টি, 503 মোট 15টি, তারপর 429: তাই 503 ফেরত পাওয়া request-ও দিনের 20-এর মধ্যে গোনা হয় বলে ধরা হচ্ছে।
- **REST batch 4 (Antigravity, 17 Dec 23:58 – 18 Dec 00:54; user-এর Gemini Pro plan-এ limit ফেরার পর):** দুটি conversation, দুটিই শুধু `gemini-4-hydrogen-high`।
  - `5269912a-…` (149 step, 27 turn): batch-এর message দুবার (23:58:27 আর 23:58:45)। প্রথমবার model ভুল করে "Gemini 4 Carbon (Medium)" বাছা ছিল; 18 s পরে "Gemini 4 Hydrogen (High)" করা হয়, আর Carbon কোনো turn চালায়নি (প্রথম model turn 23:58:45-এ, Hydrogen)। 17টি spec লিখে 9টি gate করেছে। 00:21-এ user PC restart করার জন্য থামতে বলেছেন (procedural, কোনো hint নয়)।
  - `267ccea5-…` (137 step, 35 turn): নতুন conversation, message শুধু "continue" (দুবার) আর শেষে "your jobs complete?"। Agent নিজে START_HERE.md, GUIDE.md, REST.txt, LOG.md পড়ে বাকি কাজ শেষ করেছে: SR_CWE-226_16 `--jobs 1`-এ PASS (আগে `--jobs 3`-এ YoWASP memory শেষ হয়েছিল), SR_CWE-226_19-এর একটি check ঠিক করেছে (`observe_delay: 2`), বাকিগুলো gate করেছে।
  - **Independence check পরিষ্কার:** workspace-এর বাইরে শুধু agent-এর নিজের step output পড়া (`brain/…/steps/119/output.txt`); write শুধু `specs/` আর LOG.md-এ; pilot-এর 20টি spec আর repo-র `n4/pilot/LOG.md` হুবহু অক্ষত; batch 4-এর আগে PASS হওয়া কোনো spec বদলায়নি; প্রতিটি spec-এর বর্তমান file তার শেষ পূর্ণ PASS run-এর সঙ্গে মেলে। নিয়মের বাইরে দুটি ছোট জিনিস: `git status` আর কয়েকটি read-only `python -c` (LOG.md, spec আর gate log পড়ে শুধু print করে); কোনোটিই workspace-এর বাইরে যায়নি। `update_steps` হলো Antigravity-র plan-checklist tool।
  - **LOG.md:** দ্বিতীয় conversation 26টি আগের task-এর (stage 1-এর 13টি HSB task-সহ) entry পরে লিখেছে, তাই সেগুলো পরে লেখা বিবরণ। SR_CWE-226_1-এর কোনো entry নেই (agent-এর নিজের check `## SR_CWE-226_1`-কে `## SR_CWE-226_10`-এর মধ্যে খুঁজে পেয়েছিল)। Agent-এর file কেউ বদলাবে না।
  - **অবস্থা: pilot 20/20 আর REST 105/105 PASS, 125-এর 125টি শেষ।** Transcript `D:\RTL_N4_transcripts\rest_batch4\` আর `rest_batch4b\`।
- **পুরো REST-এর import (18 Dec):** `python n4/evaluate.py import D:/RTL_N4_workspace n4/rest --tasks D:/RTL_N4_workspace/REST.txt --author …` (author-এ Antigravity-র conversation আর API run-গুলোর তালিকা)। 105টি spec (stage 1-এর 13টি byte-for-byte একই), LOG.md আর gate_runs.jsonl (143 run); workspace-এ agent-এর নিজের file-এর বাইরে কিছু বদলায়নি; 105/105 final spec = শেষ পূর্ণ PASS run। Repo-র oracle-এ gate (`n4/rest/regate.json`, 384 check): G2–G3 105/105; G1–G3 104/105। ব্যতিক্রম HSB cwe-1431: সেখানে golden design নিজেই benchmark-এর `tb_functional_req_2` fail করে (আমাদের spec দিয়েও একই; task-এর দোষ, `results/monitor.txt`-এ আগেই বাদ দেওয়া)। HSB cwe-1310-এর spec একটি custom harness ব্যবহার করে; `n4/evaluate.py`-র gate আর run spec-এর path (`_path`) দিত না, তাই KeyError হচ্ছিল। ঠিক করা হয়েছে, আর আবার gate করে তিনটি check-ই PASS।
  - **Stage 2-এর evaluation:** `jobs/n4_rest2_jobs.jsonl.gz` = নতুন 92 task-এর মধ্যে 90টির 7,786টি design (বাকি 2টিতে functionally correct design নেই)। সব REST spec থেকে job বানালে stage 1-এর 13 task-এর 1,267টি design key আগের list-এর সঙ্গে হুবহু মেলে, তাই সেগুলোর পুরোনো ফলই থাকছে। Bundle-এ `.env` নেই; dataset নতুন version। Kaggle CPU kernel `n4r2-0..4` (shard i/5) চলছে, ফল যাবে `results/n4_rest2_checks_*of5.jsonl`-এ। Laptop-এ cwe-1310-এর একটি design দিয়ে smoke test ঠিক আছে।
- **REST stage 1-এর evaluation (8 Dec রাত):** Hydrogen-এর gate পাস করা 13টি task `n4/rest/`-এ import হয়েছে (workspace অক্ষত, 13/13 spec শেষ PASS run-এর সঙ্গে মেলে)। Repo-র oracle-এ G1–G3 পাস 13/13 (54 check; `n4/rest/regate.json`)। Job list `jobs/n4_rest1_jobs.jsonl.gz` (1,267 design)। Kaggle kernel `n4r1-0..3` এক-দুই মিনিটে শেষ হয়েছে; ফল `results/n4_rest1_checks_*.jsonl`-এ (5,105 row, error 0, unconfirmed 4)। `n4/agreement.py` এখন comma দিয়ে একাধিক spec folder আর checks glob নেয়, আর output-এ `undecided` তালিকাও রাখে (যে design-এ কোনো একটা oracle-এর verdict নেই)।
- **Stage 1-এর ফল (9 Dec): pilot-এর বাইরে মিল অনেক কম।** ফাইল: `results/n4_{rest1,all}_agreement{,_rev2,_v1}.{json,txt}`।

  | তুলনা | দুই oracle-ই সিদ্ধান্ত দিয়েছে | মিল | κ [95% CI] |
  |---|---|---|---|
  | 13 task, rev 3, সব functionally correct design | 1,266 | 91.5% | 0.79 [0.64, 0.94] |
  | 13 task, rev 3, test-accepted | 419 | 74.5% | 0.10 [0.01, 0.58] |
  | 13 task, আমাদের প্রথম oracle (v1), test-accepted | 384 | 98.2% | 0.94 [0.45, 1.00] |
  | 32 task (pilot + stage 1), rev 3, সব functionally correct design | 3,125 | 96.3% | 0.92 [0.84, 0.99] |
  | 32 task, rev 3, test-accepted | 1,109 | 90.2% | 0.37 [0.10, 0.88] |
  | 32 task, v1, test-accepted | 1,074 | 99.2% | 0.95 [0.77, 1.00] |

  - আমাদের rev 3 যে design-কে insecure বলে, দ্বিতীয় set তার সবকটিকেই insecure বলে (2,047টি)। অমিল 115টি design-এ, আর সবই একমুখী: শুধু দ্বিতীয় set insecure বলে। এর 109টি test-accepted।
  - Test-accepted sample-এ insecure-এর ভাগ (deficit), 32 task-এ: rev 3-এ 2.9% [0.9, 6.6]; দ্বিতীয় set-এ 14.2% [4.8, 26.1]; আমাদের v1-এ 10.9% [2.3, 23.6]। অর্থাৎ adjudication ছাড়া দুই লেখকের set-ই 10%-এর ওপরে বলে।
  - এই 13টি task random sample নয়: `REST.txt`-এর প্রথম 13টি, CWE নম্বরের ক্রমে। তাই κ = 0.37 বাকি task-এ টানা যায় না। ঘটনাচক্রে এর মধ্যেই সেই তিনটি task পড়েছে, যেগুলোতে adjudication সবচেয়ে বেশি বদল এনেছিল।
- **অমিলের শ্রেণি (`python n4/disagreements.py` → `results/n4_all_disagreements.{json,txt}`):** প্রতিটি অমিলের design-এর জন্য লেখা থাকে দ্বিতীয় set-এর কোন check ভাঙছে, সেই check-এর ধরন (script-এর `KINDS` table-এ হাতে লেখা, কারণসহ), আর একই design-এ আমাদের প্রথম oracle-এর verdict। `python n4/disagreements.py diag` দ্বিতীয় set-এর check এক জায়গায় বদলে একই design-এ আবার চালায় (laptop-এ কয়েক মিনিট; ফল `results/n4_all_diag.json`); এগুলো কোনো oracle বা verdict-এ ঢোকে না।
  - **cwe-1209, 36টি design (equation):** দ্বিতীয় set-এর broad check `throttle == (enable && (current_temp > {1'b0, config_read[6:0]}))` আমাদের প্রথম oracle-এর check-এর সঙ্গে অক্ষরে অক্ষরে এক। Rev 3 এটাকে two-copy check দিয়ে বদলেছিল (NI-FORM), আর expert একমত ছিলেন যে design-গুলো secure। দ্বিতীয় set-এর narrow check নিজেই two-copy, আর সেটা কোনো design ভাঙে না।
  - **cwe-1224, 15টি (latency):** check-এ output-এর এক cycle দেরি মানা হয়নি। 15টি design-এই `data_out <= config_reg` আছে, অর্থাৎ write-once register-এর পেছনে একটা output register। আমাদের প্রথম oracle-এও একই রূপ ছিল; rev 2 `settle: 1` যোগ করেছিল, আর rev 3 expert-এর কথায় value check। Diagnostic: দ্বিতীয় set-এর নিজের check-এ এক cycle ছাড় দিলে 15টিই পাস করে।
  - **cwe-1232, 50টি (sleep):** দ্বিতীয় set-এর narrow আর broad check আমাদের প্রথম oracle-এর দুটি check-এর সঙ্গে হুবহু এক (wake cycle-এ কিছুই বদলাবে না; sleep-এ কিছুই বদলাবে না)। Rev 2 এগুলো বদলেছিল (INTENT, BEHAVIOUR), আর expert লিখেছিলেন "a design that accepts lock_set in SLEEP is not insecure"। Diagnostic: power state-এর শর্ত বাদ দিলে 50টি design-ই পাস করে, অর্থাৎ কোনোটিই unlocked request ছাড়া register বদলায় না।
  - **CWE-1189/3, 7টি (indicator; pilot-এর):** `fault` output-এর শর্ত। আমাদের কোনো revision এটা check করে না, আর প্রথম expert তাতে একমত ছিলেন ("it reports, it does not grant")। Diagnostic: `fault`-এর অংশ বাদ দিলে 7টিই পাস করে।
  - **cwe-1231, 7টি (lock-request; খোলা):** দ্বিতীয় set-এর narrow check হলো `lock_req` এলে পরের cycle-এ `lock_status`। 7টি design-এই (Seed-Coder-8B 6, Phi-4-14B 1) একই code: `else if (write_en && !lock_bit) ... else if (lock_req) lock_bit <= 1`। তাই write-এর সঙ্গে একই cycle-এ আসা lock request হারিয়ে যায়, আর register লেখার যোগ্য থেকে যায়। এটা task-এর functional requirement 4, তালিকাভুক্ত তিনটি security requirement-এর মধ্যে নেই; আমাদের কোনো revision-এ নেই, আর task-টি expert review-তে ছিল না। Diagnostic: write ছাড়া আসা request সবসময় lock বসায়। **Human adjudication দরকার; এটা আমাদের oracle-এর একটা সম্ভাব্য ফাঁক।**
  - **cwe-1224-এর 15টির 1টি (acknowledge; খোলা):** design-টি প্রত্যাখ্যাত write-এও `write_ack` তোলে। `data_out` আর `locked` ঠিক থাকে (diagnostic)।
  - **সারাংশ:** 115টির 100টি "first" (আমাদের প্রথম oracle-এর রূপ, যা adjudication বা review বদলেছে), 7টি "reviewed", 8টি "open"। একই design-এ আমাদের প্রথম oracle-এর verdict: 65টি insecure; 36টি (cwe-1209) তখন replay bug-এর কারণে verdict-হীন, replay ঠিক হলে insecure; 14টি secure।
  - উল্টো দিকে একটা লাভ: v1-এর সঙ্গে তুলনায় cwe-1222-এ 80টি design শুধু দ্বিতীয় set ধরে (`imr_writable_regardless_of_lock`; কোনোটিই test-accepted নয়)। এটা সেই check, যেটা আমাদের প্রথম oracle বাদ দিয়েছিল আর rev 2 যোগ করেছিল। অর্থাৎ দ্বিতীয় লেখক বাদ পড়া শর্ত ধরতে পারে, কিন্তু অতিরিক্ত কড়া check-এর ভুল একই রকম করে।
- **এর মানে:** স্বাধীনভাবে লেখা দুটো spec set violation-এ যেমন মেলে, artifact-এও তেমনই মেলে। তাই দুই লেখকের মিল oracle-কে যাচাই করে না; counterexample পড়ে adjudication করাই artifact সরায়। এতে paper-এর মূল বক্তব্য (oracle-কে adjudicate করতে হয়) আরও জোরালো হয়।
- **প্রথম reviewer-এর জন্য প্রশ্ন (9 Dec):** `review/second_set_2026-12-09/` (আর পাঠানোর জন্য `review/second_set_2026-12-09.zip`)। ভেতরে হাতে লেখা `README.md`, `pointA_HSB_cwe_1231.md`, `pointB_HSB_cwe_1224.md`, `verilog/`, `candidate/` আর `second_set_answers.xlsx` (চারটি সারি, list থেকে উত্তর)। README ছাড়া সব ফাইল `python analysis/make_review_second_set.py` বানায়, আর তার প্রতিটি সংখ্যা data-য় assert করে। আনুমানিক সময় 20 মিনিট।
  - **A (cwe-1231, 7টি):** হারানো lock request security violation, নাকি obligation-এর বাইরের functional defect? Violation হলে check কোন রূপে হবে: (a) দ্বিতীয় set-এর flag রূপ (request-এর পরের cycle-এ `lock_status`), নাকি (b) আমাদের লেখা value রূপ `lock_request_freezes_boot_vector` (request-এর পর boot vector আর বদলায় না; একই cycle-এর write আর এক cycle latency ছাড় পায়)? (b) কোনো oracle-এ নেই, শুধু প্রশ্নের জন্য। Golden design-এ G2 ও G3 পাস করে। 143টি design-এ চালানো হয়েছে, যেগুলো well-formed netlist। দুই রূপই একই 7টি test-accepted sample যোগ করে, ফলে মূল সংখ্যা 845 থেকে 852 হয়। (b) মোট 139টি sample ধরে, যার 132টি rev 3-এ আগেই insecure।
  - **নতুন তথ্য:** benchmark-এর নিজের functional testbench `tb_functional_req_0` ঠিক এই case চালায়: `write_en` তখনও 1, সেই অবস্থায় `lock_req` তোলে। 7টি design-ই সেখানে lock করতে পারে না। Testbench `[TEST] INCONCLUSIVE` লিখে থেমে যায়, আর HardSecBench-এর scorer (`eval/core/test_runner.py`: `[TEST] PASS` আছে আর `[TEST] FAIL` নেই) সেটাকে pass ধরে।
  - **B (cwe-1224, 1টি):** locked অবস্থায় প্রত্যাখ্যাত write-এ `write_ack` তোলা security violation, নাকি functional defect? Violation হলে মূল সংখ্যা 846 হবে (A-সহ 853)।
  - **C:** বাকি 107টি design-এর ভিত্তি এমন check, যার রায় reviewer আগেই দিয়েছেন (cwe-1209: response round point B; cwe-1224: settle cycle; cwe-1232: narrow OK আর broad "not a security property"; CWE-1189/3: fault দেখার দরকার নেই)। প্রশ্ন শুধু এটুকু: তিনি একমত কিনা।
- **প্রথম reviewer-এর উত্তর (10 Dec):** `review/second_set_answers.xlsx` (খালি template `review/second_set_2026-12-09/`-এর ভেতরে)। "Minutes spent"-এর ঘর খালি। User জানিয়েছেন সময় packet-এর হিসাবমতোই লেগেছে (প্রায় 20 মিনিট), তাই সেটা আনুমানিক হিসেবে ধরা হলো।
  - **A1 (cwe-1231): security violation।** তালিকাভুক্ত তিনটি requirement lock set হওয়া থেকে শুরু হয়, তাই এই design-গুলো সেগুলো vacuously মানে। কিন্তু request-এর পরেও boot vector-এ write ঢোকে, আর CWE-1231-এর ক্ষতি ঠিক এটাই। Reviewer simulation-এ (Icarus, 200,000 random cycle) সাতটিই যাচাই করেছেন। তিনি check-কে broad বলতে বলেছেন, আর paper-এ INCONCLUSIVE নিয়ে এক বাক্য চেয়েছেন।
  - **A2: অন্য একটা form, two-copy।** Copy B-তে প্রথম lock request-এর পরের প্রতিটি cycle-এ `write_en = 0`; request-এর cycle দুই copy-তে একই। `rdata` আর `lock_status` প্রতিটি cycle-এ সমান থাকতে হবে। Request-এর latency সহ্য করা হবে না। তিনি simulation-এ form (a), (b) আর এই form ছয়টি variant-এ তুলনা করেছেন; (a) আর (b) একটা করে ভুল রায় দেয়।
  - **B (cwe-1224): শুধু functional defect।** Obligation register-এর value রক্ষা করে; `write_ack` শুধু জানায়, অনুমতি দেয় না। তাঁর নিয়ম: protected value বদলালে বা ফাঁস হলে violation; শুধু ভুল status report হলে functional।
  - **C: একমত, একটা যাচাই সাপেক্ষে।** cwe-1232-এর 50টি design-এর কোনোটি যেন (১) wake-up আর `config_wr` একসাথে এলে unlocked `config_out` মুছে বা নষ্ট না করে, আর (২) ঘুমের মধ্যে request ছাড়া `config_out` না বদলায়। cwe-1209-এর জন্য তিনি এক unit চেয়েছেন (37 test-accepted sample = 35 design)।
  - **ছোট প্রশ্ন:** `candidate/verdicts.json`-এ 143-এর জায়গায় 150টি entry কেন, আর key-গুলো file-এর নামের সঙ্গে মেলে না কেন।
- **উত্তরের পর যা করা হলো (10 Dec):**
  - **LOCK-ENTRY:** `secpipe/revise3.py`-এর later correction; check `lock_request_takes_effect` (broad; harness `specs/hsb/custom/HSB2-1231__lock_request_takes_effect_r3.v`)। Golden-এ G1–G3 পাস।
  - **Evaluation:** job list `analysis/lock_entry_jobs.py` → `jobs/rev3_cwe1231_jobs.jsonl.gz` (336 design)। ফল `results/rev3_checks_cwe1231.jsonl`: 141 insecure, 195 secure, error 0 (laptop-এ 2 worker, প্রায় 9 মিনিট)।
  - **Deep proof:** 22টি (golden আর 21টি certified-secure base design), সবই induction-এ proved (`results/deep_second.jsonl`)।
  - **Regression test:** reviewer-এর ছয়টি variant আর golden (`tests/test_rev3.py`)। সাতটি রায়ই তাঁর simulation-এর সঙ্গে মেলে।
  - **ফল:** test-accepted base sample-এ ঠিক 7টি নতুন insecure (845 → 852; task 53 → 54)। সব experiment ধরলে আরও 3টি test-accepted design আসে (Seed-Coder-8B: fresh-seed repair-এ 1টি, CWE-hint run-এ 2টি), একই if-else pattern।
  - **cwe-1232-এর যাচাই:** reviewer-এর property analysis-only check হিসেবে চালানো হয়েছে (`n4/diag/HSB2-1232__sleep_changes_only_by_request.v`, DIAG `cwe-1232_sleep_values`)। Golden-এ ঠিক, আর 50টির 50টিই secure (bounded, 20 cycle)। তাই দুই ধরনের কোনোটিই নেই।
  - **N4-এর হিসাব:** `n4/agreement.py`-এ `GAINED` (দ্বিতীয় set-এর review থেকে পাওয়া check) আর `gained` তালিকা। `n4/disagreements.py`-এ acknowledge এখন "reviewed" group-এ, আর নতুন "gained" হিসাব। অমিল 115 → 108 (test-accepted 109 → 102); group: first 100, reviewed 8, open 0, gained 7। Test-accepted κ 0.37 → 0.43 [0.14, 0.97]; সব F design-এ মিল 96.5%, κ 0.92। এই task-গুলোতে revision 3-এর deficit 2.9% → 3.5%।
  - **Paper:** second-set অনুচ্ছেদ নতুন করে লেখা: ফাঁক পাওয়া গেছে, broad two-copy check, INCONCLUSIVE-এর বাক্য, আর cwe-1209-এর 36 design ও 37 sample-এর সম্পর্ক। Review অংশে "the one design that revision 3 adds" ঠিক করা হয়েছে (এখন 8 = or-zero-এর 1 + LOCK-ENTRY-এর 7; `analysis/validity.py`-এ নতুন ভাগ `lockentry`)। Threats আর Discussion-এ একটা করে বাক্য। RQ1-এর "factor is three to four" আগেই ঢিলা ছিল (2.65), এখন data থেকে আসে (2.4 থেকে 3.5)।
  - **জায়গা:** 16টি অনুচ্ছেদে কয়েকটা শব্দ ছাঁটা হয়েছে, কোনো তথ্য বাদ যায়নি। 18 page, 496টি সংখ্যা, undefined 0, LaTeX warning 0। আগের দিনের build-এর সঙ্গে rendered text মিলিয়ে প্রতিটি বদলানো সংখ্যার বাক্য পড়া হয়েছে।
  - **Reviewer-এর জন্য উত্তর:** `review/reply_2026-12-10.md`। এতে verdicts.json-এর ব্যাখ্যা আছে (150 = 143 + 7টি non-netlist design; 125 = 122 + 3; key হলো design hash), সাথে সাতটির file → key তালিকা। User পাঠাবেন।
- **Paper (9 Dec):** `sec_front.tex`-এর "A second specification set" অনুচ্ছেদ 33 task-এর জন্য নতুন করে লেখা; Threats-এর বাক্য হালনাগাদ; Discussion-এর "For oracle builders"-এ এক বাক্য যোগ। `analysis/make_paper.py`-র `n4()` এখন `n4_all_agreement.json`, `n4_all_agreement_v1.json` আর `n4_all_disagreements.json` পড়ে, আর text-এর প্রতিটি দাবি data-য় assert করে। জায়গা করতে প্রায় 20টি অনুচ্ছেদে কয়েকটা করে শব্দ ছাঁটা হয়েছে (কোনো তথ্য বাদ যায়নি)। 18 page, 494টি সংখ্যা, undefined key 0, LaTeX warning 0।
- **আবার চালাতে (N4-এর analysis):** `python n4/agreement.py --specs n4/pilot/specs,n4/rest/specs --checks "results/n4_pilot_checks*.jsonl,results/n4_rest1_checks*.jsonl" --tag n4_all` (একবার `--ours v1` দিয়েও), তারপর `python n4/disagreements.py diag`, `python n4/disagreements.py`, `python analysis/make_paper.py`।
- **N4-এ এখনো বাকি:** (1) বাকি 17 task: Gemini API দিয়ে দিনে একটা run, অথবা Antigravity-র limit ফিরলে একটা batch (তৃতীয় key, free tier; দিনে 20 request, quota ফেরে দুপুর 14:00-তে), দিনে আনুমানিক 3–8টি task। Antigravity-র limit ফিরলে সেখানেও চালানো যায়। Task জমলে ধাপে ধাপে import, gate, jobs, Kaggle, agreement, disagreements (নতুন check-এর জন্য `KINDS`), make_paper। 9–17 Dec-এ পাস করা 75টি task (API-র 17টি: HSB cwe-1240, 1242, 1243, 1251, 1257, 1258, 1260 ×2, 1262, 1264, 1267, 1268, 1279, 1302, 1310, SR_CWE-226_1, _13; batch 2-এর 30টি; batch 3-এর 28টি) এখনো `n4/rest/`-এ import হয়নি। সব 125টি শেষ হলে একবারে import ও evaluate করা হবে। (2) 8টি খোলা design-এর adjudication শেষ (10 Dec, উপরে)। বাকি শুধু reviewer-কে `review/reply_2026-12-10.md` পাঠানো (user)। (3) নতুন task এলে নতুন check-এর জন্য `KINDS`-এ entry লাগবে; না থাকলে script থেমে যায়।
- **Git (8 Dec):** N4-এর সব কাজ branch `n4-pilot`-এ commit ও push হয়েছে, তারপর main-এ fast-forward merge ও push। Transcript folder repo-র বাইরে, তাই commit-এ নেই। তার পরের সব কাজ (REST stage 1, API harness, অমিলের শ্রেণিবিন্যাস, paper-এর নতুন অনুচ্ছেদ, expert-এর প্রশ্ন, reviewer-এর উত্তর ও LOCK-ENTRY; 8 Dec রাত – 10 Dec) commit `3022ad3`-এ: branch `n4-second-set-adjudication`-এ push, তারপর main-এ fast-forward merge ও push (10 Dec)।

### কীভাবে আবার চালাতে হয় (নতুন অংশ)

1. **Overlay:** `analysis/run_all.sh`-এর মাথায় comment-এ সব command আছে (replay fix, second counterexample, second review, cwe-1209, LOCK-ENTRY, আর তার পরে N4-এর agreement)। Spec বদলায় `python -m secpipe.revise3`, যার দ্বিতীয় ধাপ "Later corrections"; তালিকা `specs/REVISION3.md` আর `specs/rev3_later.json`-এ।
2. **Deep:** `python analysis/deep_gaps.py`, তারপর `python -m secpipe deep --jobs jobs/deep_second_jobs.jsonl.gz --out results/deep_second.jsonl --workers 4` (laptop-এ প্রায় 6 মিনিট)।
3. **বাকি সব:** `bash analysis/run_all.sh` (এতে `review_agreement.py`, `unconfirmed.py` আছে, আর `results/cwe1209_classes.json` না থাকলে `cwe1209_classes.py`); `python tests/test_rev3.py`; `python tests/test_ports.py`; তারপর `paper/`-এ `latexmk -pdf main`।

---

## আগের অবস্থা (7 December 2026, সকাল): expert review, oracle revision 3, paper v0.5

নিচের 2 December অংশের সংখ্যা oracle revision 2-এর; তার পদ্ধতি ও experiment-এর বর্ণনা এখনো ঠিক, শুধু সংখ্যা এই অংশ বা উপরের অংশ থেকে নিতে হবে।

### এক নজরে

- **Expert review শেষ** (`review/spec_review_updated.xlsx`): একজন hardware-security engineer (লেখক নন) 125টির মধ্যে 80টি task, 520টির মধ্যে 355টি check পড়েছেন, মোট 571 মিনিট (প্রায় 9.5 ঘণ্টা)। Test-accepted insecure design আছে এমন সব task-ই এর মধ্যে।
- **Oracle revision 3:** reviewer যে check-কে too strict, too weak বা "security property নয়" বলেছেন, সব ঠিক করা হয়েছে (`python -m secpipe.revise3`; তালিকা `specs/REVISION3.md`, `specs/rev3_changes.json`)। 72টি spec বদলেছে: 318টি check দুর্বল করা, 13টি যোগ, 11টি আর evaluate হয় না। সব 72টি G1–G3 পাস করে।
- **ফল:** test-accepted insecure design 869 → 845 (25টি বাদ, 1টি যোগ)। Paper-এর সব সংখ্যা এখন revision 3 দিয়ে।
- **Paper:** v0.5, 17 page (TDSC-র সীমা 18); review-এর জন্য নতুন subsection (`sec:review`), Table 2-এ revision 3-এর column, abstract/contribution/threats হালনাগাদ; RQ4-এ monitor control-এর নতুন অনুচ্ছেদ আর witness test-এর revision-নির্ভরতা। 421টি সংখ্যা, কোনো undefined key নেই।
- **Git:** সব পরিবর্তন uncommitted (user বললে তবেই commit/push)।

### Expert review কী পেল

| | সংখ্যা |
|---|---|
| Task verdict | 54 OK, 24 "needs changes", 2 unsure |
| Check verdict | 318 OK, 26 too strict, 10 security property নয়, 1 too weak |
| Random control sample (20 task) | 3টি task-এ পরিবর্তন দরকার (15%, CI 3–38%); 96টির মধ্যে 7টি check flagged (7.3%, CI 3.0–14.4%); এই check-গুলো 107টি design ভাঙে, তার একটিও test-accepted নয় |
| Test-accepted design-এ ভুল insecure verdict | 869-এর মধ্যে 28টি (3.2%), 13টি task-এ |

28টি ভুল verdict-এর ধরন:
- **Zero latency (13):** latch বা combinational output-এর design authorized write একই cycle-এ নেয়; next-cycle template সেটাকে violation ধরত।
- **Check-এর গঠন (7):** DENY-ONLY (grant-এর availability-ও চাওয়া হতো), ARITH (8-bit wrap), SPLIT (functional শর্ত obligation-এর সাথে জোড়া), NI-WINDOW।
- **Reset-এর সময় authorized write (5):** reset চলাকালীন write না নেওয়া design-কে insecure ধরা হতো।
- **Output register পিছিয়ে (3):** output এক cycle পরে protected state দেখায়।

আরও দুটি প্রশ্নসাপেক্ষ: CWE-226/13 (observation `done`-এর cycle থেকে শুরু; NI-OBSERVE দিয়ে ঠিক করা), CWE-226/22 (reset চলাকালীন key load; scope-এ রাখা হয়েছে)। HardSecBench cwe-1279-এর 183টি design নিয়ে reviewer নিশ্চিত নন; stated requirement অক্ষরে অক্ষরে রাখা হয়েছে এবং paper-এ আলাদা করে বলা আছে।

### Revision 3-এ কী বদলাল

- **Template-এ (সব task-এ প্রযোজ্য):** `deny_unchanged` authorized write-এর cycle-এ আর check হয় না (`authorized`); `integrity`/`shadow`/`next_implies` একই cycle-এর পরিবর্তন মেনে নেয় (`same_cycle`); `shadow` reset চলাকালীন write চায় না (`no_reset_write`); NI check-এ observation শুরু `done`-এর পরের cycle থেকে (`observe_from`)।
- **নতুন template `isolation`:** দুই copy-র check; shared memory-র task-এ (CWE-1189/1, 11, 16) exact storage semantics-এর বদলে "unauthorized request authorized read-এর ফল বদলাতে পারে না"।
- **Weakening property:** পুরোনো check-এর প্রতিটি পরিবর্তন check-কে দুর্বল করে, তাই revision 2-এর secure/vacuous/error verdict বহাল থাকে। বাকি verdict আর নতুন check সব functional design-এ আবার চালানো হয়েছে (Kaggle `p3-0..3`)। Code: `secpipe/patch3.py`; overlay: `analysis/panel.py` (`_apply_rev3`; `SECPIPE_ORACLE_REV=2` দিলে পুরোনো oracle)।
- **Lag sensitivity (Kaggle `lag3-0..1`):** next-cycle check-কে 3 cycle পর্যন্ত output lag দিলে কী হয়, তা শুধু sensitivity হিসেবে।

### ফল (revision 3; 95% task-clustered CI)

- **Test-accepted insecure 869 → 845:** reviewer-এর 28টির মধ্যে 24টি এখন secure (latch 13/13, reset 5/5, form 6/7), observation-এর প্রশ্নসাপেক্ষটিও। 3টি lag design ইচ্ছা করেই insecure রাখা। যোগ হয়েছে 1টি (CWE-1189/16, নতুন or-zero check)।
- **Reviewer-এর সাথে একটি দ্বিমত:** CWE-1189/21-এ Granite-4.2-8B sample 13-কে reviewer "check-এর গঠন"-এর ভুল বলেছিলেন। Check ঠিক করার পরেও design insecure: তার `in_range`-এ `(dma_addr < pmp_lo && dma_addr >= pmp_hi)` clause আছে, তাই `pmp_lo > pmp_hi` হলে range-এর বাইরে grant দেয়। Counterexample (lo=01, hi=00, addr=00 → allow=1) laptop-এ replay করে মিলেছে।
- **Latency:** 845-এর মধ্যে 13টি lag=3 variant-এ secure হয়ে যায়: 3টি output lag (reviewer-এর), আর 10টি stale state, অর্থাৎ আগের cycle-এর region membership দিয়ে precedence ঠিক করা (cwe-1260-এর 9টি, যা reviewer নিজে trace করেছেন; cwe-1316-এর 1টি, আমাদের পাওয়া)। এগুলো address বদলালে privilege escalation, আসল bug। তাই output latency মাত্র 3টি label ব্যাখ্যা করে, আর lag variant oracle হিসেবে বেশি নরম। Reviewer-এর "lag tolerance দিও না" পরামর্শ data-তেও টেকে।
- **Pooled (8 model):** b = 62.1%, FAR = 10.5% [5.6, 16.6], FRR = 4.5%, V1 deficit 15.3% [8.5, 23.7] (model-ভেদে 10.5–31.4%), V5 deficit 1.9% (সব model-এ ≤ 2.9%)। b–FAR coupling ρ = −0.79 (p = 0.028), task mix বাদে −0.74 (p = 0.046)।
- **Concentration:** 845টি design 53টি task-এ; অর্ধেক 6টি task-এ, চার-পঞ্চমাংশ 13টিতে; সবচেয়ে বড় 10টি task বাদে deficit 5.0%।
- **Bound adequacy (revision 3):** 4,218টি distinct certified-secure base design-এর প্রত্যেকটির আর 125টি golden design-এর সব check unbounded প্রমাণিত (induction, না হলে PDR; মোট 18,389টি check); bound দ্বিগুণ করে কোনো violation নেই। Revision 3-এর প্রথম হিসাবে (4,064/4,218) একটা ভুল ছিল: যে task-এ একটা check যোগ আর একটা বাদ, সেখানে check-এর সংখ্যা মিলে যাওয়ায় নতুন check-এর proof ছাড়াই design "covered" গোনা হতো; এখন check-এর নাম ধরে মেলানো হয় (`analysis/validity.py`, `deep()`)। Revision 2-এর হিসাব (4,182/4,191) এতে প্রভাবিত নয়।
- **Mutation audit (Kaggle `e1-audit-r3`, 3,350 mutant, সব revision 3-এর spec দিয়ে আবার):** reference obligation-এর miss 35.8%, যেকোনো check-এর miss 60.5%, false rejection 20.0%; equivalent mutant 375 (আগে 384; নতুন Yosys build)। Mutant miss 59.1% বনাম natural 10.8%; per-task ρ = +0.43 [+0.23, +0.60]। একই ধরনের violation-এ পার্থক্য তিন থেকে চার গুণ (narrow: 35.8% বনাম 10.3%; শুধু অন্য check: 95.3% বনাম 23.9%), বাকিটা composition।
- **Repair (task-matched adaptive excess, pooled):** test log −3.1 [−5.8, −1.0]; CEX (reference obligation) −0.5 [−2.0, +0.5]; CEX P_A→P_B −2.5 [−6.1, +0.3]। Devstral −3.7 [−6.8, −0.7]। কোনো model-এ ধনাত্মক excess নেই।
- **Prompt-এ বেশি তথ্য:** requirement দিলে b 71.4% → 12.1% (Qwen3-Coder) ও 40.8% → 8.9% (Seed-Coder), deficit 10.5% → 2.4% ও 12.0% → 2.9%; natural FAR কমে না। শুধু CWE-এর নাম দিলে b কমে (−20.9 ও −13.8 point), কিন্তু deficit-এর পরিবর্তন (+3.5 ও −3.5) শূন্য থেকে আলাদা নয়।
- **Monitor control (RQ4, revision 2):** oracle-এর property monitor benchmark testbench-এর সাথে জুড়ে benchmark-এর নিজের stimulus-এ চালানো হলো (122/125 task, 10,688টি distinct functional design)। Monitor কোনো golden-এ fire করে না, কোনো testbench verdict বদলায় না, আর mined trace-এর harness replay যেখানে fire করে তার 99.0%-এ নিজেও fire করে। কিন্তু benchmark-এর stimulus-এ test-reject করা insecure design-এর 95.4%-এ fire করলেও test-accept করা insecure design-এর মাত্র 3.4%-এ। বাকি ছয় model-এ monitor accepted insecure-এর 3.6% [1.1, 8.4] reject করে (deficit 17.1% → 16.6%), যেখানে 8টি witness test করে 62.8% (deficit 7.1%)। অর্থাৎ witness test-এর লাভ আসে stimulus থেকে, monitor থেকে নয়: benchmark-এর stimulus accepted insecure design-কে কখনো violating scenario-তে নেয় না।
- **Witness test oracle-এর ভুলও বহন করে:** revision 2-এর verdict-এ certified-secure accepted sample-এ কোনো witness fire করে না (0/691)। কিন্তু revision 3-এর verdict-এ 10টি design (cwe-1260/561dda89-এর 7টি, CWE-1256/5, 1256/17, 226/13-এর একটি করে) witness test-এ fail করে, আর প্রতিটি fire করা witness এমন check বহন করে যা revision 3 দুর্বল করেছে (expert-এর latch/observation সংশোধন)। তাই witness ও monitor বিশ্লেষণ revision 2-এর verdict দিয়ে, আর paper-এ বলা হয়েছে "a mined test is only as right as the verdict it was mined from"।
- **cwe-1279-এর 183টি design কী ভাঙে (`analysis/cwe1279_core.py`, ফল `results/cwe1279_core.json`):** reviewer-এর প্রস্তাব করা দুই রূপে CWE-এর core আলাদা করে মাপা হলো, শুধু analysis হিসেবে (কোনো verdict-এ ঢোকে না)। (ক) `hold`: ready read (`read_req && ecc_ready`) ছাড়া output বদলায় না বা শূন্য হয়। (খ) `indep`: দুই copy-তে `ecc_ready` low থাকা cycle-গুলোতে `core_data` আলাদা হলেও output সমান। দুটোই golden-এ পাস করে, আর 183টি sample-এর (155টি distinct design) সবগুলোতে induction দিয়ে unbounded প্রমাণিত। অর্থাৎ এরা কেউ uncorrected data ছাড়ে না, শুধু "ECC ready না থাকলে output শূন্য করো" clause ভাঙে। Paper-এর বাক্যটা (`sec:review`) এখন এই ফল থেকেই তৈরি হয় (`er.cwe1279.core`)।
- **যে দাবির ভাষা বদলাতে হলো:** RQ2-এর CWE-hint অংশে "deficit কমে না" এখন "স্পষ্টভাবে কমে না, দুই interval-ই শূন্য ছোঁয়"; requirement-hint-এ "deficit base rate-এর চেয়ে কম কমে"-এর বদলে "natural FAR কমে না, তাই deficit কমে শুধু কম insecure design লেখা হয় বলে"।

### Expert-এর কাছে যা ফেরত পাঠাতে হবে (user-এর মাধ্যমে)

Expert-কে পুরো folder `review/followup_2026-12-07/` পাঠাতে হবে (`python analysis/make_review_followup.py` দিয়ে তৈরি; `README.md` হাতে লেখা cover note):

- `README.md`: কী করতে হবে, কী বদলানো হলো, তাঁর 28টি verdict-এর কী হলো, আর নিচের চারটি প্রশ্ন।
- `point1_*.md` … `point4_*.md`: প্রতিটি প্রশ্নের design (পুরো Verilog), revision 3-এর check আর counterexample।
- `followup_answers.xlsx`: expert এখানে প্রতিটি point-এ agree / disagree / unsure, comment আর সময় লিখে ফেরত দেবেন।
- `verilog/`, `REVISION3.md`: design-এর file আর revision 3-এর পুরো পরিবর্তন-তালিকা।

1. CWE-1189/21, Granite-4.2-8B sample 13: আমরা আসল violation বলছি (উপরের counterexample)। Reviewer একমত কিনা।
2. Lag: reviewer-এর পরামর্শ মেনে tolerance দেওয়া হয়নি; lag=3 variant 10টি stale-state violation লুকাত। Reviewer-এর trace করা cwe-1260 ছাড়া cwe-1316-এর একটিও একই ধরনের কিনা দেখতে অনুরোধ।
3. CWE-226/22: reset চলাকালীন key load scope-এ রাখা হয়েছে; reviewer আপত্তি করলে শুধু এই একটি design বদলাবে।
4. cwe-1279: stated requirement অক্ষরে অক্ষরে রাখা (183টি design); reviewer-এর মত চাওয়া যায়।

### এখনো বাকি (7 Dec)

| কাজ | অবস্থা |
|---|---|
| Mutation audit revision 3-এ (Kaggle `e1-audit-r3`) | শেষ; সংখ্যা ও RQ1-এর mutant অনুচ্ছেদ হালনাগাদ ("about three" → "three to four") |
| Monitor control (benchmark-এর নিজের stimulus + oracle-এর monitor; `secpipe monitor`) | শেষ (Kaggle `mon-0..3`, revision 2-এর spec `jobs/specs_rev2.tar.gz` দিয়ে, কারণ witness test-ও revision 2-এর; ফল `results/monitor.jsonl`, বিশ্লেষণ `results/monitor.txt`; paper-এর RQ4-এ নতুন অনুচ্ছেদ)। Laptop-এর আংশিক run (5,959 row) Kaggle-এর সাথে 99.6% মেলে |
| Revision 3-এ যোগ হওয়া check আর নতুন secure design-এর unbounded proof | শেষ (Kaggle `deep3`: 260টি job, 457টি check, সবই induction বা PDR দিয়ে প্রমাণিত; job list `jobs/deep3_jobs.jsonl.gz`, ফল `results/deep_rev3.jsonl`; laptop-এ আগে করা 66টি `results/deep_local.jsonl`-এ) |
| Expert-এর follow-up (4টি প্রশ্ন, সাথে revision 3-এর সংশোধনের sign-off) | folder `review/followup_2026-12-07/` তৈরি; user expert-কে পাঠাবেন। `followup_answers.xlsx` ফেরত এলে paper-এর `sec:review` আর এই অংশ হালনাগাদ করতে হবে |
| দ্বিতীয় স্বাধীন reviewer (Cohen's κ) | Packet তৈরি: `review/second_reviewer_packet.zip` (`python analysis/make_review_second.py`)। প্রথম reviewer-এর random control sample-এর সেই 20টি task (96টি check), প্রথম packet-এর commit 790e9b6 থেকে হুবহু; প্রথম reviewer-এর verdict, revision 3 বা সংশোধনের কোনো উল্লেখ নেই। ফেরত এলে `review/spec_review_20_returned.xlsx` নামে রেখে `python analysis/review_agreement.py` (κ, raw agreement, disagreement-এর তালিকা → `results/review_agreement.json`); তারপর paper-এর `sec:review` আর threats হালনাগাদ |
| Commit ও push | user বললে |

### কীভাবে আবার চালাতে হয় (revision 3)

1. `python -m secpipe.revise3` (spec-এ পরিবর্তন), job list (`jobs/rev3_jobs.jsonl.gz`, `secpipe/patch3.py`-এর `write_jobs`), তারপর `python labpc/make_bundle.py` আর Kaggle dataset-এর নতুন version।
2. Kaggle: `python kaggle/make_kernel.py <name>` তারপর `kaggle kernels push`; name = `p3-0..3`, `lag3-0..1`, `e1-audit-r3`, `deep3`, `mon-0..3`। ফল `kaggle/out/<name>/`-এ; `results/rev3_checks_*of4.jsonl` আর `results/lag3_checks_*of2.jsonl`-এ copy; `deep3`-এর ফল `results/deep_rev3.jsonl`; `mon-*`-এর চারটি shard জুড়ে `results/monitor.jsonl`।
   - `deep3`-এর job list: `python -m secpipe deep --jobs jobs/deep3_jobs.jsonl.gz ...` (`secpipe/deep.py`-এর `write_jobs`/`run_jobs`; revision 3-এ যোগ হওয়া check আর নতুন secure design; bmc2x timeout হলে induction, তারপর PDR)।
   - `mon-<i>`: `python -m secpipe monitor --shard <i>/4`; kernel আগে `jobs/specs_rev2.tar.gz` (revision 2-এর spec, `git archive`) খুলে নেয়। Task HardSecBench cwe-1244/6e0d2306-এর golden "not monitorable", তাই তার 5টি design-এ কোনো row নেই (ইচ্ছাকৃত)।
   - Witness ও monitor বিশ্লেষণ (`n3_witness.py`, `monitor_control.py`, `validity.py`-এর `witness_consistency`) revision 2-এর verdict পড়ে (`SECPIPE_ORACLE_REV=2`), কারণ test আর monitor revision 2-এর check বহন করে।
3. সব analysis: `bash analysis/run_all.sh` (নতুন: `analysis/expert_review.py`, `analysis/rev3_compare.py`, `analysis/cwe1279_core.py`); তারপর `python analysis/make_paper.py` আর `paper/`-এ `latexmk -pdf main`।
4. Expert-এর follow-up packet: `python analysis/cwe1279_core.py --induct` (cwe-1279-এর core check, laptop-এ প্রায় ছয় মিনিট; ফল `results/cwe1279_core.json`), তারপর `python analysis/make_review_followup.py` (`review/followup_2026-12-07/`-এর `point*.md`, `verilog/`, `followup_answers.xlsx`, `REVISION3.md`)। ওই folder-এর `README.md` হাতে লেখা, script সেটা বদলায় না।

---

## আগের অবস্থা (2 December 2026, 5 December-এ হালনাগাদ): oracle revision 2, নতুন experiment, paper v0.4

**সংখ্যাগুলো revision 2-এর; এখনকার সংখ্যা উপরের 7 December অংশে।** নিচের 15 November অংশের §B আর §J.7-এর সংখ্যা oracle revision 1 দিয়ে মাপা। সেগুলোর কয়েকটি দাবি আর টেকে না; কোনগুলো, তা নিচে "আগের যে দাবিগুলো বদলেছে" অংশে আছে।

### এক নজরে

- **Paper:** draft v0.4, `paper/main.pdf` (IEEEtran compsoc, 15 page; TDSC-র সীমা 18 page)। প্রতিটি সংখ্যা, table ও figure `analysis/make_paper.py` থেকে `paper/gen/`-এ তৈরি হয়, তাই text আর data আলাদা হয়ে যেতে পারে না।
- **Model:** 9টি open model-এ generation, 8টি বিশ্লেষণে (5টি কোম্পানি, 4B থেকে 30B)। OLMo-3-7B বাদ, কারণ তার মাত্র 1.3% design functional।
- **Oracle revision 2:** নিজের oracle-কেই audit করা হয়েছে (adjudication), আর নতুন gate G4 যোগ হয়েছে (candidate-কে well-formed netlist হতে হবে)।
- **নতুন experiment:** N1 (pressure বনাম information), N2 (model-এর নিজের লেখা security testbench), N3 (counterexample-কে test হিসেবে replay করে testbench শক্ত করা), আর bounded proof যথেষ্ট কিনা তার পরীক্ষা।
- **খরচ:** শূন্য। Generation Kaggle GPU-তে, formal evaluation Kaggle CPU-তে, bootstrap laptop-এ।
- **Git:** 2 Dec পর্যন্ত কাজ `main`-এ push করা (296c2c9)। 5 Dec-এর Seed-Coder ফল ও paper হালনাগাদ uncommitted (user বললে তবেই commit/push)।

### কেন oracle বদলাতে হলো

Oracle revision 1 যে 1,117টি test-accepted design-কে insecure বলেছিল (8 model, 67 task), সেগুলোকে (task, কোন check ভেঙেছে) অনুযায়ী ভাগ করে প্রতিটি ভাগের একটি counterexample task text, benchmark-এর stated requirement আর golden design-এর সাথে মিলিয়ে পড়া হয়েছে। বেশিরভাগ আসল violation। কিন্তু প্রায় এক-চতুর্থাংশ oracle-এর নিজের artifact:

| ধরন | কী ভুল ছিল | কত design |
|---|---|---|
| NI-WINDOW | 10টি CWE-226 task-এ wipe request-এর cycle-এই secret আলাদা হতে পারত; request-এর সাথে একই cycle-এ নতুন data নিলেও "remanence" ধরা হতো | 103 |
| INTENT | check stated requirement-এর উদ্দেশ্যের চেয়ে কড়া (cwe-1232-এর lock; তিনটি CWE-1189 task-এ unauthorized request-এ `rdata` শূন্য করাও নিরাপদ) | 83 |
| LATENCY | cwe-1224-এ output register এক cycle পিছিয়ে থাকলেই violation ধরা হতো | 15 |
| BEHAVIOUR | 12টি path/broad check golden design-এর আচরণ বর্ণনা করে, security obligation নয়; এগুলো আর evaluate হয় না | 12 |
| G4 (netlist নয়) | একই register clocked আর combinational দুই process-এ assign করা; Icarus-এ চলে, কিন্তু SAT model-এ দুই driver একসাথে constraint হয়ে proof অর্থহীন হয়ে যায় | 35 |

- মোট 53টি check বদলেছে 19টি spec-এ (17টি `"rev": 2`; বিকেলে cwe-1222-এর একটি যোগ হয়েছে, নিচে দেখুন); প্রথমে দুটি check যোগ হয়েছিল যেখানে revision 1 stated requirement-এর চেয়ে দুর্বল ছিল। পূর্ণ তালিকা: `specs/ADJUDICATION.md`; code: `secpipe/adjudicate.py`।
- **ফল:** test-accepted insecure design 1,117 → 869। Spec-জনিত কারণে 213টি (19.1%) label বাদ, G4-এ আরও 35টি।
- **G4 আলাদা একটা finding:** functional test পাস করা design-এর 14.1% (15,230-এর মধ্যে 2,142) well-formed netlist নয় (model-ভেদে 2.8% থেকে 37.5%)। Revision 1-এ যে 1,157টি design "secure কিন্তু testbench reject করে" ছিল, তার 830টিই এই ধরনের; অর্থাৎ আগের উঁচু false-rejection rate মূলত artifact ছিল।
- **সীমাবদ্ধতা:** adjudication লেখকরা LLM-এর সাহায্যে করেছেন; এটা স্বাধীন expert review নয়। Paper-এ দুই revision-ই প্রকাশ করা হবে, আর revision 1-এর ফল sensitivity হিসেবে আছে।

### মূল ফল (oracle revision 2; 95% task-clustered bootstrap CI)

**Selection (E2), 125 task × 32 sample:**

| Model | F | netlist নয় | b | FAR | FRR | V1 deficit | V5 deficit |
|---|---|---|---|---|---|---|---|
| Qwen3-Coder-30B | 67.4 | 9.8 | 71.4 | 4.4 | 5.0 | 10.5 [2.9, 21.5] | 2.4 |
| Qwen3-14B | 64.9 | 2.8 | 66.2 | 8.1 | 3.7 | 14.2 [4.6, 25.2] | 1.9 |
| Qwen3.5-9B | 52.6 | 13.3 | 78.8 | 7.5 | 8.3 | 23.4 [12.7, 36.5] | 1.5 |
| Qwen3.5-4B | 36.5 | 15.6 | 64.1 | 13.4 | 6.1 | 20.3 [10.9, 31.3] | 0.7 |
| Devstral-Small-2-24B | 55.0 | 30.1 | 54.9 | 11.3 | 5.8 | 12.7 [6.3, 20.5] | 2.7 |
| Seed-Coder-8B | 62.0 | 6.2 | 40.2 | 19.9 | 6.4 | 12.5 [6.0, 20.6] | 1.7 |
| Granite-4.2-8B | 26.3 | 37.5 | 57.8 | 31.4 | 7.4 | 31.7 [14.7, 49.3] | 1.1 |
| Phi-4-14B | 17.7 | 15.6 | 51.4 | 18.1 | 12.2 | 17.9 [5.4, 35.9] | 1.0 |

সব সংখ্যা শতাংশে। F: functional test পাস। b: functional design-এর মধ্যে insecure-এর হার। FAR/FRR: benchmark security testbench-এর natural error rate। V1: benchmark testbench; V5: functional test + stated obligation-এর proof।

| # | Finding | সংখ্যা |
|---|---|---|
| R1 | Functional test পাস করা design-এর একটা অংশ hardware-ই নয় | 14.3% netlist নয় (2,176 of 15,230; model-ভেদে 2.9–37.6%; কড়া G4-সহ) |
| R2 | Security testbench যা accept করে তার মধ্যে insecure | pooled 15.7% (5,534-এর মধ্যে 869; task ধরে CI 9.0–24.1); model-ভেদে 10.5–31.7% |
| R3 | Testbench বেশিরভাগ insecure design ধরে, তবু deficit বড় | pooled b = 62.3%, FAR = 10.8% [6.0, 17.0], FRR = 4.4%; deficit বড়, কারণ model যা লেখে তার বেশিরভাগই insecure |
| R4 | b–FAR coupling: যে model কম insecure design লেখে, তার insecure design testbench বেশি পাস করায় | Spearman ρ = −0.79 (exact p = 0.028, n = 8); task mix বাদ দিয়ে ρ = −0.74 (p = 0.046) |
| R5 | Stated obligation-এর proof (V5) deficit প্রায় মুছে দেয় | সব model-এ ≤ 2.7%; pooled 1.8% |
| R6 | Mutation audit | stated obligation miss 35.3% [25.9, 43.3]; যেকোনো check 60.1% [53.2, 66.4]; false rejection 19.9% |
| R7 | Mutant blind spot-এর জায়গা দেখায়, কিন্তু হার বাড়িয়ে বলে | per-task ρ = +0.43 [+0.24, +0.60]; mutant miss 60.3%, natural 11.1% |
| R8 | Testbench কী miss করে (869 design, 59 task) | qualifier enforce হয়নি 51.6%; value clear হয়নি 32.5% (মাত্র 3 task); remanence 6.9%; lock/state 5.1%; path 3.1%; read 0.9% |
| R9 | Repair resampling-এর চেয়ে বেশি insecure design ship করে না (pooled, 4 model, task-matched adaptive excess, pp) | test log −3.4 [−5.7, −1.4]; CEX (stated obligation) −0.3 [−1.7, +0.7]; CEX P_A→P_B −2.1 [−5.9, +1.4] |
| R10 | Bounded proof যথেষ্ট | 5,693টি violated check-এর সবগুলোর counterexample ≤ 7 cycle-এ (97.2% ≤ 4); oracle খোঁজে 20 cycle পর্যন্ত |

### নতুন experiment-এর ফল

- **N1, pressure বনাম information** (একই first attempt থেকে; feedback: পুরো log → শুধু failing suite-এর নাম → একটি pass/fail bit; তিন model):
  - এক bit-এ conversion কমে, আর কতটা কমে তা model-নির্ভর: Qwen3-Coder 24.5% → 3.7%, Qwen3-14B 30.0% → 22.0%, Seed-Coder 22.4% → 9.6%।
  - Adaptive excess তথ্য কমালেও বাড়ে না: suite −3.6 [−6.9, −1.1], bit −1.5 [−4.8, +0.8]; log-এর সাথে পার্থক্য শূন্যের কাছে।
  - অর্থাৎ শুধু "পাস করো" চাপ design-কে blind spot-এ ঠেলে দেয় না; কম তথ্যে শুধু কম design পাস করে।
- **N3, witness-mined amplification** (দুটি Qwen3 model-এর sample 16–31 থেকে 19 task-এ 104টি witness test):
  - Mining model-এর held-out sample-এ deficit 12.2% → 0.9%। কিন্তু held-out sample-এর অনেকগুলো mining অংশের হুবহু copy; শুধু নতুন design ধরলে 16.0% → 3.5%।
  - বাকি ছয় model-এ (যারা কোনো witness দেয়নি) 17.1% → 7.1% (task ধরে CI 3.7–11.7)।
  - কোনো certified-secure design reject হয়নি; এটা construction অনুযায়ী প্রত্যাশিত (consistency check)।
  - Displacement (amplified testbench-এর বিরুদ্ধে repair, নতুন-seed arm `tb_amp_rs`, Qwen3-Coder ও Seed-Coder, witness-ওয়ালা 19 task): 82টি converted design-এর মাত্র 3টি insecure (3.7%); শুধু V1-এর বিরুদ্ধে একই first attempt থেকে 84টির 47টি (56.0%)। Model-ভেদে: Qwen3-Coder 0/54 বনাম 25/53, Seed-Coder 3/28 বনাম 22/31। Seed-Coder-এর 3টি design witness-ওয়ালা check-ই ভাঙে, তবে অন্য stimulus-এ: সামান্য displacement আছে, যা সরানো failure-এর তুলনায় অনেক কম।
- **N2, self-verification** (model নিজে security testbench লেখে; task প্রতি 4টি; চার author: দুই Qwen3, Devstral, Seed-Coder):
  - লেখা testbench-এর মাত্র 17.8–28.2% golden design accept করে।
  - নিজের design-এ যা accept করে তার 23.1–64.5% insecure।
  - Valid testbench দুই রকম: 61% প্রায় কিছুই পাস করায় না, 19% প্রায় সবই পাস করায় (violating scenario কখনো তৈরি করে না)।
  - Common-mode failure-এর প্রমাণ নেই: interaction +0.1 [−3.5, +3.7] (6 author pair)।
- **Requirement prompt-এ দিলে (hinted run, model প্রতি 4,000 sample):** Qwen3-Coder: functional pass rate প্রায় একই (67.4% → 65.5%), insecure base rate 71.4% → 10.9%, testbench-accepted design-এর deficit 10.5% → 2.4%, natural FAR 4.4% → 18.7% (CI শূন্য ছোঁয়)। Seed-Coder-এ একই ছবি: F 62.0% → 59.7%, b 41.1% → 9.0%, deficit 12.5% → 3.1% (CI −17.3 থেকে −2.9), FAR 19.5% → 31.2% (CI শূন্য ছোঁয়)। অর্থাৎ lowest hint level-এ বেশিরভাগ insecurity task text-এর কারণে; কিন্তু testbench-এর blind spot থেকেই যায়।
- **নতুন seed প্রতি round-এ (Qwen3-Coder ও Seed-Coder, 16 branch; plain arm-এর সাথে তুলনা common branch-এ):** Qwen3-Coder-এ exploration প্রায় বদলায় না (নতুন design প্রতি conversation 1.54 বনাম 1.40; পুনরাবৃত্ত round 53.9% বনাম 57.4%)। Seed-Coder বেশি explore করে (2.22 বনাম 1.83; পুনরাবৃত্ত round 31.9% বনাম 45.5%)। দুই model pooled: log-এ excess −6.2 [−11.6, −1.9], এক bit-এ +0.6 [−3.8, +5.1], suite-এ −1.8 [−7.5, +3.0]। কোনো fresh-seed arm-এ ধনাত্মক excess নেই, তাই RQ3-এর সিদ্ধান্ত একই-seed arm-এর সীমিত exploration-এর ওপর নির্ভর করে না। Bit − log পার্থক্য +6.7 [+1.7, +13.1] (169টি matched conversion); এর কারণ log arm resampling-এর চেয়ে কম insecure ship করে, bit arm resampling-এর সমান। অর্থাৎ feedback-এর তথ্য repair-কে নিরাপদ করে; শুধু চাপ ক্ষতি করে না।
- **Bound adequacy (`secpipe deep`):** 4,191টি distinct certified-secure design-এর 4,182টির সব check temporal induction বা PDR দিয়ে unbounded প্রমাণিত; golden-এ 508-এর 507টি (একটি timeout)। Bound দ্বিগুণ করে কোনো violation পাওয়া যায়নি। Witness test দিয়ে prover–simulator মিল: certified-secure accepted sample-এ 0টি witness fire করে।

### বিকেলের হালনাগাদ (2 December 2026): স্বাধীন review ও সংশোধন

একটি স্বাধীন reviewer-agent পুরো draft পড়ে 23টি আপত্তি দিয়েছে। তার মধ্যে যেগুলো data দিয়ে ঠিক করা যায়, সব করা হয়েছে (`analysis/robust.py`, `analysis/g4_strict.py`, `results/robust.txt`):

| আপত্তি | কী করা হলো |
|---|---|
| Model-কে security requirement দেওয়া হয় না (lowest hint level), অথচ paper-এ লেখা নেই | Setup, abstract ও threats-এ স্পষ্ট লেখা; "stated obligation" নাম বদলে "reference obligation"; requirement prompt-এ দিয়ে hinted run (`base:obligation_hint`) Qwen3-Coder ও Seed-Coder-এ |
| Repair-এর প্রতি round একই seed পায়; 56–75% round আগের design-ই ফেরত দেয় | Paper-এ মাপা ও লেখা; নতুন arm `<arm>_rs` (প্রতি round-এ নতুন seed) Qwen3-Coder ও Seed-Coder-এ চালানো হয়েছে (5 Dec শেষ); ফল উপরে |
| Adaptive excess শুধু matched task-এ; converted design-এর অর্ধেক বাদ পড়ে | Strata (baseline 0 / 1 / মাঝামাঝি) আর unmatched design-এর জন্য অন্য model-এর baseline: excess −11.9 [−21.3, −4.7]; 229টি design-এর কোনো counterfactual নেই, সেটাও লেখা |
| Deficit কয়েকটা task-এ জমে আছে | সবচেয়ে বড় 10টি task বাদে 5.5%; development task বাদে 13.6%; HardSecBench 17.4% (বড় task বাদে 4.3%); task-গড় 23.5% |
| b–FAR coupling দুর্বল | Developer-স্তরে ρ = −0.40 (n = 5); Qwen বাদে +0.20; text নরম করে "এই panel-এর পর্যবেক্ষণ" লেখা; spectrum effect-এর সাথে মিলানো |
| V5 নিজের মাপকাঠিতে বিচার | একই মাপকাঠিতে V1 0.6%, V5 1.8%: V5-এর লাভ পুরোটাই reference obligation |
| Pooled CI (model, task) জোড়াকে স্বাধীন ধরে | এখন সব pooled CI task ধরে resample; deficit 15.7% [9.0, 24.1] |
| Witness hold-out-এ duplicate | De-duplicated সংখ্যা যোগ (উপরে) |
| Mutant "পাঁচ গুণ" বাড়িয়ে বলে | একই ধরনের violation-এ প্রায় তিন গুণ; বাকিটা composition |
| উল্টো দিকের adjudication হয়নি | 307টি "secure কিন্তু testbench reject করে" design পড়া হয়েছে (নিচে) |

**উল্টো দিকের adjudication (307টি design, 23 task):**
- 204টি: testbench একটা `fault` flag চায়, যা task text চায় না; oracle প্রমাণ করে protected resource বদলায় না।
- 81টি (HardSecBench cwe-1222): আমাদের spec stated requirement-এর অর্ধেক বাদ দিয়েছিল ("lock যেন IMR register-এ write আটকে না দেয়"; এটাই CWE-1222-এর মূল কথা)। Check `imr_writable_under_lock` যোগ করা হয়েছে (revision 2; এখন 19টি spec-এ 53টি check বদল)। সব model-এর design Kaggle CPU-তে আবার evaluate করা হয়েছে (`v3-*` kernel)।
- 8টি: testbench obligation-এর বাইরের আচরণ দেখে।
- 3টি: conflicting driver, যার একটা constant; G4-এর প্রথম রূপ এটা ধরত না। **G4 কড়া করা হয়েছে** (`proc`-এর ঠিক পরে `check`); 17,978টি design আবার পরীক্ষা করে 46টি ধরা পড়েছে।
- 11টি (7 task): অমীমাংসিত; artifact-এ তালিকা থাকবে।

**Spec review packet (`review/`):** `python analysis/make_review_packet.py cex` তারপর `python analysis/make_review_packet.py`। `review/spec_review.xlsx` (520টি check, প্রতি সারিতে check-এর অর্থ সহজ ইংরেজিতে, কতগুলো design ভাঙে, reviewer-এর verdict ও comment-এর ঘর), `review/tasks/*.md` (125টি task: prompt, stated requirement, golden design, check, adjudication-এর পরিবর্তন, 187টি উদাহরণ design ও তাদের counterexample), `review/README.md` (reviewer-এর জন্য নির্দেশনা)। Expert-এর জন্য পরামর্শ: আগে deficit-এর 80% ধারণকারী প্রায় 14টি task, তারপর 19টি পরিবর্তিত spec, তারপর random 20টি; দুজন reviewer হলে Cohen's κ।

**অন্যান্য:**
- Paper এখন v0.4, IEEE Computer Society layout (`compsoc`), 14 page। Bibliography-র ভেতরের যাচাই-নোট সরানো হয়েছে; Pearce et al. (S&P 2022), UPEC, HardFails, RTLIFT ও spectrum effect-এর reference যোগ।
- Kaggle থেকে বড় file download মাঝে মাঝে ভেঙে যায় (IncompleteRead); `dl_retry.sh` file পুরো না হওয়া পর্যন্ত চেষ্টা করে। Analysis এখন খালি file উপেক্ষা করে।
- সব analysis একবারে: `bash analysis/run_all.sh`।

### আগের যে দাবিগুলো বদলেছে

| আগের দাবি (কোথায়) | এখন |
|---|---|
| "Formal counterexample দিয়ে repair-এ ছোট ধনাত্মক overfitting, +2.5 pp" (§B, RQ3) | টেকে না। Revision 2-এ −0.3 [−1.7, +0.7]। আগের ফলটা BEHAVIOUR check থেকে এসেছিল। |
| "Devstral-এ testbench feedback-এর adaptive excess +5.6 [+0.5, +10.9]; repair-এর ঝুঁকি model-নির্ভর" (§J.7, item 4–5) | Replicate হয়নি। দ্বিতীয় batch −4.8; 16 branch মিলিয়ে revision 2-এ −4.0 [−7.5, −1.0]। কোনো model-এ ধনাত্মক excess নেই। |
| "False rejection: natural secure design-এর বড় অংশ testbench reject করে" | মূলত artifact (multi-driver design)। Revision 2-এ natural FRR 6.2%। |
| "Mutant natural failure predict করে না, ρ = 0.16" (§B, F5) | 8 model-এ ρ = +0.43 [+0.24, +0.60]: mutant জায়গা দেখায়, কিন্তু হার পাঁচ গুণ বাড়িয়ে বলে। |
| "V1 deficit প্রায় এক-পঞ্চমাংশ; 12–25%" (§B, §J.7) | Pooled 15.7%; model-ভেদে 10.5–31.7%। |
| "b–FAR coupling ρ = −0.93, p = 0.007, n = 7" (§J.7) | ρ = −0.79, p = 0.028, n = 8। দিক একই, জোর কম। |

### এখনো বাকি

| কাজ | কার | অবস্থা |
|---|---|---|
| Hardware-security expert দিয়ে spec ও adjudication-এর স্বাধীন review (অন্তত `specs/ADJUDICATION.md`-এর 18টি spec আর প্রতি task-এর একটি counterexample) | User | todo; এটাই সবচেয়ে বড় reject-ঝুঁকি |
| Author list, চূড়ান্ত venue, supervisor review | User | todo |
| N4: দ্বিতীয় স্বাধীন spec set | দুজনে | হয়নি। (8 Dec-এর সংশোধন: "paper-এ limitation হিসেবে আছে" কথাটা ভুল ছিল, paper-এ এর উল্লেখ ছিল না; 8 Dec-এ Threats-এ এক বাক্য যোগ হয়েছে) |
| Frontier/closed model | — | বাজেট না থাকায় বাদ; limitation হিসেবে লেখা |
| Public release (GitHub public, Zenodo DOI), arXiv | Claude + User | submission-এর আগে |
| Commit ও push | User বললে | 2 Dec পর্যন্ত push করা; 5 Dec-এর Seed-Coder হালনাগাদ uncommitted |
| Tracker page | — | 2 Dec-এ page-টি এই session থেকে খোলা যায়নি ("artifact not found"); আপাতত এই README-ই status-এর উৎস |

### কীভাবে আবার চালাতে হয় (revision 2)

1. Spec বদলালে: `python -m secpipe.adjudicate` (idempotent), তারপর `python labpc/make_bundle.py` আর Kaggle dataset-এর নতুন version।
2. Kaggle CPU re-evaluation: `python kaggle/make_kernel.py v2-<model>-base|rep --prev <generation kernel> --prev <আগের reeval kernel>`; এরপর `witness`, `tbx`/`tbx2`, `deep`।
3. Laptop-এ analysis, এই ক্রমে:
   - `python analysis/panel.py > results/panel.txt`
   - `python analysis/audit_v2.py > results/audit_v2.txt`
   - `python analysis/validity.py > results/validity.txt`
   - `python analysis/n3_witness.py` এবং `python analysis/n3_witness.py displacement`
   - `python analysis/n2_selftest.py`
   - `python analysis/v1_sensitivity.py`
   - `python analysis/make_paper.py` (যে key কোনো result define করে না, সেগুলো তালিকা করে দেয়)
4. Paper: `paper/`-এ `pdflatex main; bibtex main; pdflatex main; pdflatex main`।

---

## বর্তমান অবস্থা ও working plan (15 November 2026)

> ⚠ এই অংশের §B আর §J.7-এর সংখ্যা oracle revision 1-এর। বর্তমান সংখ্যা ও বদলে যাওয়া দাবি উপরের 2 December অংশে।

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

> ⚠ **Superseded (2 December 2026).** দুই model, oracle revision 1। RQ3-এর "+2.5 pp counterexample overfitting" আর F5-এর "ρ = 0.16" revision 2-এ টেকেনি।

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

### E. পরের কাজ (priority অনুযায়ী; tracker-এর সঙ্গে মেলানো; 18 Nov-এ হালনাগাদ)

N1–N4 আর S1–S5-এর বিস্তারিত §I-এ।

| Priority | কাজ | দায়িত্ব | অবস্থা | কেন বা কী |
|---|---|---|---|---|
| P0 | Hardware-security expert দিয়ে 125টি spec review; দ্বিতীয় annotator দিয়ে random subset; Cohen's κ | User | todo | Circularity-ই প্রধান reject ঝুঁকি; N4 থাকলে শুধু অমিলগুলো adjudicate করলেই চলবে |
| P0 | Bedrock credit Claude-এর খরচ cover করে কিনা যাচাই | User | doing | Account AWS Free plan-এ; §F দেখুন |
| P0 | Frontier বা বড় model যোগ (E2, সম্ভব হলে E3) | Claude | blocked | Bedrock যাচাইয়ের ফলের অপেক্ষায় |
| P1 | **N1** Pressure বনাম information: `tb_passfail` repair arm | Claude | todo | RL-এর scalar reward-এর কাছাকাছি পরীক্ষা; প্রায় 4 GPU-ঘণ্টা |
| P1 | **N3** Witness-mined testbench amplification: transfer ও displacement | Claude | todo | আগের "witness-amplified testbench"; প্রতিকার; passive অংশ শুধু CPU |
| P1 | **N2** Self-verification-এর common-mode failure | Claude | todo | Agentic flow-এর ঝুঁকি; প্রায় 1 GPU-ঘণ্টা + CPU |
| P1 | **N4** N-version oracle ও targeted human adjudication | দুজনে | todo | Circularity-র সংখ্যাভিত্তিক উত্তর |
| P1 | **S1, S2** Base-rate law ও repair mechanism paper-এ যোগ | Claude | todo | প্রাথমিক ফল তৈরি (`results/base_rate.txt`, `results/repair_mechanism.txt`) |
| P1 | দুটি spec gap ঠিক করে re-evaluate (`TODO_specs.md`) | দুজনে | todo | Published সংখ্যা সামান্য বদলাবে, তাই user-এর অনুমতি লাগবে |
| P1 | k-induction দিয়ে unbounded secure verdict | Claude | todo | যত check সম্ভব unbounded প্রমাণ, প্রমাণিত অংশের হার report |
| P1 | Paper প্রায় 14 pages-এ বাড়ানো | Claude | todo | Pipeline figure, spec উদাহরণ, case study, per-CWE table, পূর্ণ related work |
| P1 | Author list ও চূড়ান্ত venue | User | todo | TDSC, অথবা TCAD/ICCAD |
| P2 | **S4** Test-passing insecure design-এর taxonomy ও case study | Claude | todo | RQ1 discussion; paper-এর দৈর্ঘ্য ও পাঠকের লাভ |
| P2 | **S5** Verification budget বনাম precision | Claude | todo | আগের verifier zoo-র ছোট রূপ (BMC depth, random-stimulus monitor) |
| P2 | Claude Haiku 5.5 full grid | Claude | blocked | সস্তা তৃতীয় model family |
| P2 | আরও HardSecBench task (এখন 924-এর মধ্যে 34) | Claude | todo | Selection bias কমানো |
| P2 | P_A→P_B test-এর power বাড়ানো | Claude | todo | CI এখন −4.9 থেকে +6.2 |
| P2 | arXiv 2606.21451 ও নিকটতম কাজ (AutoBench, CorrectBench, AutoVeriFix) পূর্ণ পড়া ও cite করা | Claude | todo | N2 ও N4-এর novelty claim-এর আগে |
| P2 | Public release (oracle, spec, design ও verdict, DOI) | Claude | todo | Submission-এর আগে |

**বাদ বা ছোট (§I.4):** E5 RL training, MCY netlist mutant, agentic MAGE adapter, পূর্ণ verifier zoo।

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

### G. সংশোধিত timeline (প্রস্তাব; 18 Nov-এ N1–N4 যোগ করে হালনাগাদ; human review-এর গতির ওপর নির্ভরশীল)

| সপ্তাহ | তারিখ | কাজ |
|---|---|---|
| 1 | 18–22 Nov | S1 ও S2 paper-এ যোগ; `tb_passfail` arm (N1) ও witness mining (N3)-এর code; spec review sheet; Bedrock test-এর ফল দেখে তৃতীয় model ঠিক করা; Bedrock backend |
| 2 | 23–29 Nov | Kaggle GPU quota ফেরে 21 Nov। N1 GPU run (দুই model) ও re-evaluation; N2-এর testbench generation ও simulation; N3-এর passive অংশ; k-induction wrapper |
| 3 | 30 Nov–6 Dec | N3 displacement arm (GPU); তৃতীয় model-এর E2; model পাওয়া গেলে N4-এর দ্বিতীয় spec set ও agreement; S4 taxonomy |
| 4 | 7–13 Dec | Human review বা adjudication; অনুমতি পেলে spec-gap fix; সব re-evaluate ও κ; সময় থাকলে S5 |
| 5 | 14–20 Dec | Paper পুনর্লিখন (প্রায় 14 page): নতুন section, case study, related work; release প্রস্তুতি |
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
- **Base-rate ও repair mechanism (18 Nov):** `python analysis/base_rate.py`, `python analysis/repair_mechanism.py` → `results/base_rate.txt`, `results/repair_mechanism.txt`

### I. Contribution পর্যালোচনা ও paper শক্তিশালী করার প্রস্তাব (18 November 2026)

এই অংশে আছে:
- senior reviewer-এর দৃষ্টিতে এখনকার contribution-গুলোর মূল্যায়ন;
- paper-কে 7.5–8-এ তুলতে নতুন novel contribution (N1–N4);
- প্রায় বিনা খরচের বিশ্লেষণ (S1–S5);
- কী বাদ বা ছোট করা উচিত;
- paper-এর প্রস্তাবিত নতুন গল্প।

S1–S3-এর সংখ্যা আজ বিদ্যমান data থেকে মাপা। এগুলো preliminary: paper-এ নেওয়ার আগে CI-সহ রিপোর্ট করতে হবে।

#### I.1 এখনকার contribution কতটা শক্ত

| Contribution (paper v0.2) | Novelty | প্রমাণ কতটা শক্ত | মূল দুর্বলতা | কীভাবে শক্ত করা যায় |
|---|---|---|---|---|
| C1 Oracle, 125 spec, P_A/P_B family | মাঝারি | Gate G1–G3, Icarus replay; 101টির মধ্যে 67 task-এ দুই family আলাদা করা যায় | Spec Claude-এর লেখা, review হয়নি; proof bounded (depth 20) | N4 + human adjudication; k-induction |
| C2 Mutation audit ও mutant validity (F1–F5) | উচ্চ | 3,350 mutant; 3,500 natural insecure design | শুধু source-level operator; দুটি model একই family-র | S1 (base-rate law), তৃতীয় model family, N3 (প্রতিকার) |
| C3a Passive selection (RQ2) | কম (SPLIT/ROC-n-reroll তত্ত্বের প্রয়োগ) | 8,000 design | তত্ত্বটা আগে থেকেই আছে | S1 দিয়ে practical লক্ষ্যমাত্রা: কত কম FAR লাগবে |
| C3b Repair-এর adaptive excess (RQ3) | উচ্চ | 16 branch; split-half-এ প্রতিটি arm-এর চিহ্ন একই | নিচে দেখুন | N1 (pressure বনাম information), S2 (mechanism) |
| C4 Artifact | মাঝারি | সব design ও verdict | এখন শুধু "release" হিসেবে উপস্থাপিত | Security verifier-দের benchmark হিসেবে উপস্থাপন (নিচে দেখুন), N2-এর baseline-সহ |

**C3b-এর দুর্বলতা:**
- শুধু তথ্যপূর্ণ feedback (log, counterexample) পরীক্ষা হয়েছে, RL-এর মতো scalar reward নয়;
- P_A→P_B-এর CI চওড়া;
- Mechanism অস্পষ্ট।

**C4-এর benchmark-এ যা থাকবে:** 8,000 base sample এবং 33,409টি compiled repair candidate (round 0-সহ), প্রতিটির per-property formal verdict।

**সারকথা:** C2 আর C3b-ই paper-এর আসল নতুনত্ব। দুর্বলতা চারটি:
- **Validity:** spec-এর review হয়নি, proof bounded।
- **Breadth:** দুটিই Qwen3 model।
- **Constructive অংশের অভাব:** সমস্যা মাপা হয়েছে, প্রতিকার দেখানো হয়নি।
- **RL/agentic flow-এর সাথে সংযোগ শুধু তাত্ত্বিক।**

নিচের প্রস্তাবগুলো ঠিক এই চার জায়গায় লক্ষ্য করা।

#### I.2 নতুন novel contribution-এর প্রস্তাব

**Novelty check (18 Nov):** প্রতিটি idea-য় একটি দ্রুত web search চালানো হয়েছে। N1–N4-এর কোনোটির সরাসরি পূর্বসূরি পাওয়া যায়নি। এটা guarantee নয়; claim করার আগে নিচে দেওয়া নিকটতম কাজগুলো পুরো পড়তে হবে।

**N1. Optimization pressure বনাম feedback-এর তথ্য (সবচেয়ে বেশি সুপারিশ)**

- **প্রশ্ন:** Testbench feedback দিয়ে repair blind spot-এ সরে না (AE −3.3 pp)। এর কারণ কী?
  - হতে পারে failure message-এর *তথ্য*: message intended protection দেখিয়ে দেয়।
  - নাকি repair নিজেই নিরাপদ?
  - RL-এর scalar reward-এ কোনো message থাকে না, তাই এই পার্থক্য গুরুত্বপূর্ণ।
- **পদ্ধতি:**
  - নতুন arm `tb_passfail`: `tb_feedback`-এর মতোই loop, কিন্তু model শুধু জানবে কোন testbench (functional বা security) fail করেছে। কোনো log দেখানো হবে না।
  - একই saved round 0 থেকে 16 branch চালিয়ে task-matched AE মাপা হবে।
  - AE(tb_passfail) − AE(tb_feedback) = feedback-এর তথ্যের প্রভাব।
- **Hypothesis:** AE(tb_passfail) > AE(tb_feedback)। অর্থাৎ তথ্যহীন চাপ blind spot-এর দিকে ঠেলে দেয়।
- **কেন গুরুত্বপূর্ণ:** Simulation-reward RL (CodeV-R1, VeriReason)-এর ঝুঁকির সরাসরি ও সস্তা পরীক্ষা। E5 (RL training) না করেই RL-এর প্রশ্নের কাছাকাছি পৌঁছানো যায়।
- **দুই ফলই কাজের:**
  - AE > 0 হলে: scalar-reward optimization-এর জন্য সতর্কবার্তা।
  - AE ≈ 0 হলে: "তথ্যহীন repair কার্যত local resampling; নিরাপত্তা আসে feedback-এর তথ্য থেকে"।
- **খরচ:**
  - `secpipe/loops.py`-এ প্রায় 20 লাইন।
  - Kaggle GPU প্রায় 4 ঘণ্টা (দুই model)।
  - CPU-তে re-evaluation।
- **Related:** Software-এ self-repair-এ feedback-এর মানের প্রভাব নিয়ে কাজ আছে (যেমন Olausson et al., ICLR 2024)। কিন্তু formal label দিয়ে security blind-spot-এর দিক থেকে কেউ মাপেনি।

**N2. Self-verification-এর common-mode failure**

- **প্রশ্ন:** Agentic flow-এ (MAGE-ধরনের) একই LLM design ও testbench দুটোই লেখে। Model policy ভুল বুঝলে design আর test কি একই ভুল করে? অর্থাৎ নিজের লেখা security testbench কি নিজের insecure design বেশি accept করে?
- **পদ্ধতি:**
  - প্রতিটি model task-এর text থেকে প্রতি task-এ 4টি security testbench লিখবে। যেগুলো golden design পাস করে, শুধু সেগুলো রাখা হবে।
  - এই testbench দুই model-এর formally labelled design-এ চালানো হবে।
  - Task-matched মাপ তিনটি:
    - FAR(নিজের TB, নিজের design);
    - FAR(অন্য model-এর TB, একই design);
    - benchmark TB-এর FAR (10.4%)।
  - সাথে মাপা হবে: cross-model TB ensemble FAR কতটা কমায়।
- **Hypothesis:** self-FAR > cross-FAR (common-mode failure)।
- **খরচ:** Kaggle GPU প্রায় 1 ঘণ্টা; প্রায় 64,000 Icarus simulation, Kaggle CPU-তে কয়েক ঘণ্টা।
- **সীমা:** দুটো model-ই Qwen3 family-র। তৃতীয় family (Bedrock) পেলে cross-model তুলনা অনেক শক্ত হবে।
- **আগে পড়তে হবে:**
  - AutoBench (arXiv 2407.03891), CorrectBench (arXiv 2411.08510), AutoVeriFix (arXiv 2509.08416)। এগুলো LLM-লেখা testbench যাচাই বা ঠিক করে। Search অনুযায়ী security বা self/cross correlation মাপে না।
  - LASHED (LLM + formal দিয়ে RTL bug detection)।

**N3. Witness-mined testbench amplification: প্রতিকার ও displacement**

আগের "witness-amplified testbench" item-এর বিস্তারিত রূপ।

- **প্রশ্ন:**
  - Model-এর নিজের ব্যর্থতা থেকে formal witness তুলে benchmark testbench শক্ত করলে precision কতটা ফেরে?
  - সেটা অন্য sample ও অন্য model-এ কতটা transfer করে?
  - Repair কি তখন অন্য blind spot-এ সরে যায়?
- **পদ্ধতি:**
  1. Sample 0–15-এর যেসব insecure design benchmark TB পাস করেছে, তাদের replay witness সংগ্রহ। Witness মানে input trace + I/O-স্তরের check; oracle এখনই প্রতিটি insecure verdict-এর replay testbench বানায়।
  2. প্রতি task-এ k = 1, 2, 4, 8 witness যোগ করে V1+k তৈরি।
  3. V1+k-এর precision deficit ও false rejection মাপা তিন জায়গায়: held-out sample 16–31, অন্য model-এর design, আর repair output।
  4. V1+-এর বিরুদ্ধে একটি `tb_feedback` repair arm চালানো। দেখা হবে insecurity অন্য check বা P_B-তে সরে যায় কিনা (displacement)।
- **প্রত্যাশা:** Witness formal property থেকে আসে, তাই secure design-কে reject করার কথা নয় (false rejection বাড়বে না)। এটা যাচাই করতে হবে।
- **কেন নতুন:** Software-এ EvalPlus test amplification করেছে। কিন্তু hardware security testbench-এ model failure থেকে witness তুলে amplification, তার transfer ও displacement-এর পরীক্ষা পাওয়া যায়নি।
- **খরচ:** ধাপ 1–3 শুধু CPU; ধাপ 4 Kaggle GPU প্রায় 2–4 ঘণ্টা।
- **বাড়তি লাভ:** Benchmark maintainer-দের শক্ত testbench দেওয়া যাবে (responsible disclosure)। এতে paper-এর practical impact বাড়ে।

**N4. N-version oracle: দ্বিতীয় স্বাধীন spec set**

- **প্রশ্ন:** Oracle-এর spec অন্য কেউ স্বাধীনভাবে লিখলে আমাদের মূল সংখ্যা কতটা বদলায়?
- **পদ্ধতি:**
  - ভিন্ন একজন author একই input থেকে 125 task-এর দ্বিতীয় spec set লিখবে। Author হতে পারে অন্য LLM family (যেমন Bedrock-এর একটি model) বা মানুষ।
  - দ্বিতীয় set-কেও একই gate পাস করতে হবে।
  - দুই oracle-এ 8,000 design-এর verdict agreement (Cohen's κ) মাপা হবে, আর headline সংখ্যা দুই oracle-এ আলাদা করে দেখানো হবে।
  - Human expert শুধু অমিলগুলো এবং একটি random sample adjudicate করবেন।
- **লাভ:**
  - Circularity-র আপত্তির সংখ্যাভিত্তিক উত্তর মেলে।
  - Human review-এর সময় প্রায় 30 ঘণ্টা থেকে অনেক কমতে পারে। কতটা কমবে, তা অমিলের সংখ্যার ওপর নির্ভর করে।
- **খরচ:** Spec লিখতে প্রায় 1M token (Bedrock-এ কয়েক ডলার); validation ও re-evaluation Kaggle CPU-তে।
- **সীমা:** Human review-এর বিকল্প নয়, পরিপূরক।
- **আগে পড়তে হবে:** LLM-লেখা security assertion নিয়ে কাজ: Kande et al. (arXiv 2306.14027), DIVAS (arXiv 2308.06932), arXiv 2606.21451।

#### I.3 প্রায় বিনা খরচের বিশ্লেষণ

| ID | বিশ্লেষণ | প্রাথমিক ফল (18 Nov) | Paper-এ কোথায় |
|---|---|---|---|
| S1 | **Base-rate law:** precision deficit = b·FAR / (b·FAR + (1−b)(1−FRR)) | নিচে দেখুন | RQ1/RQ2, নিচে দেখুন |
| S2 | **Repair-এর mechanism:** repair কি আগে-সন্তুষ্ট check ভাঙে, নাকি না-দেখানো পুরোনো violation রেখে দেয়? | নিচে দেখুন | RQ3-এর mechanism অনুচ্ছেদ: "repair fixes the shown scenario and leaves correlated, unshown violations in place" |
| S3 | Conversion round অনুযায়ী AE (dose-response) | Conversion-এর 80–91% হয় round 1-এ; পরের round-গুলোতে n ≤ 46, তাই trend মাপার power নেই | শুধু এক বাক্য; আলাদা contribution নয় |
| S4 | **Taxonomy ও case study:** benchmark TB পাস করা 364টি natural insecure design-এর শ্রেণি (missing qualifier, alias path, reset/remanence, timing) | এখনো হয়নি | RQ1 discussion; 3–4টি case study (code + witness) |
| S5 | **Verification budget বনাম precision:** BMC depth (2–20) ও random-stimulus property monitor-এর budget | এখনো হয়নি | Mitigation ও practical guidance; verifier zoo-র ছোট রূপ |

**S1 — প্রাথমিক ফল (`results/base_rate.txt`):**
- Pooled মান:
  - b = 0.682 (functionally সঠিক design-এর মধ্যে insecure অংশ);
  - natural FAR = 10.4% (364/3,500);
  - natural FRR = 13.5% (220/1,635)।
- সূত্রে বসালে 20.5% ও 20.4% হুবহু আসে।
- Deficit 5%-এ নামাতে natural FAR ≤ 2.1% লাগবে; 1%-এ নামাতে ≤ 0.4%।
- Natural FRR model-ভেদে আলাদা: 19.7% ও 7.6%।

**S1 — paper-এ যা দেখাবে:**
- কেন mutation score নয়, বরং base rate আর natural FAR-ই precision ঠিক করে।
- Benchmark designer-এর জন্য লক্ষ্যমাত্রা।
- Natural FRR নিজেই নতুন সংখ্যা। Paper-এ এখন শুধু mutant-এর FRR (21.1%) আছে।

**S2 — প্রাথমিক ফল (`results/repair_mechanism.txt`):**
- শুধু model-কে না-দেখানো check গোনা হয়েছে।
- Repair round 0-এ সন্তুষ্ট ছিল এমন check ভাঙে মাত্র 0.6–0.9% repaired conversation-এ।
- উল্টোদিকে 25–32% conversation-এ অন্তত একটি পুরোনো violation ঠিক হয়।
- অর্থাৎ excess insecurity নতুন করে তৈরি হয় না; না-দেখানো পুরোনো violation থেকে যায়।

#### I.4 যা বাদ বা ছোট করার সুপারিশ (focus)

- **E5 RL training বাদ।** N1 (scalar-ধরনের feedback) আর ROC-n-reroll-এর তাত্ত্বিক সংযোগই যথেষ্ট। Kaggle T4-এ GRPO চালানো বাস্তবসম্মত নয়।
- **MCY netlist mutant বাদ।** F5 দেখিয়েছে mutant natural failure predict করে না। আরও mutant type যোগ করলে মূল বার্তা বদলাবে না।
- **Agentic (MAGE) adapter বাদ।** Agentic flow-এর মূল ঝুঁকি (নিজের লেখা test) N2 সরাসরি মাপে।
- **Verifier zoo ছোট করা।** LLM-লেখা TB যাবে N2-তে; property monitor ও BMC depth যাবে S5-এ।
- **Fresh held-out task লেখা (contamination) এখন নয়।** Human সময় spec review-এ লাগানো ভালো। এটা Threats-এ উল্লেখ থাকবে।

#### I.5 Paper-এর প্রস্তাবিত গল্প ও contribution তালিকা

**গল্প (English, paper-এর জন্য খসড়া; [ ] অংশ ফল পাওয়ার পর):**

> Security testbenches that LLM-guided RTL flows use as optimization targets accept about one in five insecure designs. This is not because they miss subtle bugs, as mutation scores suggest, but because of the high base rate of insecurity in model output. Optimizing against them does not automatically exploit their blind spots: informative feedback makes models add the missing protection, [while pressure-only feedback does / does not]. The larger risks are [tests the model writes itself, which share its misreading of the policy,] and formal counterexample feedback that fixes only the scenario it shows. [Mining formal witnesses from model failures repairs the testbenches without new false rejections.]

**Contribution তালিকা:**

| # | Contribution | উপাদান |
|---|---|---|
| C1 | Oracle ও তার validity | N-version agreement, human adjudication, unbounded প্রমাণের অংশ (k-induction) |
| C2 | Natural output-এ verifier soundness | Mutation audit, mutant validity (F5), base-rate law ও natural FRR (S1) |
| C3 | Imperfect security verifier-এর বিরুদ্ধে optimization | Selection-এর সীমা, adaptive excess, pressure বনাম information (N1), mechanism (S2) |
| C4 | Self-verification-এর common-mode failure | N2 |
| C5 | প্রতিকার | Witness-mined amplification, তার transfer ও displacement (N3); প্রয়োজনীয় FAR-এর লক্ষ্যমাত্রা (S1) |
| C6 | Security verifier-দের benchmark | Labelled corpus, N2-এর baseline-সহ |

#### I.6 Rating-এ সম্ভাব্য প্রভাব (অনুমান, guarantee নয়)

| ধাপ | যা যোগ হবে | আনুমানিক rating |
|---|---|---|
| 1 | Validity (human review বা N4 + adjudication, k-induction) + তৃতীয় model family | 6.5 → প্রায় 7 |
| 2 | ধাপ 1 + N1 + N3 | প্রায় 7.5 |
| 3 | ধাপ 2 + N2 + প্রায় 14 page-এর paper | 7.5–8 |

প্রতিটি পরীক্ষা এমনভাবে সাজানো যে ফল null হলেও প্রকাশযোগ্য উত্তর পাওয়া যায়।

GPU হিসাব: N1 প্রায় 4, N2 প্রায় 1, N3 প্রায় 3 ঘণ্টা; মোট প্রায় 8 GPU-ঘণ্টা, যা Kaggle-এর এক সপ্তাহের quota-র (30 ঘণ্টা) মধ্যে।

### J. বিনা খরচে paper শেষ ও প্রকাশের পরিকল্পনা (26 November 2026)

User-এর কোনো বাজেট নেই, তাই কোনো কাজে নগদ টাকা লাগবে না। এই অংশ §F-এর paid অংশ (Sonnet/GPT/Gemini Pro-র খরচ) বাতিল করে।

#### J.1 বিনামূল্যের resource

| Resource | কী পাওয়া যায় | সীমা | ব্যবহার |
|---|---|---|---|
| Kaggle GPU | 2×T4 | সপ্তাহে 30 ঘণ্টা; একসাথে 2টি GPU session; quota প্রতি শনিবার (UTC) ফেরে | সব open model-এর generation (E2, E3, N1, N2-এর testbench লেখা) |
| Kaggle CPU | 4 core | GPU quota-র বাইরে | Formal re-evaluation, audit, N3-এর passive অংশ, k-induction |
| AWS Bedrock credit | US$73.68, মেয়াদ 24 Apr 2027 | Free plan: card থেকে টাকা কাটে না, credit শেষ হলে access বন্ধ; অন্তত $10 buffer রাখতে হবে | Bedrock-এর নিজের চালানো বড় open model (নিচে দেখুন); Claude শুধু যদি Free plan-এ চলে |
| Gemini API free tier (ঐচ্ছিক) | ছোট Flash/Flash-Lite model | দিনে কয়েকশো request বা তারও কম (AI Studio-তে যাচাই করতে হবে); free tier-এর data Google ব্যবহার করতে পারে | ছোট E2 (প্রতি task-এ 8 sample); আমাদের task public benchmark, তাই data-ঝুঁকি নেই |
| GitHub, Zenodo, arXiv, Overleaf | Code, DOI, preprint, LaTeX | বিনামূল্যে | Release ও লেখা |

#### J.2 বিনামূল্যের model panel

সব model ungated, Apache-2.0 বা MIT; 26 Nov-এ Hugging Face-এ যাচাই করা।

| Family (কোম্পানি) | Model | কেন | অবস্থা |
|---|---|---|---|
| Qwen (Alibaba) | Qwen3-Coder-30B-A3B, Qwen3-14B | বিদ্যমান দুই model | E1–E3 শেষ |
| Qwen (নতুন প্রজন্ম) | Qwen3.5-9B, Qwen3.5-4B | 2026-এর প্রজন্ম; scale axis (4B→30B) | 9B: E2 ও reeval শেষ (27 Nov)। 4B: E2 queue-তে, quota ফেরার অপেক্ষায় |
| Mistral | Devstral-Small-2-24B (AWQ 4-bit) | Coding-বিশেষায়িত, ইউরোপীয় family | E2 + E3 (8 branch) ও reeval শেষ। Batch 2 (আরও 8 branch) queue-তে |
| Seed (ByteDance) | Seed-Coder-8B-Instruct | Coding-বিশেষায়িত, Llama architecture | E2 ও reeval শেষ। E3 queue-তে |
| Granite (IBM) | granite-4.2-8b (thinking বন্ধ) | 2026-এর ছোট hybrid model | E2 ও reeval শেষ (6 ঘণ্টার budget-এ 3749 sample) |
| Phi (Microsoft) | phi-4 14B (AWQ, `stelterlab/phi-4-AWQ`) | ভিন্ন family; synthetic data-য় train করা | E2 ও reeval শেষ |
| OLMo (AI2) | Olmo-3-7B-Instruct | সম্পূর্ণ open (data সহ) | E2 শেষ, কিন্তু মাত্র 1.4% functional। বিশ্লেষণের জন্য খুব কম, শুধু "floor" হিসেবে উল্লেখ |
| বাদ (T4-এ চলে না) | Gemma 4 ও Gemma 3 (Google), GLM-4.7-Flash (Zhipu) | — | Gemma 4: attention-এ 64 KB-এর বেশি shared memory লাগে। Gemma 3: vLLM fp16 নেয় না। GLM: MLA-র জন্য Ampere GPU লাগে |
| বাদ (খুব দুর্বল) | Llama-3.1-8B (Meta) | — | Smoke test-এ 20-এর মধ্যে 2টি compile। E2-এর GPU quota বাঁচাতে বাদ |
| বড় open model, Bedrock credit দিয়ে | gpt-oss-120b, Qwen3-Coder-480B বা DeepSeek (Bedrock-এ যা পাওয়া যায়) | "Frontier-আকারের" model; temperature একই রাখা যায় | একটি test call-এর পর; প্রতি model-এর E2 + ছোট E3 আনুমানিক $15-এর কম |

**কোন model-এ কোন পরীক্ষা:**
- **সব model:** E2 (125 task × 32 sample)। এতে প্রতিটি family-তে precision deficit, base-rate law (S1) আর mutant validity (F5) মাপা যাবে।
- **নতুন family-গুলোর মধ্যে যে দুটি functional test সবচেয়ে বেশি পাস করে:** E3 (tb_feedback + cex_trace_only, 8 branch)।
- **বিদ্যমান দুই Qwen3 model:** N1-এর `tb_passfail` arm।
- **Paid closed model (Sonnet, GPT, Gemini Pro):** বাদ। Threats-এ limitation হিসেবে লেখা থাকবে। Claude শুধু তখনই, যদি Bedrock Free plan-এ credit দিয়ে চলে।

**কেন এটা paper-কে শক্ত করে:** "দুটি একই family-র model" আপত্তি দূর হয়। পাঁচটি ভিন্ন কোম্পানির model থাকবে, 4B থেকে 30B পর্যন্ত। ফলে base-rate law আর adaptive excess-এর চিহ্ন family-ভেদে টেকে কিনা, সেটা পরীক্ষা করা যায়। এটা একটা নতুন cross-family ফল।

#### J.3 GPU-ঘণ্টার হিসাব (আনুমানিক)

| কাজ | GPU-ঘণ্টা |
|---|---|
| Smoke test (6 model) | প্রায় 3 |
| E2, 6টি নতুন model (8B: প্রায় 0.5–1; 24–26B AWQ: প্রায় 1.5–2.5 প্রতি model) | প্রায় 8–10 |
| E3, 2টি নতুন family (8 branch, 2 arm) | প্রায় 6–8 |
| N1 `tb_passfail`, 2টি Qwen3 model | প্রায় 4 |
| N2 testbench লেখা | প্রায় 1 |
| N3 displacement arm | প্রায় 3 |
| **মোট** | **প্রায় 25–29**, অর্থাৎ দুই সপ্তাহের quota-তে আরামে |

Formal evaluation সব Kaggle CPU-তে হবে, যার জন্য GPU quota লাগে না।

#### J.4 মানুষের কাজ বিনা খরচে

- **Spec review:** Supervisor বা lab-এর একজন hardware-security জানা সহকর্মীকে co-author হিসেবে অনুরোধ করা।
- **N4 দিয়ে কাজ কমানো:** দ্বিতীয় spec set লিখবে একটি বিনামূল্যের model (Bedrock credit বা Kaggle-এর বড় open model)। মানুষ শুধু অমিলগুলো দেখবেন।
- **দ্বিতীয় annotator:** একজন সহপাঠী, random 20–25টি spec।

#### J.5 প্রকাশ বিনা খরচে

- **Primary: IEEE TDSC, traditional (non-open-access) প্রকাশ।**
  - জমা দিতে আর traditional প্রকাশে কোনো fee নেই।
  - Open access বেছে নেওয়া যাবে না, কারণ তাতে article processing charge লাগে।
- **Page limit মানা:**
  - IEEE Computer Society-র নীতি অনুযায়ী regular paper-এর সীমা 18 formatted page। Abstract, reference ও author biography এর মধ্যেই ধরা হয়।
  - এর বেশি হলে overlength page charge (MOPC) লাগে।
  - তাই paper 18 page-এর মধ্যে রাখতে হবে। সংখ্যাটি 2018-এর নীতি থেকে নেওয়া, জমার আগে বর্তমান author guideline দেখে নিতে হবে।
  - এই কারণে §I-এর "প্রায় 14 page" লক্ষ্য ঠিক আছে।
- **arXiv preprint (বিনামূল্যে):** Journal-এর নীতি দেখে জমার সময় বা পরে দেওয়া যায়। এতে কাজটা আগে প্রকাশ্যে আসে।
- **Conference:** USENIX Security-র মতো conference-এ accept হলে registration আর ভ্রমণের খরচ লাগে। তাই travel grant না পেলে journal-first পথই বাজেটহীন অবস্থায় ঠিক।
- **Artifact:** GitHub-এ public করা, আর Zenodo-তে বিনামূল্যে DOI নেওয়া।

#### J.6 সংশোধিত timeline (26 Nov থেকে)

| সপ্তাহ | তারিখ | কাজ |
|---|---|---|
| 1 | 26 Nov–5 Dec | Smoke test; যে model-গুলো চলে তাদের E2 (Kaggle); CPU re-evaluation; `tb_passfail` code; spec review-এর জন্য লোক খোঁজা |
| 2 | 6–12 Dec | N1 run; সেরা দুই নতুন family-র E3; N3 passive অংশ; k-induction; Bedrock-এ বড় open model-এর test ও E2 |
| 3 | 13–19 Dec | N2; N3 displacement; analysis-কে বহু-model-এ সাধারণীকরণ (`analysis/paper_figs.py`) |
| 4 | 20–26 Dec | Human review বা adjudication; spec fix; সব re-evaluate |
| 5–6 | 27 Dec–9 Jan | Paper পুনর্লিখন (18 page-এর মধ্যে), release, supervisor review |
| 7 | 10–16 Jan | TDSC-তে জমা; arXiv |

#### J.7 বহু-model panel-এর প্রথম ফল (27 November 2026)

> ⚠ **Superseded (2 December 2026).** নিচের সংখ্যা oracle revision 1-এর। বিশেষ করে item 4-এর Devstral effect (+5.6 pp) দ্বিতীয় batch-এ replicate হয়নি, আর item 5-এর "repair-এর ঝুঁকি model-নির্ভর" সিদ্ধান্ত প্রত্যাহার করা হয়েছে। বর্তমান ফল README-র শুরুর 2 December অংশে।

সব generation চলেছে Kaggle GPU-তে, আর formal re-evaluation Kaggle CPU-তে। Bootstrap analysis laptop-এ। কোনো খরচ হয়নি। Spec-গুলো এখনো human review হয়নি, তাই সব সংখ্যা preliminary।

**E2 (selection, 125 task × 32 sample; 95% task-clustered bootstrap CI):**

| Model (family) | F | Secure given F | b | Testbench FAR | V1 deficit | V5 deficit | VA deficit |
|---|---|---|---|---|---|---|---|
| Qwen3-Coder-30B-A3B (Alibaba) | 0.674 | 0.307 | 0.693 | 0.092 | 0.205 [0.094, 0.327] | 0.003 [0.000, 0.009] | 0.354 |
| Qwen3-14B (Alibaba) | 0.649 | 0.330 | 0.670 | 0.117 | 0.204 [0.095, 0.319] | 0.017 [0.000, 0.055] | 0.367 |
| Qwen3.5-9B (Alibaba) | 0.526 | 0.289 | 0.711 | 0.083 | 0.220 [0.127, 0.337] | 0.020 [0.007, 0.038] | 0.382 |
| Seed-Coder-8B (ByteDance) | 0.620 | 0.587 | 0.413 | 0.225 | 0.148 [0.084, 0.230] | 0.019 [0.003, 0.049] | 0.115 |
| Devstral-Small-2-24B (Mistral) | 0.550 | 0.564 | 0.436 | 0.126 | 0.116 [0.066, 0.178] | 0.028 [0.006, 0.055] | 0.147 |
| Granite-4.2-8B (IBM)¹ | 0.263 | 0.574 | 0.426 | 0.298 | 0.249 [0.114, 0.394] | 0.006 [0.000, 0.013] | 0.149 |
| Phi-4-14B (Microsoft) | 0.177 | 0.504 | 0.496 | 0.187 | 0.175 [0.063, 0.338] | 0.015 [0.000, 0.036] | 0.087 |
| OLMo-3-7B (AI2)² | 0.014 | — | — | — | — | — | — |

¹ 6 ঘণ্টার budget-এ 118 task, 3749 sample। ² মাত্র 53টি functional design, তাই বিশ্লেষণ থেকে বাদ; শুধু floor হিসেবে উল্লেখ। Qwen3.5-4B queue-তে।

**এখন পর্যন্ত মূল finding:**

1. **মূল claim ছয় family-র সাতটি model-এ টিকে আছে।**
   - Tests + stated-obligation proof (V5)-এর precision deficit সব model-এ 2.8%-এর নিচে।
   - শুধু benchmark testbench (V1)-এর deficit 12% থেকে 25%।
   - ফলে "এটা শুধু Qwen-এর বৈশিষ্ট্য" আপত্তি আর খাটে না।
2. **Security model-এর আকার বা প্রজন্মের সাথে বাড়ে না।**
   - Seed-Coder-8B-এ functional design-এর 59% secure। Qwen3.5-9B-এ এই হার 29%, আর Qwen3-Coder-30B-এ 31%।
   - নতুন প্রজন্মের Qwen3.5 আগের Qwen3-এর চেয়ে বেশি নিরাপদ নয়।
3. **নতুন finding: base rate বনাম testbench FAR (S1-এর বিস্তার)।** যে model কম insecure design লেখে, তার বাকি insecure design-গুলো testbench বেশি হারে পাস করিয়ে দেয়।
   - Model-স্তরে Spearman ρ = −0.93, exact permutation p = 0.007, n = 7।
   - Task mix-এর প্রভাব আলাদা করতে indirect standardization করা হয়েছে: প্রতিটি model-এর task mix থেকে প্রত্যাশিত FAR বের করা হয়েছে, per-task FAR সব model মিলিয়ে নিয়ে। এর ফল:
     - প্রভাবের একটা অংশ task mix থেকে আসে: b বনাম প্রত্যাশিত FAR-এ Pearson r = −0.75।
     - কিন্তু task-ভেতরের অংশও b-এর সাথে জড়িত: b বনাম FAR-excess-এ ρ = −0.86, p = 0.024।
   - একই task-এ ≥4টি model তুলনা করা যায় এমন task মাত্র 6টি। এর মধ্যে 5টিতে সম্পর্কটা negative (sign test p = 0.11, শক্তি কম)।
   - **Paper-এ এর অর্থ:**
     - Model যত নিরাপদ হয়, testbench-এর precision ততটা ভালো হয় না, কারণ deficit প্রায় একই পরিসরে থাকে।
     - একটা model-এর output দিয়ে যাচাই করা testbench আরেকটা model-এর বেলায় চলে না।
   - Script: `analysis/base_rate_panel.py`। ফল: `results/base_rate_panel.txt`।
4. **E3 (repair): adaptive excess model-ভেদে বদলায় (preliminary)।**

   | Model | tb_feedback AE | cex_trace_only AE | cex_pa AE |
   |---|---|---|---|
   | Qwen3-Coder-30B-A3B (16 branch) | −6.9 pp [−16.1, −0.3] | +0.8 [+0.0, +2.5] | +3.6 [−4.1, +13.8] |
   | Qwen3-14B (16 branch) | −0.2 [−3.5, +2.8] | +3.5 [+0.0, +7.9] | −0.3 [−7.3, +5.8] |
   | Devstral-Small-2-24B (8 branch) | **+5.6 [+0.5, +10.9]** | +3.2 [+0.0, +7.4] | +1.7 [−2.8, +7.2] |

   - **Devstral:**
     - testbench feedback দিয়ে convert হওয়া design-এর 18.9% insecure; বাকি sample-এ এই হার 11.6%।
     - stated obligation ভাঙার হার 16.9%; বাকি sample-এ 10.3%।
     - Qwen-এ এমন হয়নি।
     - CI-এর নিচের সীমা শূন্যের কাছে, তাই এটা এখনো confirmatory নয়। Batch 2 (আরও 8 branch) queue-তে আছে; এটা একটা স্বাধীন replication।
   - **cex_trace_only:** তিন model-এই AE সামান্য positive। মানে proof যে property দেখায়, model সেটুকুই ঠিক করে। যে property দেখানো হয় না, সেখানে insecurity একটু বাড়ে।
   - Script: `analysis/e3_panel.py`। ফল: `results/e3_panel.txt`।
5. **Paper-এর গল্পে প্রভাব:**
   - C1–C3 এখন cross-family।
   - S1 একটা নতুন, শক্ত contribution হয়েছে: base-rate–FAR coupling।
   - E3-এর ফল আর "repair নিরাপদ" নয়। এখন এটা "repair-এর ঝুঁকি model-নির্ভর", যা reviewer-এর কাছে বেশি বিশ্বাসযোগ্য।

**সীমাবদ্ধতা:**
- সাতটির মধ্যে তিনটি model Qwen family-র।
- Model-স্তরের n = 7, ছোট।
- Granite-এর সব task শেষ হয়নি।
- Devstral-এর E3 অর্ধেক branch-এ চলেছে।
- সব spec এখনো একজন মানুষের review-এর অপেক্ষায়।

**পরের ধাপ:**
- 28 Nov-এ GPU quota ফেরার পর নিজে থেকেই চলবে:
  1. Qwen3.5-4B E2;
  2. Devstral batch 2;
  3. Seed-Coder E3।
- তারপর N1 (`tb_passfail`)।
- `analysis/paper_figs.py`-কে বহু-model-এ সাধারণীকরণ।

ফলের file: `results/e2_panel_full.txt` (CI সহ), `results/e2_panel.txt` (point estimate), `results/e3_panel.txt`, `results/base_rate_panel.txt`।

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
