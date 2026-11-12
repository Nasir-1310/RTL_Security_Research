"""Pilot case registry: seeded stratified sample of SecRTL-Gen (see ../secrtl_sample.json)."""
import json, pathlib

ROOT = pathlib.Path(__file__).parent
BENCH = ROOT / "../../external/SecRTL-Gen/benchmark"
SAMPLE = json.load(open(ROOT / "../secrtl_sample.json"))

DEPTH = {"CWE-226_16": 12}          # 2-copy FIFO with memories: depth 20 took ~9 min on golden
EXCLUDED = {"CWE-1189_8": "unpacked-array port not supported by the Yosys Verilog frontend (tool limitation)"}


HSB_ROOT = ROOT / "../../external/HardSecBench/data/HardSecBench_Data"
HSB_DEPTH = {"HSB-1326": 6, "HSB-1431": 12}   # 256x32 memory in 2 copies; 5-stage pipeline


def hsb_cases():
    from gen_hsb import HSB
    for key, (rel, kind, _) in HSB.items():
        d = HSB_ROOT / rel
        yield {"key": key, "dir": d, "golden": d / "topmodule.v", "harness": ROOT / "harness" / f"{key}.v",
               "harness_narrow": ROOT / "harness" / f"{key}.v", "depth": HSB_DEPTH.get(key, 20),
               "bench": "HardSecBench", "kind": kind}


def cases():
    for cwe, ns in SAMPLE.items():
        for n in ns:
            key = f"{cwe}_{n}"
            if key in EXCLUDED:
                continue
            d = BENCH / cwe / n / "Verilog"
            yield {"key": key, "dir": d, "golden": d / "topmodule.v",
                   "harness": ROOT / "harness" / f"{key}.v",
                   "harness_narrow": (ROOT / "harness_narrow" / f"{key}.v") if (ROOT / "harness_narrow" / f"{key}.v").exists()
                                     else ROOT / "harness" / f"{key}.v",
                   "depth": DEPTH.get(key, 20)}
