#!/bin/bash
# Re-run every analysis in dependency order and regenerate the paper's numbers, tables and figures.
# Verdict overlays that analysis/panel.load applies are computed beforehand (CPU, minutes; append-only and resumable):
#   python -m secpipe patch3 --files jobs/replayfix_jobs.jsonl.gz --out results/replayfix_checks.jsonl
#   python -m secpipe patch3 --files jobs/lag3_replayfix_jobs.jsonl.gz --out results/lag3_checks_replayfix.jsonl
#   python analysis/unconfirmed.py --jobs && python -m secpipe second_cex --files jobs/second_cex_jobs.jsonl.gz --out results/second_cex_checks.jsonl
#   python -m secpipe patch3 --files jobs/rev3_second_jobs.jsonl.gz --out results/rev3_checks_second.jsonl      (second review)
#   python -m secpipe patch3 --files jobs/rev3_cwe1209_jobs.jsonl.gz --out results/rev3_checks_cwe1209.jsonl    (cwe-1209)
#   python analysis/lock_entry_jobs.py && python -m secpipe patch3 --files jobs/rev3_cwe1231_jobs.jsonl.gz --out results/rev3_checks_cwe1231.jsonl
#                                                                     (LOCK-ENTRY, after the review of the second set)
#   python analysis/wipe_busy_jobs.py && python -m secpipe patch3 --files jobs/rev3_cwe226_2_jobs.jsonl.gz --out results/rev3_checks_cwe226_2.jsonl
#                                                                     (WIPE-BUSY, after all 125 tasks of the second set)
# the second specification set (N4; its own Kaggle runs, see n4/evaluate.py), after any change of the above:
#   python n4/agreement.py --specs n4/pilot/specs,n4/rest/specs --checks "results/n4_pilot_checks*.jsonl,results/n4_rest1_checks*.jsonl,results/n4_rest2_checks*.jsonl" --tag n4_all
#   (the same with --ours v1), then python n4/disagreements.py diag && python n4/disagreements.py
# and the unbounded proofs of the checks replaced or added after the Kaggle deep runs (read by analysis/validity.py):
#   python analysis/deep_gaps.py && python -m secpipe deep --jobs jobs/deep_second_jobs.jsonl.gz --out results/deep_second.jsonl
cd "$(dirname "$0")/.." && export PYTHONIOENCODING=utf-8
set -e
python analysis/expert_review.py > results/expert_review.txt
[ -f review/spec_review_20_returned.xlsx ] && python analysis/review_agreement.py > results/review_agreement.txt || true
python analysis/panel.py > results/panel.txt
# formal (local Yosys, about a minute): how the cwe-1209 designs that the old checks rejected compute throttle;
# delete results/cwe1209_classes.json to run it again
[ -f results/cwe1209_classes.json ] || python analysis/cwe1209_classes.py --induct > results/cwe1209_classes.txt
python analysis/rev3_compare.py > results/rev3_compare.txt
python analysis/robust.py > results/robust.txt
python analysis/audit_v2.py > results/audit_v2.txt
python analysis/validity.py > results/validity.txt
python analysis/n3_witness.py > results/n3_witness.txt
[ -f kaggle/out/rs-q3coder30/results/gen_qwen3-coder-30b-a3b_repair.jsonl ] && python analysis/n3_witness.py displacement > results/n3_displacement.txt || true
python analysis/n2_selftest.py > results/n2_selftest.txt
python analysis/v1_sensitivity.py > results/v1_sensitivity.txt
python analysis/rq3_power.py > results/rq3_power.txt
[ -f results/monitor.jsonl ] && python analysis/monitor_control.py > results/monitor.txt || true
python analysis/recheck.py > results/recheck.txt
python analysis/unconfirmed.py > results/unconfirmed.txt
# formal (local Yosys, about six minutes): the core of CWE-1279 on the designs that violate its stated requirement;
# delete results/cwe1279_core.json to run it again
[ -f results/cwe1279_core.json ] || python analysis/cwe1279_core.py --induct > results/cwe1279_core.txt
python analysis/make_paper.py
