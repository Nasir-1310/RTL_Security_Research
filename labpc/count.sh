#!/usr/bin/env bash
cd ~/RTL_SecAudit/results
for f in gen_*.jsonl; do echo "$f $(wc -l < "$f")"; done
tail -2 gen_codev-r1-rl-7b.progress.log
