#!/usr/bin/env bash
# After chain3: run the two attribution ablations (obligation_cex, cex_trace_only) for all three models.
L=/mnt/e/RTL_SecAudit/results/lab.log
E=/mnt/e/RTL_SecAudit
say() { echo "[$(date '+%F %T')] chain4: $*" | tee -a "$L"; }
START=$(wc -l < "$L"); new() { tail -n +$((START + 1)) "$L"; }
say "waiting for chain3 to finish"
until new | grep -q "chain: CHAIN DONE"; do sleep 60; done
export VLLM_USE_FLASHINFER_SAMPLER=0 MAXLEN=32768 WORKERS=12 STRATEGIES=obligation_cex,cex_trace_only
P=/home/nasir/RTL_SecAudit/labpc/prompts/codev_r1_system.txt
SECPIPE_SYSTEM_PREFIX_FILE=$P SECPIPE_MAX_TOKENS=16384 bash $E/lab_v5.sh run /mnt/e/RTL/models/CodeV-R1-RL-Qwen-7B codev-r1-rl-7b 5 4
SECPIPE_SYSTEM_PREFIX_FILE=$P SECPIPE_MAX_TOKENS=16384 bash $E/lab_v5.sh run /mnt/e/RTL/models/CodeV-R1-Distill-Qwen-7B codev-r1-distill-7b 5 4
SECPIPE_MAX_TOKENS=8192 bash $E/lab_v5.sh run $E/models/Qwen2.5-Coder-7B-Instruct qwen2.5-coder-7b-instruct 5 4
say "CHAIN4 DONE"
