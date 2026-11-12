#!/usr/bin/env bash
# Chained GPU stages (runs unattended on the lab PC).
L=/mnt/e/RTL_SecAudit/results/lab.log
E=/mnt/e/RTL_SecAudit
say() { echo "[$(date '+%F %T')] chain: $*" | tee -a "$L"; }
ALL7=vanilla,cwe_hint,obligation_hint,tb_feedback,cex_feedback,obligation_cex,cex_trace_only

START=$(wc -l < "$L")   # only look at log lines written after this point
new() { tail -n +$((START + 1)) "$L"; }
say "waiting for CodeV-R1-RL run to finish"
until new | grep -q -E "RUN DONE codev-r1-rl-7b|FATAL"; do sleep 60; done
new | grep -q "RUN DONE codev-r1-rl-7b" || { say "CodeV-RL run did not finish cleanly; stopping chain"; exit 1; }

bash $E/update.sh $E/bundle_v3.zip
export VLLM_USE_FLASHINFER_SAMPLER=0 MAXLEN=32768 WORKERS=12

# 1) CodeV-R1-Distill (SFT on reasoning traces; same base as CodeV-R1-RL and Qwen2.5-Coder-7B-Instruct)
SECPIPE_SYSTEM_PREFIX_FILE=/home/nasir/RTL_SecAudit/labpc/prompts/codev_r1_system.txt SECPIPE_MAX_TOKENS=16384 \
  STRATEGIES=$ALL7 bash $E/lab_v4.sh run /mnt/e/RTL/models/CodeV-R1-Distill-Qwen-7B codev-r1-distill-7b 5 4

# 2) the two attribution ablations on CodeV-R1-RL (appends to the existing results file)
SECPIPE_SYSTEM_PREFIX_FILE=/home/nasir/RTL_SecAudit/labpc/prompts/codev_r1_system.txt SECPIPE_MAX_TOKENS=16384 \
  STRATEGIES=obligation_cex,cex_trace_only bash $E/lab_v4.sh run /mnt/e/RTL/models/CodeV-R1-RL-Qwen-7B codev-r1-rl-7b 5 4

# 3) base model (no model-specific system prompt), if its download completes within 3 hours
for i in $(seq 1 180); do
  grep -q "DOWNLOAD DONE Qwen/Qwen2.5-Coder-7B-Instruct" "$L" && break
  sleep 60
done
if grep -q "DOWNLOAD DONE Qwen/Qwen2.5-Coder-7B-Instruct" "$L"; then
  SECPIPE_MAX_TOKENS=8192 STRATEGIES=$ALL7 bash $E/lab_v4.sh run $E/models/Qwen2.5-Coder-7B-Instruct qwen2.5-coder-7b-instruct 5 4
else
  say "Qwen2.5-Coder-7B-Instruct download not complete after waiting; base-model arm skipped"
fi
say "CHAIN DONE"
