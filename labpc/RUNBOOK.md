# Lab-PC runbook (GPU part of the pipeline)

Only **LLM generation** needs the GPU. The oracle (Yosys + Icarus) and every other stage run on CPU.
Run the model server and the pipeline on the lab PC, or run the pipeline anywhere that can reach the
server's URL.

## 1. Copy the project

Copy the whole `D:\RTL_Security_Research` folder (it contains `secpipe/`, `specs/`, `external/SecRTL-Gen`,
`external/HardSecBench` and `pilot/`). Linux is recommended; the paths inside the code are relative.

## 2. Tools (CPU side)

Install a current open-source EDA toolchain. Native Yosys is much faster than the pip/WASM build, and a
current Icarus avoids the old-snapshot parsing limits we hit on Windows:

```bash
# OSS CAD Suite (Yosys, Icarus, SymbiYosys, solvers): https://github.com/YosysHQ/oss-cad-suite-build/releases
tar xzf oss-cad-suite-linux-x64-*.tgz && source oss-cad-suite/environment
export SECPIPE_YOSYS=yosys          # use native yosys instead of yowasp-yosys
python -m venv .venv && source .venv/bin/activate
pip install -r labpc/requirements.txt
python -m secpipe validate          # every oracle must print OK (HSB-1431 prints G1=False: its golden fails its own TB)
```

## 3. Serve a model (GPU side)

Any OpenAI-compatible server works. Suggested models (pick by GPU memory; verify exact repository names
on Hugging Face before downloading):

| GPU memory | model (example) | command |
|---|---|---|
| 1 x 24 GB | Qwen2.5-Coder-7B-Instruct, or a 14B AWQ build | `vllm serve Qwen/Qwen2.5-Coder-7B-Instruct --max-model-len 16384 --port 8000` |
| 1 x 48 GB | Qwen2.5-Coder-32B-Instruct-AWQ | `vllm serve Qwen/Qwen2.5-Coder-32B-Instruct-AWQ --max-model-len 16384 --port 8000 --gpu-memory-utilization 0.92` |
| 2 x 80 GB | Qwen2.5-Coder-32B-Instruct (bf16) | `vllm serve Qwen/Qwen2.5-Coder-32B-Instruct --tensor-parallel-size 2 --max-model-len 32768 --port 8000` |

The RTL-specialised models evaluated by HardSecBench (RTLCoder, CodeV-R1) are also useful because they let
you contrast general and HDL-tuned models. Serve them the same way if their weights are available.

Ollama alternative: `ollama pull qwen2.5-coder:32b` then use `--base-url http://localhost:11434/v1`.

Keep the server bound to `localhost` or behind the lab firewall; vLLM has no authentication by default.

## 4. Run the experiment

```bash
export SECPIPE_BASE_URL=http://localhost:8000/v1
export SECPIPE_API_KEY=EMPTY
export SECPIPE_MODEL=Qwen/Qwen2.5-Coder-32B-Instruct-AWQ

# quick check (2 tasks, 1 sample)
python -m secpipe generate --out results/gen_smoke.jsonl --strategies vanilla,cex_feedback --samples 1 \
       --tasks "SecRTL-Gen/CWE-226/1,SecRTL-Gen/CWE-1189/21"

# main run: 33 tasks x 5 strategies x 5 samples = 825 conversations (feedback loops up to 5 turns)
python -m secpipe generate --out results/gen_qwen32b.jsonl --samples 5 --rounds 4 --workers 6
python -m secpipe report results/gen_qwen32b.jsonl > results/report_qwen32b.json
```

`generate` is resumable: re-running the same command skips finished conversations. Set `--workers` to about
the number of CPU cores. The formal evaluation of each candidate takes 1–10 s and runs in parallel with
the LLM calls.

## 5. What to send back

Send the `results/gen_*.jsonl` and `results/report_*.json` files. Every candidate RTL, every verdict, and every
counterexample trace is inside the JSONL, so the analysis can be redone without the GPU.
