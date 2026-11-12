#!/usr/bin/env bash
U=https://huggingface.co/Qwen/Qwen2.5-Coder-32B-Instruct-AWQ/resolve/main/model-00005-of-00005.safetensors
echo "single-connection MB/s: $(curl -sL -r 0-49999999 -o /dev/null -w "%{speed_download}" --max-time 60 "$U" | awk "{printf \"%.2f\", \$1/1e6}")"
/mnt/e/RTL/.venv_vllm/bin/python -c "import huggingface_hub as h; print(\"hub\", h.__version__)"; /mnt/e/RTL/.venv_vllm/bin/python -c "import hf_xet; print(\"hf_xet ok\")" 2>&1 | tail -1; /mnt/e/RTL/.venv_vllm/bin/python -c "import hf_transfer; print(\"hf_transfer ok\")" 2>&1 | tail -1
ls -la /mnt/e/RTL_SecAudit/models/Qwen2.5-Coder-32B-Instruct-AWQ/ /mnt/e/RTL_SecAudit/models/Qwen2.5-Coder-32B-Instruct-AWQ/.cache/huggingface/download 2>/dev/null | tail -15
