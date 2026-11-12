#!/usr/bin/env bash
nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader
nvidia-smi --query-compute-apps=pid,used_memory,name --format=csv,noheader
ps -eo pid,etime,pcpu,args --sort=-pcpu | grep -E "vllm|secpipe" | grep -v grep | cut -c1-150 | head -6
