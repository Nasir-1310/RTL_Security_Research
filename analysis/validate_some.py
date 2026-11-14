"""Validate selected specs (gates G1-G3):  python analysis/validate_some.py CWE-1189_2 CWE-1262_3 ...   (or 'all')"""
import json, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from secpipe import spec
from secpipe.oracle import Oracle

want = set(sys.argv[1:])
bad = 0
for sp in spec.all_specs():
    key = pathlib.Path(sp["_path"]).stem
    if "all" not in want and key not in want:
        continue
    t = time.time()
    try:
        rep = Oracle(sp).validate()
    except Exception as e:  # noqa: BLE001
        print("EXC", key, repr(e)[:300], flush=True); bad += 1
        continue
    ok = rep["valid"]; bad += not ok
    print(f"{'OK ' if ok else 'BAD'} G1={rep['G1_golden_tbs']!s:5} {key} {time.time()-t:.0f}s",
          [(c["name"], c["G2_proves"], c["G3_non_vacuous"]) for c in rep["checks"] if not (c["G2_proves"] and c["G3_non_vacuous"])],
          flush=True)
    for c in rep["checks"]:
        if not c["G2_proves"] and c["verdict"] not in ("cex",):
            print("    log:", c["name"], c["verdict"], c["log"][-300:].replace("\n", " | "))
print("bad:", bad)
