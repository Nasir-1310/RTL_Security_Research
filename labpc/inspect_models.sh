#!/usr/bin/env bash
# Read-only: check local model snapshots (completeness, architecture, quantization, chat template).
for snap in ~/.cache/huggingface/hub/models--unsloth--Qwen3.8-27B-NVFP4/snapshots/*/ /mnt/e/RTL/models/CodeV-R1-RL-Qwen-7B/ /mnt/e/RTL/models/CodeV-R1-Distill-Qwen-7B/; do
  echo "=== $snap"
  ls -la "$snap" | head -30
  du -shL "$snap" 2>/dev/null
  /mnt/e/RTL/.venv_vllm/bin/python - "$snap" <<'EOF'
import json, sys, os, glob
p = sys.argv[1]
try:
    c = json.load(open(os.path.join(p, "config.json")))
    print("arch", c.get("architectures"), "model_type", c.get("model_type"), "layers", c.get("num_hidden_layers"),
          "kv_heads", c.get("num_key_value_heads"), "head_dim", c.get("head_dim"), "max_pos", c.get("max_position_embeddings"))
    print("quant", json.dumps(c.get("quantization_config", {}))[:300])
    tc = c.get("text_config")
    if tc: print("text_config layers", tc.get("num_hidden_layers"), "kv", tc.get("num_key_value_heads"), "max_pos", tc.get("max_position_embeddings"))
except Exception as e: print("config ERR", e)
st = glob.glob(os.path.join(p, "*.safetensors"))
print("safetensors shards", len(st), "GB", round(sum(os.path.getsize(f) for f in st)/1e9, 2))
idx = os.path.join(p, "model.safetensors.index.json")
if os.path.exists(idx):
    need = set(json.load(open(idx))["weight_map"].values())
    have = {os.path.basename(f) for f in st}
    print("index shards", len(need), "missing", sorted(need - have)[:5])
tk = os.path.join(p, "tokenizer_config.json")
if os.path.exists(tk):
    t = json.load(open(tk)); tpl = t.get("chat_template") or ""
    print("chat_template len", len(tpl), "enable_thinking" in tpl, "<think>" in tpl)
ct = os.path.join(p, "chat_template.jinja")
if os.path.exists(ct):
    s = open(ct).read(); print("chat_template.jinja len", len(s), "enable_thinking" in s, "<think>" in s)
gen = os.path.join(p, "generation_config.json")
if os.path.exists(gen): print("generation_config", open(gen).read()[:300].replace("\n", " "))
EOF
  [ -f "$snap/README.md" ] && head -c 1500 "$snap/README.md" | tr '\n' ' ' && echo
done
