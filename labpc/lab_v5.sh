#!/usr/bin/env bash
# Step-wise lab driver (WSL Ubuntu on the lab PC). Work tree: ~/RTL_SecAudit (ext4, fast, symlink-safe);
# results are mirrored to /mnt/e/RTL_SecAudit/results after every step so they are visible from Windows.
#
#   bash lab.sh setup                      # unpack bundle, venv, OSS CAD Suite, validate oracles, run tests
#   bash lab.sh download <hf_repo> <dir>   # download a model snapshot into <dir>
#   bash lab.sh run <model_path_or_repo> <slug> [samples] [rounds]
#                                          # start vLLM, smoke test, full grid, report, stop vLLM
set -uo pipefail
WORK=~/RTL_SecAudit
EMNT=/mnt/e/RTL_SecAudit
LOG=$EMNT/results/lab.log
mkdir -p "$EMNT/results"
say() { echo "[$(date '+%F %T')] $*" | tee -a "$LOG"; }
die() { say "FATAL: $*"; mirror; exit 1; }
mirror() { [ -d "$WORK/results" ] && cp -ru "$WORK/results/." "$EMNT/results/" 2>/dev/null; true; }
VLLM_PY=${VLLM_PY:-/mnt/e/RTL/.venv_vllm/bin/python}
PORT=${PORT:-8000}

env_tools() {
  [ -z "${OSSCAD:-}" ] && [ -f /home/nasir/oss-cad-suite/environment ] && export OSSCAD=/home/nasir/oss-cad-suite
  # shellcheck disable=SC1091
  source "${OSSCAD:-$WORK/tools/oss-cad-suite}/environment"
  export PATH="$WORK/.venv/bin:$PATH"
  export SECPIPE_YOSYS="${OSSCAD:-$WORK/tools/oss-cad-suite}/bin/yosys"
  cd "$WORK"
}

cmd_setup() {
  say "setup: unpacking bundle into $WORK"
  mkdir -p "$WORK"
  python3 - "$EMNT/secaudit_lab_bundle.zip" "$WORK" <<'EOF' || die "unzip failed"
import sys, zipfile, pathlib
z = zipfile.ZipFile(sys.argv[1]); out = pathlib.Path(sys.argv[2])
for n in z.namelist():
    rel = n.split("/", 1)[1] if "/" in n else n
    if not rel or n.endswith("/"): continue
    p = out / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(z.read(n))
print("files", len(z.namelist()))
EOF
  cd "$WORK"
  python3 - <<'EOF' || die "HardSecBench unzip failed"
import zipfile, pathlib
d = pathlib.Path("external/HardSecBench/data")
if not (d / "HardSecBench_Data").is_dir():
    zipfile.ZipFile(d / "HardSecBench_Data.zip").extractall(d)
print("hsb ok")
EOF
  # login shells on the lab PC put another python3 (without ensurepip) first on PATH: pin the system one
  local pybase=${PYBASE:-/usr/bin/python3}
  if ! .venv/bin/python -c "import pip" >/dev/null 2>&1; then
    rm -rf .venv; "$pybase" -m venv .venv || die "venv failed ($pybase)"
  fi
  .venv/bin/pip install -q --upgrade pip >>"$LOG" 2>&1
  .venv/bin/pip install -q openai pyyaml tqdm >>"$LOG" 2>&1 || die "pip install failed"
  [ -f /home/nasir/oss-cad-suite/environment ] && export OSSCAD=/home/nasir/oss-cad-suite
  if [ ! -f "${OSSCAD:-tools/oss-cad-suite}/environment" ]; then
    say "setup: downloading OSS CAD Suite"
    mkdir -p tools
    URL=$(curl -fsSL https://api.github.com/repos/YosysHQ/oss-cad-suite-build/releases/latest |
          .venv/bin/python -c "import json,sys; a=json.load(sys.stdin)['assets']; print([x['browser_download_url'] for x in a if 'linux-x64' in x['name'] and x['name'].endswith('.tgz')][0])") || die "OSS CAD URL"
    say "setup: $URL"
    curl -fsSL "$URL" -o tools/oss.tgz || die "OSS CAD download"
    tar xzf tools/oss.tgz -C tools && rm tools/oss.tgz || die "OSS CAD extract"
  fi
  env_tools
  say "setup: $(yosys -V | head -1) | $(iverilog -V 2>&1 | head -1)"
  python -m secpipe validate > results/validate.txt 2>&1
  grep -c "^OK" results/validate.txt | xargs -I{} say "setup: oracles OK = {}"
  grep "^BAD" results/validate.txt | tee -a "$LOG"
  python tests/test_pipeline.py >> "$LOG" 2>&1 && say "setup: tests pass" || die "tests failed"
  mirror; say "SETUP DONE"
}

cmd_download() {
  local repo="$1" dir="$2"
  say "download: $repo -> $dir"
  "$VLLM_PY" - "$repo" "$dir" <<'EOF' >>"$LOG" 2>&1 || die "download failed"
import sys
from huggingface_hub import snapshot_download
p = snapshot_download(sys.argv[1], local_dir=sys.argv[2], max_workers=8)
print("downloaded", p)
EOF
  say "DOWNLOAD DONE $repo"
}

SERVER_PID=""
stop_server() { if [ -n "$SERVER_PID" ]; then kill "$SERVER_PID" 2>/dev/null; wait "$SERVER_PID" 2>/dev/null; SERVER_PID=""; fi; }
trap stop_server EXIT

cmd_run() {
  local model="$1" slug="$2" samples="${3:-5}" rounds="${4:-4}"
  env_tools
  mkdir -p "$WORK/results"
  local vlog="$WORK/results/vllm_${slug}.log"
  say "run[$slug]: starting vLLM for $model"
  "$VLLM_PY" -m vllm.entrypoints.openai.api_server --model "$model" --served-model-name "$slug" \
      --host 127.0.0.1 --port "$PORT" --max-model-len "${MAXLEN:-32768}" --gpu-memory-utilization "${GPU_UTIL:-0.90}" \
      ${VLLM_EXTRA:-} > "$vlog" 2>&1 &
  SERVER_PID=$!
  for i in $(seq 1 180); do
    curl -fs "http://127.0.0.1:$PORT/v1/models" >/dev/null 2>&1 && break
    kill -0 "$SERVER_PID" 2>/dev/null || { tail -40 "$vlog" | tee -a "$LOG"; die "vLLM exited"; }
    sleep 10
  done
  curl -fs "http://127.0.0.1:$PORT/v1/models" >/dev/null 2>&1 || die "vLLM not ready after 30 min"
  say "run[$slug]: vLLM ready"
  export SECPIPE_BASE_URL="http://127.0.0.1:$PORT/v1" SECPIPE_API_KEY=EMPTY SECPIPE_MODEL="$slug"
  export SECPIPE_MAX_TOKENS=${SECPIPE_MAX_TOKENS:-8192}
  python -m secpipe generate --out "results/gen_${slug}_smoke.jsonl" --strategies vanilla,cex_feedback --samples 1 \
      --rounds 1 --workers 2 --tasks "SecRTL-Gen/CWE-226/1,SecRTL-Gen/CWE-1189/21" >>"$LOG" 2>&1 || die "smoke failed"
  say "run[$slug]: smoke ok -> $(grep -c '"final"' "results/gen_${slug}_smoke.jsonl") conversations"
  mirror
  # periodic mirroring while the grid runs
  ( while kill -0 $$ 2>/dev/null; do sleep 300; cp -u "$WORK/results/"gen_${slug}.jsonl "$EMNT/results/" 2>/dev/null; done ) &
  local mpid=$!
  python -m secpipe generate --out "results/gen_${slug}.jsonl" --samples "$samples" --rounds "$rounds" \
      --strategies "${STRATEGIES:-vanilla,cwe_hint,obligation_hint,tb_feedback,cex_feedback}" \
      --workers "${WORKERS:-12}" >> "results/gen_${slug}.progress.log" 2>&1 || say "run[$slug]: generate exited non-zero"
  kill "$mpid" 2>/dev/null
  python -m secpipe report "results/gen_${slug}.jsonl" > "results/report_${slug}.json" 2>>"$LOG"
  stop_server; mirror
  say "RUN DONE $slug"
}

case "${1:-}" in
  setup) cmd_setup ;;
  download) cmd_download "$2" "$3" ;;
  run) shift; cmd_run "$@" ;;
  *) echo "usage: lab.sh setup | download <repo> <dir> | run <model> <slug> [samples] [rounds]"; exit 2 ;;
esac
