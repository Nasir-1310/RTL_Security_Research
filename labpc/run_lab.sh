#!/usr/bin/env bash
# One-command lab run (inside WSL Ubuntu on the lab PC, or any Linux box with an NVIDIA GPU).
#
#   cd /mnt/e/RTL_SecAudit && bash labpc/run_lab.sh
#
# What it does (all inside this folder; it never touches other directories):
#   1. unpacks HardSecBench data, creates .venv, installs Python deps
#   2. installs OSS CAD Suite (native yosys + current iverilog) into ./tools  (no sudo)
#   3. validates every oracle and runs the pipeline tests (stops if anything fails)
#   4. starts a local vLLM server on 127.0.0.1:8000 with a model sized to the GPU
#   5. runs the generation grid (5 strategies x SAMPLES samples x 33 tasks) and writes the report
#   6. optionally repeats step 4-5 for a second (RTL-specialised) model given in MODEL2
# Resumable: re-running skips finished steps / finished conversations.
#
# Environment overrides:
#   MODEL=<hf repo or local path>   first model   (default: chosen from GPU memory)
#   MODEL2=<hf repo or local path>  optional second model (e.g. a local CodeV-R1 / RTLCoder checkpoint)
#   VLLM_PY=<python with vllm>      default: /mnt/e/RTL/.venv_vllm/bin/python if it exists, else .venv (installs vllm)
#   SAMPLES=5  ROUNDS=4  WORKERS=<nproc-2>  PORT=8000  MAXLEN=32768  VLLM_EXTRA="--tensor-parallel-size 2"
#   SECPIPE_BASE_URL=...            skip the local server and use an existing OpenAI-compatible endpoint
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
mkdir -p results tools
LOG="$ROOT/results/lab_run.log"
say() { echo "[$(date '+%F %T')] $*" | tee -a "$LOG"; }
die() { say "FATAL: $*"; exit 1; }

SAMPLES=${SAMPLES:-5}; ROUNDS=${ROUNDS:-4}; PORT=${PORT:-8000}; MAXLEN=${MAXLEN:-32768}
WORKERS=${WORKERS:-$(( $(nproc) > 4 ? $(nproc) - 2 : 2 ))}

# ---------------------------------------------------------------- 1. data + venv
if [ ! -d external/HardSecBench/data/HardSecBench_Data ]; then
  say "unpacking HardSecBench data"; (cd external/HardSecBench/data && unzip -q -o HardSecBench_Data.zip) || die "unzip failed"
fi
if [ ! -x .venv/bin/python ]; then
  say "creating .venv"; python3 -m venv .venv || die "python3 -m venv failed (install python3-venv)"
fi
.venv/bin/pip install -q --upgrade pip >/dev/null 2>&1
.venv/bin/pip install -q -r labpc/requirements.txt >>"$LOG" 2>&1 || die "pip install failed"

# ---------------------------------------------------------------- 2. EDA tools
if [ ! -f tools/oss-cad-suite/environment ]; then
  say "downloading OSS CAD Suite (latest release)"
  URL=$(curl -fsSL https://api.github.com/repos/YosysHQ/oss-cad-suite-build/releases/latest |
        .venv/bin/python -c "import json,sys; a=json.load(sys.stdin)['assets']; print([x['browser_download_url'] for x in a if 'linux-x64' in x['name'] and x['name'].endswith('.tgz')][0])") \
        || die "could not resolve OSS CAD Suite download URL"
  curl -fsSL "$URL" -o tools/oss-cad-suite.tgz || die "download failed: $URL"
  tar xzf tools/oss-cad-suite.tgz -C tools && rm tools/oss-cad-suite.tgz
fi
# shellcheck disable=SC1091
source tools/oss-cad-suite/environment
PY="$ROOT/.venv/bin/python"            # venv python (oss-cad-suite ships its own python; do not use it)
export SECPIPE_YOSYS="$ROOT/tools/oss-cad-suite/bin/yosys"
say "tools: $($SECPIPE_YOSYS -V | head -1) | $(iverilog -V 2>&1 | head -1)"

# ---------------------------------------------------------------- 3. gates
if [ ! -f results/validate.ok ]; then
  say "validating oracles"
  $PY -m secpipe validate > results/validate.txt 2>&1
  grep -q "^BAD" results/validate.txt && { cat results/validate.txt | tee -a "$LOG"; die "oracle validation failed"; }
  $PY tests/test_pipeline.py >> "$LOG" 2>&1 || die "pipeline tests failed (see $LOG)"
  touch results/validate.ok; say "oracles valid, tests pass"
fi

# ---------------------------------------------------------------- 4-5. model server + generation
pick_model() {
  local mem; mem=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -1)
  say "GPU: $(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader | head -1)"
  if   [ "$mem" -ge 75000 ]; then echo "Qwen/Qwen2.5-Coder-32B-Instruct"
  elif [ "$mem" -ge 40000 ]; then echo "Qwen/Qwen2.5-Coder-32B-Instruct-AWQ"
  elif [ "$mem" -ge 20000 ]; then echo "Qwen/Qwen2.5-Coder-14B-Instruct-AWQ"
  else echo "Qwen/Qwen2.5-Coder-7B-Instruct-AWQ"; fi
}

vllm_python() {
  if [ -n "${VLLM_PY:-}" ]; then echo "$VLLM_PY"; return; fi
  if [ -x /mnt/e/RTL/.venv_vllm/bin/python ] && /mnt/e/RTL/.venv_vllm/bin/python -c "import vllm" 2>/dev/null; then
    echo /mnt/e/RTL/.venv_vllm/bin/python; return; fi
  say "installing vllm into .venv (first time only)"; .venv/bin/pip install -q vllm >>"$LOG" 2>&1 || die "vllm install failed"
  echo "$PY"
}

SERVER_PID=""
start_server() {
  local model="$1" vpy; vpy=$(vllm_python)
  say "starting vLLM: $model (python $vpy)"
  "$vpy" -m vllm.entrypoints.openai.api_server --model "$model" --served-model-name "$model" \
      --host 127.0.0.1 --port "$PORT" --max-model-len "$MAXLEN" --gpu-memory-utilization 0.90 ${VLLM_EXTRA:-} \
      > "results/vllm_$(basename "$model").log" 2>&1 &
  SERVER_PID=$!
  for i in $(seq 1 360); do   # up to 60 min (first run downloads weights)
    curl -fs "http://127.0.0.1:$PORT/v1/models" >/dev/null 2>&1 && { say "vLLM ready"; return 0; }
    kill -0 "$SERVER_PID" 2>/dev/null || { tail -30 "results/vllm_$(basename "$model").log" | tee -a "$LOG"; die "vLLM exited"; }
    sleep 10
  done
  die "vLLM not ready after 60 min"
}
stop_server() { [ -n "$SERVER_PID" ] && kill "$SERVER_PID" 2>/dev/null; wait "$SERVER_PID" 2>/dev/null; SERVER_PID=""; }
trap stop_server EXIT

run_model() {
  local model="$1" slug; slug=$(basename "$model" | tr '/:' '__')
  if [ -z "${SECPIPE_BASE_URL_USER:-}" ]; then start_server "$model"; export SECPIPE_BASE_URL="http://127.0.0.1:$PORT/v1"; fi
  export SECPIPE_API_KEY=${SECPIPE_API_KEY:-EMPTY} SECPIPE_MODEL="$model"
  say "smoke test ($model)"
  $PY -m secpipe generate --out "results/gen_${slug}_smoke.jsonl" --strategies vanilla,cex_feedback --samples 1 \
      --rounds 1 --workers 2 --tasks "SecRTL-Gen/CWE-226/1,SecRTL-Gen/CWE-1189/21" >>"$LOG" 2>&1 || die "smoke test failed"
  say "main grid ($model): samples=$SAMPLES rounds=$ROUNDS workers=$WORKERS"
  $PY -m secpipe generate --out "results/gen_${slug}.jsonl" --samples "$SAMPLES" --rounds "$ROUNDS" \
      --workers "$WORKERS" >>"$LOG" 2>&1 || die "generation failed"
  $PY -m secpipe report "results/gen_${slug}.jsonl" > "results/report_${slug}.json" 2>>"$LOG"
  say "done: results/report_${slug}.json"
  stop_server
}

[ -n "${SECPIPE_BASE_URL:-}" ] && export SECPIPE_BASE_URL_USER=1
run_model "${MODEL:-$(pick_model)}"
[ -n "${MODEL2:-}" ] && run_model "$MODEL2"
say "ALL DONE"
