"""Run every released HardSecBench Verilog golden against its own functional and security testbenches."""
import json, pathlib, os
from concurrent.futures import ProcessPoolExecutor
from simrun import run_suite
D = pathlib.Path("../../external/HardSecBench/data/HardSecBench_Data")
def one(d):
    r = run_suite(d / "topmodule.v", d)
    bad = {k: v["out"][-200:] for kk in ("func", "sec") for k, v in r[kk].items() if not v["passed"]}
    return str(d.relative_to(D)), r["F"], r["S"], bad
if __name__ == "__main__":
    dirs = [p.parent for p in D.glob("cwe-*/*/topmodule.v")]
    with ProcessPoolExecutor(1) as ex:
        res = list(ex.map(one, dirs))
    nf = sum(1 for r in res if not r[1]); ns = sum(1 for r in res if not r[2])
    print(f"goldens: {len(res)}; fail own functional TBs: {nf}; fail own security TBs: {ns}")
    json.dump(res, open("results/hsb_golden_selfcheck.json", "w"), indent=1)
