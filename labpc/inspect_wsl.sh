#!/usr/bin/env bash
# Read-only inventory of the lab WSL environment.
echo WSL_OK; uname -r; nproc; free -g | head -2; df -h /mnt/e | tail -1
echo "--- /mnt/e/RTL"; ls /mnt/e/RTL 2>&1 | head -40
echo "--- models"; ls -la /mnt/e/RTL/models 2>&1 | head -20
for d in /mnt/e/RTL/models/*/; do [ -d "$d" ] && echo "$d $(du -sh "$d" 2>/dev/null | cut -f1) $(ls "$d" | head -5 | tr '\n' ' ')"; done
echo "--- hf cache"; ls ~/.cache/huggingface/hub 2>&1 | head -20; echo "HF_HOME=${HF_HOME:-unset}"
echo "--- python envs"
for py in /mnt/e/RTL/.venv_vllm/bin/python /mnt/e/RTL/.venv/bin/python; do
  echo "== $py"
  [ -x "$py" ] || { echo missing; continue; }
  "$py" - <<'EOF' 2>&1 | tail -4
import sys
print("python", sys.version.split()[0])
try:
    import torch
    print("torch", torch.__version__, "cuda", torch.version.cuda, "avail", torch.cuda.is_available(),
          "cap", torch.cuda.get_device_capability() if torch.cuda.is_available() else None)
except Exception as e: print("torch ERR", e)
try:
    import vllm; print("vllm", vllm.__version__)
except Exception as e: print("vllm ERR", type(e).__name__, e)
EOF
done
echo "--- nvidia-smi in WSL"; nvidia-smi --query-gpu=name,memory.total,memory.used,driver_version --format=csv,noheader 2>&1
echo "--- net"
echo "hf=$(curl -s -o /dev/null -w '%{http_code}' https://huggingface.co/api/models/Qwen/Qwen2.5-Coder-14B-Instruct-AWQ)"
echo "github=$(curl -s -o /dev/null -w '%{http_code}' https://api.github.com)"
echo "pypi=$(curl -s -o /dev/null -w '%{http_code}' https://pypi.org/simple/vllm/)"
echo "--- tools"; which python3 unzip curl git gcc 2>&1; python3 --version
python3 -c "import venv, ensurepip; print('venv+ensurepip ok')" 2>&1
echo "--- running user processes"; ps -u nasir -o pid,etime,cmd --sort=-etime 2>/dev/null | grep -v "ps -u" | head -15
