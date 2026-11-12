#!/usr/bin/env bash
d=~/.cache/huggingface/hub/models--unsloth--Qwen3.8-27B-NVFP4
find "$d" -maxdepth 3 | head -30
du -sh "$d"
ls -la "$d"/blobs 2>/dev/null | head -20
ls /mnt/e/RTL/cache 2>/dev/null | head; ls /mnt/e/RTL/runs 2>/dev/null | head
