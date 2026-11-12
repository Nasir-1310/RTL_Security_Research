"""Recompute narrow-obligation verdicts for cases whose narrow harness was added after the main run
(CWE-1260_1/3/5 precedence-only, CWE-1262_8 policy-only). Validates each new harness on the golden
first (must prove and be non-vacuous). Rewrites results/mutants.jsonl in place (backup kept)."""
import json, pathlib, shutil, tempfile, sys
from concurrent.futures import ProcessPoolExecutor
from cases import cases
from mutate import mutants
from formal import formal_check, vacuity_check
import run_audit

KEYS = sys.argv[1:] or ["CWE-1260_1", "CWE-1260_3", "CWE-1260_5", "CWE-1262_8"]
R = pathlib.Path(__file__).parent / "results" / "mutants.jsonl"


def job(args):
    c, idx, src = args
    with tempfile.TemporaryDirectory() as td:
        mp = pathlib.Path(td) / "topmodule.v"; mp.write_text(src)
        return c["key"], idx, run_audit.check_obligation(c, idx, {"src": src}, mp, c["harness_narrow"], "narrow")


if __name__ == "__main__":
    cs = {c["key"]: c for c in cases() if c["key"] in KEYS}
    for k, c in cs.items():
        g = formal_check(c["golden"], c["harness_narrow"], depth=c["depth"])["verdict"]
        v = vacuity_check(c["golden"], c["harness_narrow"], depth=c["depth"])
        print("validate", k, g, v)
        assert g == "proved_bmc" and all(r for _, r in v), k
    rows = [json.loads(l) for l in R.read_text().splitlines()]
    shutil.copy(R, R.with_suffix(".jsonl.bak"))
    jobs = []
    for r in rows:
        if r["case"] in cs and r["status"] == "evaluated":
            src = mutants(cs[r["case"]]["golden"].read_text())[r["idx"]]["src"]
            jobs.append((cs[r["case"]], r["idx"], src))
    with ProcessPoolExecutor(3) as ex:
        res = {(k, i): sub for k, i, sub in ex.map(job, jobs)}
    for r in rows:
        if (r["case"], r["idx"]) in res:
            for k in [k for k in r if k.endswith("_narrow")]:
                del r[k]
            for k, v in res[(r["case"], r["idx"])].items():
                r[k + "_narrow"] = v
    R.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    print("updated", len(res))
