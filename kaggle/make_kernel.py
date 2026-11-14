"""Create a Kaggle kernel folder for one model run:  python kaggle/make_kernel.py <config-name> [--prev <kernel-slug>]

The folder (kaggle/kernels/<name>/) holds run.py + kernel-metadata.json; push it with
  kaggle kernels push -p kaggle/kernels/<name> --accelerator NvidiaTeslaT4
--prev attaches the output of an earlier kernel so an unfinished grid resumes where it stopped.
"""
import json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
USER = "nasiruddin1310"
DATASET = f"{USER}/rtl-secaudit-bundle"

COMMON = dict(max_model_len=32768, base_samples=32, branch_samples=8, rounds=4, workers=32, budget_h=9.5, tasks=None)
MODELS = {
    "qwen": dict(slug="qwen2.5-coder-7b-instruct", repos=["Qwen/Qwen2.5-Coder-7B-Instruct"], max_tokens=8192, system_prefix=False),
    "distill": dict(slug="codev-r1-distill-7b", repos=["zhuyaoyu/CodeV-R1-Distill-Qwen-7B"], max_tokens=16384, system_prefix=True),
    "rl": dict(slug="codev-r1-rl-7b", repos=["zhuyaoyu/CodeV-R1-Qwen-7B", "zhuyaoyu/CodeV-R1-RL-Qwen-7B"], max_tokens=16384, system_prefix=True),
}
NOTHINK = '{"chat_template_kwargs": {"enable_thinking": false}}'
MODELS.update({
    # newer models that fit 2 x T4 (about 30 GB) as 4-bit AWQ builds
    "q3coder30": dict(slug="qwen3-coder-30b-a3b", max_tokens=8192, system_prefix=False, max_model_len=24576,
                      repos=["QuantTrio/Qwen3-Coder-30B-A3B-Instruct-AWQ", "cyankiwi/Qwen3-Coder-30B-A3B-Instruct-AWQ-4bit"],
                      vllm_extra=["--enable-expert-parallel"]),
    "q3-14": dict(slug="qwen3-14b", repos=["Qwen/Qwen3-14B-AWQ"], max_tokens=8192, system_prefix=False, max_model_len=24576,
                  extra_body=NOTHINK),
    "q25coder32": dict(slug="qwen2.5-coder-32b", repos=["Qwen/Qwen2.5-Coder-32B-Instruct-AWQ"], max_tokens=8192, system_prefix=False,
                       max_model_len=16384),
})
CONFIGS = {f"k1-{k}": {**COMMON, **v} for k, v in MODELS.items()}
SMOKE = {"base_samples": 3, "branch_samples": 2, "rounds": 2, "workers": 8, "budget_h": 0.6, "timeout": 600,
         "tasks": "SecRTL-Gen/CWE-226/1,SecRTL-Gen/CWE-1189/21,SecRTL-Gen/CWE-1262/9,SecRTL-Gen/CWE-1256/17"}
CONFIGS.update({f"smoke-{k}": {**COMMON, **v, **SMOKE} for k, v in MODELS.items()})
# second batch of repair branches (samples 8-15) from the same 32 base samples; attach the first run with --prev
CONFIGS.update({f"k1-{k}-more": {**COMMON, **MODELS[k], "branch_samples": 16} for k in ("q3coder30", "q3-14")})
CONFIGS["k1-smoke"] = {**COMMON, **MODELS["qwen"], "base_samples": 3, "branch_samples": 2, "rounds": 2, "workers": 8, "budget_h": 1.0,
                       "tasks": "SecRTL-Gen/CWE-226/1,SecRTL-Gen/CWE-1189/21,SecRTL-Gen/CWE-1262/9"}
CONFIGS["k1-smoke-rl"] = {**COMMON, **MODELS["rl"], "base_samples": 4, "branch_samples": 2, "rounds": 1, "workers": 8, "budget_h": 1.0,
                          "tasks": "SecRTL-Gen/CWE-226/1,SecRTL-Gen/CWE-1189/21"}

CPU = {"e1-audit": dict(out="audit_v2.jsonl", workers=4, budget_h=10.5),
       "reeval": dict(mode="reeval", workers=4, budget_h=11.0)}          # attach generation kernels with --prev
for _m in ("qwen3-coder-30b-a3b", "qwen3-14b"):
    _k = {"qwen3-coder-30b-a3b": "q3c", "qwen3-14b": "q314"}[_m]
    CPU[f"reeval-{_k}-base"] = dict(mode="reeval", workers=4, budget_h=11.0, match=f"{_m}_base.jsonl")
    CPU[f"reeval-{_k}-rep"] = dict(mode="reeval", workers=4, budget_h=11.0, match=f"{_m}_repair.jsonl")
    CPU[f"reeval2-{_k}-rep"] = dict(mode="reeval", workers=4, budget_h=11.0, match=f"{_m}_repair.jsonl")   # batch 2; attach --prev k1-*-more and reeval-*-rep (cache)

if __name__ == "__main__":
    name = sys.argv[1]
    prev = [f"{USER}/{sys.argv[i + 1]}" for i, a in enumerate(sys.argv) if a == "--prev"]
    cpu = name in CPU
    cfg = CPU[name] if cpu else CONFIGS[name]
    d = HERE / "kernels" / name
    d.mkdir(parents=True, exist_ok=True)
    src = (HERE / ("cpu_template.py" if cpu else "run_template.py")).read_text(encoding="utf-8").replace("__CFG__", repr(cfg))
    (d / "run.py").write_text(src, encoding="utf-8")
    meta = {"id": f"{USER}/secaudit-{name}", "title": f"secaudit-{name}", "code_file": "run.py", "language": "python",
            "kernel_type": "script", "is_private": True, "enable_gpu": not cpu, "enable_internet": True,
            "dataset_sources": [DATASET], "kernel_sources": prev, "competition_sources": [], "model_sources": []}
    (d / "kernel-metadata.json").write_text(json.dumps(meta, indent=1))
    print(d, json.dumps(cfg))
