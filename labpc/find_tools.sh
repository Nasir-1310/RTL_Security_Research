#!/usr/bin/env bash
pkill -f Qwen2.5-Coder-32B-Instruct-AWQ; echo killed_dl
for b in iverilog vvp yosys verilator sby; do echo "$b: $(command -v $b)"; done
ls /home/nasir/miniforge3/envs 2>/dev/null; for e in /home/nasir/miniforge3/envs/*/bin /home/nasir/miniforge3/bin /mnt/e/RTL/tools/*/bin /mnt/e/RTL/tools/*; do [ -x "$e/iverilog" ] && echo "iverilog in $e"; [ -x "$e/yosys" ] && echo "yosys in $e"; done
ls /mnt/e/RTL/tools 2>/dev/null
find /mnt/e/RTL/tools /home/nasir -maxdepth 4 -name iverilog -type f 2>/dev/null | head
ls /home/nasir/.cache/huggingface/hub 2>/dev/null
