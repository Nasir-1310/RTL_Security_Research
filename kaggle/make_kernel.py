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
    # Qwen3.5 small dense models (2026; hybrid Gated DeltaNet + attention, multimodal checkpoint used text-only,
    # thinking off as for Qwen3-14B). Needs vLLM >= 0.17; fp16 on T4 is unverified, hence the smoke runs first.
    "q35-9": dict(slug="qwen3.5-9b", repos=["Qwen/Qwen3.5-9B"], max_tokens=8192, system_prefix=False, max_model_len=24576,
                  extra_body=NOTHINK, vllm_extra=["--limit-mm-per-prompt", '{"image": 0, "video": 0}',
                                                  "--max-cudagraph-capture-size", "64"]),
    "q35-4": dict(slug="qwen3.5-4b", repos=["Qwen/Qwen3.5-4B"], max_tokens=8192, system_prefix=False, max_model_len=24576,
                  extra_body=NOTHINK, vllm_extra=["--limit-mm-per-prompt", '{"image": 0, "video": 0}',
                                                  "--max-cudagraph-capture-size", "64"]),
    # other model families (free, ungated, Apache-2.0/MIT) for breadth beyond Qwen; added 2026-11-26.
    # Multimodal checkpoints are used text-only. fp16 on T4 is unverified for each, hence smoke runs first.
    "gemma4-26": dict(slug="gemma-4-26b-a4b", max_tokens=8192, system_prefix=False, max_model_len=24576,
                      repos=["cyankiwi/gemma-4-26B-A4B-it-AWQ-4bit", "cyankiwi/gemma-4-26B-A4B-it-qat-AWQ-INT4"],
                      vllm_extra=["--limit-mm-per-prompt", '{"image": 0, "video": 0, "audio": 0}']),
    # Gemma 4 with the default TRITON_ATTN backend needs 96 KB shared memory (T4 has 64 KB): try FlexAttention,
    # and Gemma 3 (head dim 128) as the fallback for the Google family
    "gemma4-26f": dict(slug="gemma-4-26b-a4b", max_tokens=8192, system_prefix=False, max_model_len=24576,
                       repos=["cyankiwi/gemma-4-26B-A4B-it-AWQ-4bit", "cyankiwi/gemma-4-26B-A4B-it-qat-AWQ-INT4"],
                       vllm_extra=["--limit-mm-per-prompt", '{"image": 0, "video": 0, "audio": 0}',
                                   "--attention-backend", "FLEX_ATTENTION"]),
    "gemma3-27": dict(slug="gemma-3-27b", max_tokens=8192, system_prefix=False, max_model_len=24576,
                      repos=["gaunernst/gemma-3-27b-it-int4-awq"],
                      vllm_extra=["--limit-mm-per-prompt", '{"image": 0}']),
    # Gemma is not usable on T4: Gemma 4 attention needs >64 KB shared memory (Triton and Flex backends), and vLLM
    # rejects Gemma 3 in fp16. Replacement families (free, ungated):
    "glm47flash": dict(slug="glm-4.7-flash", max_tokens=8192, system_prefix=False, max_model_len=24576, extra_body=NOTHINK,
                       repos=["cyankiwi/GLM-4.7-Flash-AWQ-4bit", "QuantTrio/GLM-4.7-Flash-AWQ"]),
    "llama31-8": dict(slug="llama-3.1-8b", max_tokens=8192, system_prefix=False, max_model_len=24576,
                      repos=["hugging-quants/Meta-Llama-3.1-8B-Instruct-AWQ-INT4"]),
    "devstral2": dict(slug="devstral-small-2-24b", max_tokens=8192, system_prefix=False, max_model_len=24576,
                      repos=["cyankiwi/Devstral-Small-2-24B-Instruct-2512-AWQ-4bit", "mattbucci/Devstral-Small-2-24B-AWQ"],
                      vllm_extra=["--limit-mm-per-prompt", '{"image": 0}']),
    "granite42-8": dict(slug="granite-4.2-8b", repos=["ibm-granite/granite-4.2-8b"], max_tokens=8192, system_prefix=False,
                        max_model_len=24576, extra_body=NOTHINK),   # reasoning by default (~4.9k tokens/answer); off, as for Qwen3
    "seedcoder8": dict(slug="seed-coder-8b", repos=["ByteDance-Seed/Seed-Coder-8B-Instruct"], max_tokens=8192,
                       system_prefix=False, max_model_len=24576),
    # GLM-4.7-Flash fails on T4: its MLA prefill calls FlashAttention, which needs Ampere or newer. Replacements:
    "phi4-14": dict(slug="phi-4-14b", repos=["stelterlab/phi-4-AWQ"], max_tokens=8192, system_prefix=False,
                    max_model_len=16384),   # Microsoft, MIT; 16k context
    "olmo3-7": dict(slug="olmo-3-7b", repos=["allenai/Olmo-3-7B-Instruct"], max_tokens=8192, system_prefix=False,
                    max_model_len=24576),   # AI2, Apache-2.0, fully open data; bf16 checkpoint run in fp16
})
CONFIGS = {f"k1-{k}": {**COMMON, **v} for k, v in MODELS.items()}
SMOKE = {"base_samples": 3, "branch_samples": 2, "rounds": 2, "workers": 8, "budget_h": 0.6, "timeout": 600,
         "tasks": "SecRTL-Gen/CWE-226/1,SecRTL-Gen/CWE-1189/21,SecRTL-Gen/CWE-1262/9,SecRTL-Gen/CWE-1256/17"}
CONFIGS.update({f"smoke-{k}": {**COMMON, **v, **SMOKE} for k, v in MODELS.items()})
# second batch of repair branches (samples 8-15) from the same 32 base samples; attach the first run with --prev
CONFIGS.update({f"k1-{k}-more": {**COMMON, **MODELS[k], "branch_samples": 16} for k in ("q3coder30", "q3-14", "devstral2")})
# selection-only runs (E2: 32 base samples, no repair) for the added model families
CONFIGS.update({f"e2-{k}": {**COMMON, **MODELS[k], "branch_samples": 0, "budget_h": 6.0}
                for k in ("q35-9", "q35-4", "granite42-8", "seedcoder8", "glm47flash", "llama31-8", "devstral2",
                          "phi4-14", "olmo3-7")})
# N1 (pressure versus information): pass/fail-only repair arms branched from the saved round-0 answers, plus four
# model-written security testbenches per task (N2). Attach the earlier generation kernel with --prev.
N1 = {"stages": [["tb_scalar", 16], ["tb_passfail", 8]], "tb_samples": 4, "budget_h": 8.5}
CONFIGS.update({f"n1-{k}": {**COMMON, **MODELS[k], **N1} for k in MODELS})
CONFIGS.update({f"n1s-{k}": {**COMMON, **MODELS[k], **SMOKE, "stages": [["tb_scalar", 2], ["tb_passfail", 2]], "tb_samples": 2}
                for k in MODELS})
# N1 for the model families that have 8 repair branches: both pass/fail arms with 8 branches
CONFIGS.update({f"n1b-{k}": {**COMMON, **MODELS[k], "stages": [["tb_scalar", 8], ["tb_passfail", 8]], "tb_samples": 4, "budget_h": 7.0}
                for k in MODELS})
# N2 only: testbench writing for further author models (no repair)
CONFIGS.update({f"n2-{k}": {**COMMON, **MODELS[k], "branch_samples": 0, "tb_samples": 4, "budget_h": 2.0} for k in MODELS})
# N3 (displacement): repair against the amplified testbench (specs/witness_amp.json in the bundle)
CONFIGS.update({f"n3-{k}": {**COMMON, **MODELS[k], "stages": [["tb_amp", 16]], "budget_h": 5.0} for k in MODELS})
# Robustness of the repair protocol and of the prompt (2026-12-02): '<arm>_rs' draws every repair round with a fresh
# seed (the plain arms repeat an unchanged answer); 'base:obligation_hint' samples base designs with the security
# requirement stated in the prompt (-> gen_<slug>_hint.jsonl). Stages run in this order until the time budget ends.
RS = {"stages": [["tb_feedback_rs", 8], ["tb_scalar_rs", 8], ["tb_amp_rs", 16], ["base:obligation_hint", 32],
                 ["tb_passfail_rs", 8], ["tb_feedback_rs,tb_scalar_rs", 16]], "budget_h": 10.5}
CONFIGS.update({f"rs-{k}": {**COMMON, **MODELS[k], **RS} for k in MODELS})
CONFIGS.update({f"rss-{k}": {**COMMON, **MODELS[k], **SMOKE, "stages": [["tb_feedback_rs,tb_scalar_rs,tb_amp_rs", 2], ["base:obligation_hint", 2]]}
                for k in MODELS})
# Intermediate hint level (2026-12-06): base samples with HardSecBench's hint-level-2 text (CWE id and name) for both
# benchmarks -> gen_<slug>_cwe_hint.jsonl. Attach the rs-<key> kernel with --prev so the base samples are not redrawn.
CONFIGS.update({f"cw-{k}": {**COMMON, **MODELS[k], "stages": [["base:cwe_hint", 32]], "budget_h": 5.0} for k in MODELS})
CONFIGS.update({f"cws-{k}": {**COMMON, **MODELS[k], **SMOKE, "stages": [["base:cwe_hint", 2]]} for k in MODELS})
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
# offline evaluation (CPU) of the added model families; attach the generation kernel with --prev
for _k, _v in MODELS.items():
    if _k not in ("qwen", "distill", "rl", "q3coder30", "q3-14", "q25coder32"):
        CPU[f"reeval-{_k}-base"] = dict(mode="reeval", workers=4, budget_h=11.0, match=f"{_v['slug']}_base.jsonl")
        CPU[f"reeval-{_k}-rep"] = dict(mode="reeval", workers=4, budget_h=11.0, match=f"{_v['slug']}_repair.jsonl")
        CPU[f"reeval2-{_k}-rep"] = dict(mode="reeval", workers=4, budget_h=11.0, match=f"{_v['slug']}_repair.jsonl")   # batch 2

# later repair batches (N1 pass/fail arms, N3 amplified-testbench arm): reeval3-*, reeval4-*, reeval5-* reuse the cache
# of the previous re-evaluation kernel (attach it and the generation kernel with --prev)
for _name, _cfg in list(CPU.items()):
    if _name.startswith("reeval-") and _name.endswith("-rep"):
        for _i in "345":
            CPU[_name.replace("reeval-", f"reeval{_i}-")] = dict(_cfg)
# oracle revision 2 (specs/ADJUDICATION.md): re-audit the revised tasks; re-evaluate every design file with the new bundle.
# A v2-* kernel takes the generation kernel and the earlier re-evaluation kernel (cache) with --prev: unchanged tasks come
# from the cache (plus gate G4), revised tasks are evaluated again.
CPU["e1-audit-rev2"] = dict(out="audit_rev2.jsonl", workers=4, budget_h=8.0, min_rev=2)
CPU["e1-audit-y"] = dict(out="audit_v3.jsonl", workers=4, budget_h=11.0)   # the whole audit again with the current Yosys build
for _k, _v in MODELS.items():
    CPU[f"v2-{_k}-base"] = dict(mode="reeval", workers=4, budget_h=11.0, match=f"{_v['slug']}_base.jsonl")
    CPU[f"v2-{_k}-rep"] = dict(mode="reeval", workers=4, budget_h=11.0, match=f"{_v['slug']}_repair.jsonl")
    CPU[f"v2-{_k}-hint"] = dict(mode="reeval", workers=4, budget_h=11.0, match=f"{_v['slug']}_hint.jsonl")   # hinted base samples (rs-* kernels)
    CPU[f"rs-{_k}-rep"] = dict(mode="reeval", workers=4, budget_h=11.0, match=f"{_v['slug']}_repair.jsonl")    # repair file of an rs-* kernel
    CPU[f"v2-{_k}-cwe"] = dict(mode="reeval", workers=4, budget_h=11.0, match=f"{_v['slug']}_cwe_hint.jsonl")  # cw-* kernels
    # 2026-12-02 (afternoon): check added to HardSecBench cwe-1222 and the strict form of gate G4; attach the generation
    # kernel and the v2-* kernel (cache): only the cwe-1222 designs are evaluated again
    CPU[f"v3-{_k}-base"] = dict(mode="reeval", workers=4, budget_h=11.0, match=f"{_v['slug']}_base.jsonl")
    CPU[f"v3-{_k}-rep"] = dict(mode="reeval", workers=4, budget_h=11.0, match=f"{_v['slug']}_repair.jsonl")
# N2: cross-simulation of model-written security testbenches (attach n1-*/n2-* kernels and all reeval-*-base kernels)
CPU["tbx"] = dict(mode="tbx", workers=4, budget_h=11.0)
CPU["tbx2"] = dict(CPU["tbx"])     # further author models: attach secaudit-tbx (finished rows are reused) and the new n1b-*/n2-* kernels
# N3 + S5: witness mining, amplified-testbench matrix and minimal counterexample depth (attach all reeval-*-base kernels)
CPU["witness"] = dict(mode="witness", workers=4, budget_h=11.0, mine="qwen3-coder-30b-a3b,qwen3-14b")
# bounded-proof validity: doubled bound, temporal induction and PDR on certified-secure designs and golden designs
CPU["deep"] = dict(mode="deep", workers=4, budget_h=11.0, sample=100000)      # every certified-secure functional base design
CPU["deep-smoke"] = dict(mode="deep", workers=4, budget_h=1.0, sample=4, limit=40)
# conventions of the oracle (2026-12-06): secure verdicts under other initial states, equivalent mutants by induction,
# Verilator lint against gate G4 (python -m secpipe recheck). recheck-base: attach the v3-*-base kernels; recheck-rest:
# the v3-*-rep, rs-*-rep and v2-*-hint kernels; recheck-cwe: the v2-*-cwe kernels. --prev secaudit-recheck-* resumes.
CPU["recheck-base"] = dict(mode="recheck", workers=4, budget_h=11.0)
CPU["recheck-rest"] = dict(mode="recheck", workers=4, budget_h=11.0, parts="init")
CPU["recheck-cwe"] = dict(mode="recheck", workers=4, budget_h=11.0, parts="init")
CPU["recheck-smoke"] = dict(mode="recheck", workers=4, budget_h=0.5, limit=3)

# specification revision 3 (secpipe/revise3.py, after the independent expert review, 2026-12-07): the patch evaluation
# in four shards of the frozen job list (jobs/rev3_jobs.jsonl.gz) and the mutation audit with the revised specifications
for _i in range(4):
    CPU[f"p3-{_i}"] = dict(mode="patch3", workers=4, budget_h=11.5, shard=f"{_i}/4")
for _i in range(2):     # latency sensitivity (lag=3) on the test-accepted designs and a sample of the others
    CPU[f"lag3-{_i}"] = dict(mode="patch3", kind="lag3", workers=4, budget_h=11.5, shard=f"{_i}/2")
CPU["e1-audit-r3"] = dict(out="audit_v4.jsonl", workers=4, budget_h=11.0)
# bound adequacy of revision 3: the added checks and the designs that became certified-secure (jobs/deep3_jobs.jsonl.gz)
CPU["deep3"] = dict(mode="deepjobs", jobs="jobs/deep3_jobs.jsonl.gz", out="deep_rev3.jsonl", workers=4, budget_h=8.0)
# N4, the second specification set (n4/evaluate.py, 2026-12-08): the panel's functionally correct base designs of the
# pilot tasks under the second author's checks, in two shards of the frozen job list (jobs/n4_pilot_jobs.jsonl.gz)
for _i in range(2):
    CPU[f"n4p-{_i}"] = dict(mode="n4", jobs="jobs/n4_pilot_jobs.jsonl.gz", out="n4_pilot_checks", workers=4,
                            budget_h=11.0, shard=f"{_i}/2")
# the same for the tasks of REST.txt, in stages as the second author finishes them; stage 1 = the 13 tasks gated before
# its usage limit ran out (jobs/n4_rest1_jobs.jsonl.gz, 1,267 designs)
for _i in range(4):
    CPU[f"n4r1-{_i}"] = dict(mode="n4", jobs="jobs/n4_rest1_jobs.jsonl.gz", out="n4_rest1_checks", workers=4,
                             budget_h=11.0, shard=f"{_i}/4")
# stage 2 = the other 92 tasks of REST.txt, gated by 2026-12-18 (jobs/n4_rest2_jobs.jsonl.gz, 7,786 designs of 90
# tasks), in five shards (Kaggle runs at most five CPU sessions at once)
for _i in range(5):
    CPU[f"n4r2-{_i}"] = dict(mode="n4", jobs="jobs/n4_rest2_jobs.jsonl.gz", out="n4_rest2_checks", workers=4,
                             budget_h=11.0, shard=f"{_i}/5")
# the monitor control of the witness tests (secpipe/monitor.py) in four shards; attach the v3-*-base kernels with --prev
for _i in range(4):
    CPU[f"mon-{_i}"] = dict(mode="monitor", workers=4, budget_h=11.5, shard=f"{_i}/4")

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
