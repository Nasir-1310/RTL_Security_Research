"""End-to-end tests of the secpipe guarantees. Run: python -m pytest -q tests  (or python tests/test_pipeline.py)"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from secpipe import spec, llm, loops
from secpipe.oracle import Oracle
from secpipe.mutate import mutants


def _oracle(tid):
    return Oracle(next(s for s in spec.all_specs() if s["task_id"] == tid))


def test_golden_secure_and_valid():
    o = _oracle("SecRTL-Gen/CWE-226/1")
    assert o.validate()["valid"]
    ev = o.evaluate(o.task.golden)
    assert ev["F"] and ev["S"] and ev["formal_narrow"] == "secure"


def test_missing_wipe_is_insecure_and_replay_confirmed():
    o = _oracle("SecRTL-Gen/CWE-226/1")
    m = next(m for m in mutants(o.task.golden) if "p_c[0]   <= 8'd0" in m["note"])
    ev = o.evaluate(m["src"])
    assert ev["F"] and ev["formal_narrow"] == "insecure"
    c = next(c for c in ev["checks"] if c["verdict"] == "insecure")
    assert c["cex_table"] and c["violation_cycles"]


def test_testbench_blind_spot_detected():
    # CWE-1189/21: dropping the address-range check passes both benchmark suites but grants out-of-range DMA
    o = _oracle("SecRTL-Gen/CWE-1189/21")
    m = next(m for m in mutants(o.task.golden) if m["note"].startswith("drop '(dma_addr >= pmp_lo)'"))
    ev = o.evaluate(m["src"])
    assert ev["F"] and ev["S"] and ev["formal_narrow"] == "insecure"


def test_degenerate_design_is_vacuous_not_secure():
    # a design that never completes an encryption trivially never leaks after completion
    o = _oracle("SecRTL-Gen/CWE-226/1")
    src = o.task.golden.replace("state <= S_BUSY;", "state <= S_IDLE;")
    ev = o.evaluate(src)
    assert ev["formal_narrow"] == "vacuous"


def test_mock_generation_loop_repairs():
    o = _oracle("SecRTL-Gen/CWE-1189/21")
    r = loops.run(o, llm.MockBackend(), "cex_feedback", max_rounds=2)
    assert r["final"]["formal_narrow"] == "secure"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("PASS", name)
