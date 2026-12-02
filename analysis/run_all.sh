#!/bin/bash
# Re-run every analysis in dependency order and regenerate the paper's numbers, tables and figures.
cd "$(dirname "$0")/.." && export PYTHONIOENCODING=utf-8
set -e
python analysis/panel.py > results/panel.txt
python analysis/robust.py > results/robust.txt
python analysis/audit_v2.py > results/audit_v2.txt
python analysis/validity.py > results/validity.txt
python analysis/n3_witness.py > results/n3_witness.txt
[ -f kaggle/out/rs-q3coder30/results/gen_qwen3-coder-30b-a3b_repair.jsonl ] && python analysis/n3_witness.py displacement > results/n3_displacement.txt || true
python analysis/n2_selftest.py > results/n2_selftest.txt
python analysis/v1_sensitivity.py > results/v1_sensitivity.txt
python analysis/make_paper.py
