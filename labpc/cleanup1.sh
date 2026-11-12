#!/usr/bin/env bash
rm -rf "/mnt/e/RTL_SecAudit/models/Qwen2.5-Coder-32B-Instruct-AWQ"$'\r'
rm -rf /mnt/e/RTL_SecAudit/jobs/setup /mnt/e/RTL_SecAudit/jobs/dl_qwen32b
: > /mnt/e/RTL_SecAudit/results/lab.log
ls -la /mnt/e/RTL_SecAudit/models /mnt/e/RTL_SecAudit/jobs 2>&1 | cat -A
