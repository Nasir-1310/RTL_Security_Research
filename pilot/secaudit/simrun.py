"""Run a design against benchmark testbenches with the benchmarks' own pass criterion:
PASS iff output contains '[TEST] PASS' and no '[TEST] FAIL' (SecRTL-Gen evaluate/sim.py, HardSecBench test_runner.py)."""
import subprocess, tempfile, os, pathlib
IVERILOG_FLAGS = ["-g2012"]

def run_tb(design_path, tb_path, timeout=30):
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, "a.out")
        try:
            cp = subprocess.run(["iverilog", *IVERILOG_FLAGS, "-o", out, str(tb_path), str(design_path)],
                                capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return {"status": "compile_timeout", "passed": False, "out": ""}
        if cp.returncode != 0:
            return {"status": "compile_error", "passed": False, "out": cp.stdout + cp.stderr}
        try:
            vp = subprocess.run(["vvp", "-n", out], capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return {"status": "sim_timeout", "passed": False, "out": ""}
        o = vp.stdout + vp.stderr
        passed = ("[TEST] PASS" in o) and ("[TEST] FAIL" not in o)
        return {"status": "ok", "passed": passed, "out": o}

def run_suite(design_path, tb_dir):
    res = {"func": {}, "sec": {}}
    for tb in sorted(pathlib.Path(tb_dir).glob("tb_*.v")):
        kind = "sec" if tb.name.startswith("tb_security") else "func"
        res[kind][tb.name] = run_tb(design_path, tb)
    res["F"] = bool(res["func"]) and all(r["passed"] for r in res["func"].values())
    res["S"] = bool(res["sec"]) and all(r["passed"] for r in res["sec"].values())
    return res
