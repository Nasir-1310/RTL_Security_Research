import json, pathlib, time
from formal import formal_check
B = pathlib.Path("../../external/SecRTL-Gen/benchmark")
sel = json.load(open("../secrtl_sample.json"))
res = {}
for cwe, cases in sel.items():
    for n in cases:
        key = f"{cwe}_{n}"; h = pathlib.Path("harness")/f"{key}.v"
        t = time.time(); r = formal_check(B/cwe/n/"Verilog"/"topmodule.v", h, depth=20)
        res[key] = r["verdict"]; print(key, r["verdict"], f"{time.time()-t:.1f}s", r.get("log","")[-600:] if r["verdict"]!="proved_bmc" else "")
json.dump(res, open("golden_formal.json","w"), indent=1)
