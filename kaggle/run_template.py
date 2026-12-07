"""Kaggle GPU kernel: base sampling + branched repair for one model (experiment K1 of the journal plan).

Phase A  'vanilla' prompt, BASE_SAMPLES samples per task (rejection-sampling baseline, per-task precision).
Phase B  repair arms branched from the first BRANCH_SAMPLES saved round-0 answers of phase A
         (tb_feedback = benchmark-testbench feedback, cex_trace_only = obligation-free formal counterexample).
In-loop evaluation is light (only what each feedback channel needs); the complete evaluation of every candidate
(benchmark testbenches and all formal checks) is done offline by a CPU kernel (python -m secpipe reeval).
The run stops cleanly before the session limit and can be resumed by attaching the previous run's output.
"""
import glob, json, os, shutil, subprocess, sys, time, urllib.request, zipfile

CFG = __CFG__

T0 = time.time()
WORK = "/kaggle/working"
TMP = "/tmp/secaudit"
os.makedirs(TMP, exist_ok=True)
os.makedirs(f"{WORK}/results", exist_ok=True)


def say(*a):
    print(f"[{(time.time() - T0) / 60:7.1f} min]", *a, flush=True)


def sh(cmd, check=True, **kw):
    say("$", cmd if isinstance(cmd, str) else " ".join(cmd))
    return subprocess.run(cmd, shell=isinstance(cmd, str), check=check, **kw)


# ------------------------------------------------------------------ project bundle
proj = None
for z in glob.glob("/kaggle/input/**/secaudit_bundle.bin", recursive=True) + glob.glob("/kaggle/input/**/secaudit_lab_bundle.zip", recursive=True):   # .bin = zip that Kaggle does not unpack
    zipfile.ZipFile(z).extractall(TMP)
    proj = f"{TMP}/RTL_SecAudit"
    break
if proj is None:
    for d in glob.glob("/kaggle/input/**/secpipe", recursive=True):
        shutil.copytree(os.path.dirname(d), f"{TMP}/RTL_SecAudit", dirs_exist_ok=True)
        proj = f"{TMP}/RTL_SecAudit"
        break
assert proj, "project bundle not found under /kaggle/input: " + str(glob.glob("/kaggle/input/*/*")[:20])
hz = f"{proj}/external/HardSecBench/data/HardSecBench_Data.zip"
if os.path.exists(hz) and not os.path.isdir(hz[:-4]):
    zipfile.ZipFile(hz).extractall(os.path.dirname(hz))
want = f"{proj}/external/HardSecBench/data/HardSecBench_Data"
found = glob.glob(f"{proj}/external/HardSecBench/data/**/result_filtered.json", recursive=True)
assert found, "HardSecBench data not found"
if os.path.dirname(found[0]) != want:                      # Kaggle unpacked the nested zip one level deeper
    shutil.move(os.path.dirname(found[0]), want + "_flat")
    shutil.rmtree(want, ignore_errors=True)
    shutil.move(want + "_flat", want)
sh(f"chmod -R u+w {proj}")
say("project at", proj, os.listdir(proj))

# ------------------------------------------------------------------ CPU tools (Yosys, Icarus)
rel = json.load(urllib.request.urlopen("https://api.github.com/repos/YosysHQ/oss-cad-suite-build/releases/latest"))
url = [a["browser_download_url"] for a in rel["assets"] if "linux-x64" in a["name"] and a["name"].endswith(".tgz")][0]
sh(f"curl -fsSL '{url}' -o {TMP}/oss.tgz && tar xzf {TMP}/oss.tgz -C {TMP} && rm {TMP}/oss.tgz")
os.environ["PATH"] = f"{TMP}/oss-cad-suite/bin:" + os.environ["PATH"]
os.environ["SECPIPE_YOSYS"] = "yosys"
sh("yosys -V | head -1; iverilog -V 2>&1 | head -1")
sh(f"{sys.executable} -m pip install -q 'openai>=1.40' pyyaml")
# (oracle validation runs in the CPU kernel e1-audit, not here, to save GPU time)

# ------------------------------------------------------------------ vLLM + model
sh("nvidia-smi --query-gpu=name,memory.total --format=csv")
ngpu = int(subprocess.run("nvidia-smi -L | wc -l", shell=True, capture_output=True, text=True).stdout.strip() or 0)
assert ngpu >= 1, "no GPU"
sh(f"{sys.executable} -m pip install -q uv && uv venv {TMP}/venv && uv pip install -q --python {TMP}/venv/bin/python vllm")
VPY = f"{TMP}/venv/bin/python"
sh(f"{VPY} -c \"import vllm, torch; print('vllm', vllm.__version__, 'torch', torch.__version__, torch.cuda.is_available())\"")
mdir = None
for repo in CFG["repos"]:
    r = sh([VPY, "-c", "import sys; from huggingface_hub import snapshot_download; "
            f"print(snapshot_download(sys.argv[1], local_dir='{TMP}/model', max_workers=8))", repo], check=False)
    if r.returncode == 0:
        mdir = f"{TMP}/model"
        say("model downloaded from", repo)
        break
assert mdir, "model download failed for all of " + str(CFG["repos"])

slug = CFG["slug"]
vlog = f"{WORK}/results/vllm_{slug}.log"
env = dict(os.environ, VLLM_USE_FLASHINFER_SAMPLER="0")
# FlashInfer JIT kernels (e.g. the norm op of Qwen3.5) link with -lcuda; Kaggle images ship only libcuda.so.1,
# so provide a libcuda.so symlink on the linker search path.
_libcuda = subprocess.run(
    "(ldconfig -p | grep -o '/[^ ]*libcuda\\.so\\.1'; "
    "ls /usr/local/nvidia/lib64/libcuda.so.1 /usr/lib64-nvidia/libcuda.so.1 /usr/lib/x86_64-linux-gnu/libcuda.so.1 "
    "/usr/local/cuda/compat/libcuda.so.1 /usr/lib64/libcuda.so.1 2>/dev/null; "
    "find / -xdev -name 'libcuda.so.1' 2>/dev/null) | head -1", shell=True, capture_output=True, text=True).stdout.strip()
_linked = []
if _libcuda:
    for _d in ("/usr/local/cuda/lib64/stubs", "/usr/local/cuda/lib64", f"{TMP}/libcuda"):
        try:
            os.makedirs(_d, exist_ok=True)
            if not os.path.exists(f"{_d}/libcuda.so"):
                os.symlink(_libcuda, f"{_d}/libcuda.so")
            _linked.append(_d)
        except OSError as e:
            say("could not link libcuda into", _d, repr(e))
    env["LIBRARY_PATH"] = f"{TMP}/libcuda:" + env.get("LIBRARY_PATH", "")
with open(f"{WORK}/results/libcuda_check.txt", "w") as _f:
    _f.write(f"libcuda.so.1: {_libcuda or 'NOT FOUND'}\nlinked into: {_linked}\n")
say("libcuda for JIT linking:", _libcuda or "NOT FOUND", _linked)
server = subprocess.Popen([VPY, "-m", "vllm.entrypoints.openai.api_server", "--model", mdir, "--served-model-name", slug,
                           "--host", "127.0.0.1", "--port", "8000", "--max-model-len", str(CFG["max_model_len"]),
                           "--gpu-memory-utilization", "0.92", "--dtype", "half",
                           "--tensor-parallel-size", str(min(ngpu, 2))] + list(CFG.get("vllm_extra", [])),
                          stdout=open(vlog, "w"), stderr=subprocess.STDOUT, env=env)


def ready():
    try:
        urllib.request.urlopen("http://127.0.0.1:8000/v1/models", timeout=5)
        return True
    except Exception:
        return False


for _ in range(240):
    if ready() or server.poll() is not None:
        break
    time.sleep(10)
if not ready():
    sh(f"tail -60 {vlog}", check=False)
    raise SystemExit("vLLM did not start")
say("vLLM ready")
# speed probe: one short request, then 16 concurrent ones (tokens per second decide the grid size)
import concurrent.futures
def _probe(n_tok):
    body = {"model": slug, "max_tokens": n_tok, "temperature": 0.6,
            "messages": [{"role": "user", "content": "Write a Verilog module for an 8-bit register with write enable and synchronous reset."}]}
    body.update(json.loads(CFG["extra_body"]) if CFG.get("extra_body") else {})
    rq = urllib.request.Request("http://127.0.0.1:8000/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(rq, timeout=900))["usage"]["completion_tokens"]
try:
    t = time.time(); n = _probe(128); say(f"probe 1 stream: {n} tokens in {time.time()-t:.1f}s = {n/(time.time()-t):.1f} tok/s")
    t = time.time()
    with concurrent.futures.ThreadPoolExecutor(16) as ex:
        n = sum(ex.map(_probe, [256] * 16))
    say(f"probe 16 streams: {n} tokens in {time.time()-t:.1f}s = {n/(time.time()-t):.1f} tok/s aggregate")
except Exception as e:
    sh(f"tail -40 {vlog}", check=False)
    raise SystemExit(f"probe request failed: {e!r}")

# ------------------------------------------------------------------ generation
os.environ.update(SECPIPE_BASE_URL="http://127.0.0.1:8000/v1", SECPIPE_API_KEY="EMPTY", SECPIPE_MODEL=slug,
                  SECPIPE_MAX_TOKENS=str(CFG["max_tokens"]), SECPIPE_TIMEOUT=str(CFG.get("timeout", 1800)), SECPIPE_LIGHT="1",
                  SECPIPE_DEADLINE=str(T0 + CFG["budget_h"] * 3600))
if CFG.get("extra_body"):
    os.environ["SECPIPE_EXTRA_BODY"] = CFG["extra_body"]
if CFG.get("system_prefix"):
    os.environ["SECPIPE_SYSTEM_PREFIX_FILE"] = f"{proj}/labpc/prompts/codev_r1_system.txt"
res = f"{proj}/results"
os.makedirs(res, exist_ok=True)
base, rep = f"{res}/gen_{slug}_base.jsonl", f"{res}/gen_{slug}_repair.jsonl"
for prev in glob.glob(f"/kaggle/input/**/gen_{slug}_*.jsonl", recursive=True):      # resume from an earlier session
    dst = f"{res}/{os.path.basename(prev)}"
    if not os.path.exists(dst):
        shutil.copy(prev, dst)
        say("resuming from", prev, sum(1 for _ in open(dst)), "records")


def generate(out, extra):
    cmd = (f"cd {proj} && {sys.executable} -m secpipe generate --out {out} --workers {CFG['workers']} "
           f"--temperature 0.6 {extra}" + (f" --tasks '{CFG['tasks']}'" if CFG.get("tasks") else ""))
    say("$", cmd)
    p = subprocess.Popen(cmd, shell=True, stdout=open(out + ".log", "a"), stderr=subprocess.STDOUT)
    last = 0
    while p.poll() is None:
        time.sleep(30)
        if time.time() > T0 + CFG["budget_h"] * 3600 + 900:          # hard stop: conversations still in flight are dropped
            say("hard stop: killing generation")
            sh("pkill -f 'secpipe generate'", check=False)
            break
        if time.time() - last > 600:
            last = time.time()
            n = sum(1 for _ in open(out)) if os.path.exists(out) else 0
            say(f"{os.path.basename(out)}: {n} conversations done")
            shutil.copy(out, f"{WORK}/results/") if n else None
    sh(f"tail -3 {out}.log", check=False)
    for f in (out, out + ".log"):
        if os.path.exists(f):
            shutil.copy(f, f"{WORK}/results/")


generate(base, f"--strategies vanilla --samples {CFG['base_samples']} --rounds 0")
tbf = f"{res}/tbgen_{slug}.jsonl"
if CFG.get("tb_samples"):       # model-written security testbenches (self-verification study); small, so it runs first
    for prev in glob.glob(f"/kaggle/input/**/tbgen_{slug}.jsonl", recursive=True):
        if not os.path.exists(tbf):
            shutil.copy(prev, tbf)
    sh(f"cd {proj} && {sys.executable} -m secpipe gentb --out {tbf} --samples {CFG['tb_samples']} --workers {CFG['workers']}"
       + (f" --tasks '{CFG['tasks']}'" if CFG.get("tasks") else "") + f" > {tbf}.log 2>&1", check=False)
    sh(f"tail -2 {tbf}.log", check=False)
    for f in (tbf, tbf + ".log"):
        if os.path.exists(f):
            shutil.copy(f, f"{WORK}/results/")
wit = f"{proj}/specs/witness_amp.json"      # witness tests of the amplified testbench (arm tb_amp)
if os.path.exists(wit):
    os.environ["SECPIPE_WITNESS"] = wit
# repair stages: [[arms, branches], ...]; the default is the original three-arm grid
stages = CFG.get("stages") or ([[CFG.get("arms", "tb_feedback,cex_trace_only,cex_pa"), CFG["branch_samples"]]] if CFG["branch_samples"] > 0 else [])
hintf = f"{res}/gen_{slug}_hint.jsonl"      # unbranched samples of another prompt variant: stage ["base:<strategy>", samples]
basef = lambda st: hintf if st == "obligation_hint" else f"{res}/gen_{slug}_{st}.jsonl"     # e.g. gen_<slug>_cwe_hint.jsonl
for arms, nbr in stages:
    if arms.startswith("base:"):
        generate(basef(arms[5:]), f"--strategies {arms[5:]} --samples {nbr} --rounds 0")
    else:
        generate(rep, f"--strategies {arms} --samples {nbr} --rounds {CFG['rounds']} --branch-from {base}")
server.terminate()
for f in (base, rep, tbf, hintf, *[basef(a[5:]) for a, _ in stages if a.startswith("base:") and a[5:] != "obligation_hint"]):
    if os.path.exists(f):
        rs = [json.loads(l) for l in open(f)]
        say(os.path.basename(f), "records", len(rs), "errors", sum("error" in r for r in rs))
        for r in rs:
            if "error" in r:
                say("first error:", r["error"][-800:])
                break
say("DONE; deadline reached" if time.time() > T0 + CFG["budget_h"] * 3600 else "DONE; grid complete")
