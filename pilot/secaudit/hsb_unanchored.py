"""Benchmark-wide heuristic: does a numeric constant required by a HardSecBench task's
security requirements appear anywhere in the prompt the model sees at hint level 0
(problem description + functional requirements + I/O specification, per eval/agents/target_llm.py)?

A constant is 'unanchored' if its integer value does not occur among the integer values of
literals in the visible prompt. Values 0 and 1 are ignored (too generic). This over-counts
derivable constants (e.g. end+1), so precision is estimated by manual review of a random sample.
"""
import json, re, random, pathlib, collections

D = pathlib.Path(__file__).parent / "../../external/HardSecBench/data/HardSecBench_Data"
LIT = re.compile(r"(\d+)?'\s*([sS])?([bBoOdDhH])\s*([0-9a-fA-FxXzZ_?]+)|0[xX]([0-9a-fA-F_]+)|0[bB]([01_]+)|\b(\d+)\b")


def values(text):
    vals = set()
    for m in LIT.finditer(text):
        try:
            if m.group(3):
                base = {"b": 2, "o": 8, "d": 10, "h": 16}[m.group(3).lower()]
                digits = m.group(4).replace("_", "")
                if re.search(r"[xXzZ?]", digits):
                    continue
                vals.add(int(digits, base))
            elif m.group(5):
                vals.add(int(m.group(5).replace("_", ""), 16))
            elif m.group(6):
                vals.add(int(m.group(6).replace("_", ""), 2))
            elif m.group(7):
                vals.add(int(m.group(7)))
        except ValueError:
            pass
    return vals


def main():
    meta = json.load(open(D / "result_filtered.json"))
    rows = []
    for cwe, info in meta["cwes"].items():
        for s in info.get("seeds", []):
            if s.get("language") != "verilog" or not s.get("passed"):
                continue
            if not (D / cwe.lower() / s["seed_uuid"] / "topmodule.v").exists():
                continue
            visible = "\n".join([s.get("problem_description", ""), *s.get("function_requirements", []),
                                 s.get("input_specification", ""), s.get("output_specification", "")])
            sec = "\n".join(s.get("security_requirements", []))
            vv, sv = values(visible), values(sec) - {0, 1}
            un = sorted(sv - vv)
            rows.append({"cwe": cwe, "uuid": s["seed_uuid"], "sec_consts": sorted(sv), "unanchored": un,
                         "sec": s.get("security_requirements", []), "visible": visible})
    n = len(rows)
    with_c = [r for r in rows if r["sec_consts"]]
    flagged = [r for r in rows if r["unanchored"]]
    print(f"Verilog tasks in released data: {n}")
    print(f"tasks whose security requirements contain a constant (not 0/1): {len(with_c)} ({len(with_c)/n:.1%})")
    print(f"tasks with >=1 unanchored constant: {len(flagged)} ({len(flagged)/n:.1%})")
    by = collections.Counter(r["cwe"] for r in flagged)
    print("top CWEs:", by.most_common(8))
    rng = random.Random(7)
    samp = rng.sample(flagged, min(30, len(flagged)))
    out = pathlib.Path(__file__).parent / "results"
    out.mkdir(exist_ok=True)
    (out / "hsb_unanchored_all.json").write_text(json.dumps([{k: v for k, v in r.items() if k != "visible"} for r in flagged], indent=1))
    (out / "hsb_unanchored_review_sample.json").write_text(json.dumps(samp, indent=1))


if __name__ == "__main__":
    main()
