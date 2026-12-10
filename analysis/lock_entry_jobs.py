"""Job list for the later correction LOCK-ENTRY (secpipe/revise3.py): the added check of HardSecBench cwe-1231 on every
functionally correct design of that task in the evaluated result files, with the selection rules of secpipe.patch3.jobs.

  python analysis/lock_entry_jobs.py      -> jobs/rev3_cwe1231_jobs.jsonl.gz
  python -m secpipe patch3 --files jobs/rev3_cwe1231_jobs.jsonl.gz --out results/rev3_checks_cwe1231.jsonl

Only the task's own rows are parsed (the result files hold about 2 GB), so this takes a minute instead of the full scan.
"""
import glob, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from secpipe import patch3, spec as specmod  # noqa: E402
from secpipe.selftb import dkey  # noqa: E402

TASK = "HardSecBench/cwe-1231/91b6183f-e69b-4469-95a8-d16b91a09269"
OUT = ROOT / "jobs" / "rev3_cwe1231_jobs.jsonl.gz"


def main():
    spec = next(s for s in specmod.all_specs() if s["task_id"] == TASK)
    assert spec.get("rev") == 3, "run python -m secpipe.revise3 first"
    added = {n for n, h in patch3.changes()[TASK].items() if h == "added"}
    assert added == {"lock_request_takes_effect"}, added
    files = sorted(glob.glob(str(ROOT / "kaggle" / "out" / "*" / "results" / "full_*.jsonl")))
    todo, seen = {}, 0
    for p in files:
        with open(p, encoding="utf-8") as f:
            for line in f:
                if TASK not in line[:400]:
                    continue
                r = json.loads(line)
                if "error" in r or r.get("task") != TASK:
                    continue
                for t in r.get("trajectory", []):
                    # as patch3.jobs: functionally correct designs that passed G4 and have revision-2 verdicts
                    if not t.get("code") or not t.get("checks") or t.get("synth") is False or not t.get("F"):
                        continue
                    if all(c["verdict"] == "error" for c in t["checks"]):
                        continue
                    seen += 1
                    k = (TASK, dkey(TASK, t["code"]))
                    todo.setdefault(k, (spec["_path"], t["code"], {n: "added" for n in added}))
    print(f"{len(files)} result files; {seen} functionally correct samples; {len(todo)} distinct designs")
    patch3.write_jobs(None, str(OUT), todo=todo)


if __name__ == "__main__":
    main()
