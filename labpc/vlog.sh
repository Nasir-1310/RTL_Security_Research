#!/usr/bin/env bash
L=/home/nasir/RTL_SecAudit/results/vllm_codev-r1-rl-7b.log
wc -l $L
grep -n -i -E "error|exception|memory|Traceback" $L | head -40
echo ----
grep -n -B2 -A12 "EngineCore" $L | grep -v "^--$" | head -80
