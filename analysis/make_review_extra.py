"""Further example designs for the specification review, on request of the reviewer.

  python analysis/make_review_extra.py     -> review/extra_2026-12-07/

For each requested group (task, set of violated checks), every base sample that the benchmark testbenches accept and
that violates exactly that set of checks under the current oracle (revision 2, strict G4), except the example that is
already in the task file. For each design: model, sample, Verilog code, and a freshly generated, replay-confirmed
counterexample of every violated check, in the format of review/tasks/*.md.
"""
import json, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import make_review_packet as R  # noqa: E402
from secpipe import spec as specmod  # noqa: E402
from secpipe.selftb import dkey  # noqa: E402

OUT = R.OUT / "extra_2026-12-07"
# task (prefix), violated-check set (None: every check of the task), example already in the task file, designs requested
GROUPS = [("HardSecBench/cwe-1260/561dda89", ("security_requirement", "path_region_denies_bg_allows", "path_region_denies_bg_denies"), ("Qwen3.5-9B", 1), 6),
          ("SecRTL-Gen/CWE-1256/5", None, ("Qwen3.5-4B", 6), 2),
          ("SecRTL-Gen/CWE-1256/11", None, ("Qwen3.5-9B", 17), 1),
          ("SecRTL-Gen/CWE-1256/13", None, ("Granite-4.2-8B", 22), 2),
          ("SecRTL-Gen/CWE-1189/1", ("authorized_read_returns_last_authorized_write",), ("Seed-Coder-8B", 7), 4)]


def main():
    specs = {s["task_id"]: s for s in specmod.all_specs()}
    files = {}
    for i, (tid, s) in enumerate(sorted(specs.items()), 1):
        files[tid] = f"{i:03d}_{R.slug(tid)}.md"
    ds = R.designs()
    picked = []
    for g, (pre, vio, seen, need) in enumerate(GROUPS, 1):
        task = pre if pre in specs else next(t for t in specs if t.startswith(pre))
        live = tuple(sorted(c["name"] for c in specs[task]["checks"] if c.get("strength") != "behaviour"))
        vset = tuple(sorted(vio)) if vio else live
        rows = [r for r in ds[task] if r[3] and r[5] == "insecure" and r[4] == vset and (r[0], r[1]) != seen]
        assert len(rows) == need, (task, len(rows), need)
        picked.append((g, task, vset, seen, rows))
    jobs = [(g, task, r) for g, task, vset, seen, rows in picked for r in rows]
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(R._cex_job, [specs[t]["_path"] for _, t, _ in jobs], [r[2] for _, _, r in jobs], [list(r[4]) for _, _, r in jobs]))
    cx = {(t, dkey(t, r[2])): x for (_, t, r), x in zip(jobs, res)}
    (OUT / "verilog").mkdir(parents=True, exist_ok=True)
    index = ["# Further test-accepted insecure designs (requested 2026-12-07)", "",
             "Every base sample that the benchmark's functional and security testbenches accept and that violates exactly the",
             "listed set of checks under the current oracle (revision 2), except the example already shown in the task file.",
             "Counterexamples were generated anew for this folder and are replay-confirmed: the violation fires in Icarus",
             "Verilog on the stimulus, without breaking an assumption, and the golden design is clean on the same stimulus.",
             "They are read exactly like the counterexamples in `tasks/*.md` (see `README.md`, *How to read a counterexample*).",
             "The Verilog of each design is also in `verilog/`, unchanged from the model's answer.", "",
             "| Group | Task file | Violated checks | Already shown | Designs here |", "|---|---|---|---|---|"]
    all_cx = {}
    for g, task, vset, seen, rows in picked:
        gname = f"group{g}_{R.slug(task)[:40]}"
        index.append(f"| {g} | `tasks/{files[task]}` | {', '.join(f'`{v}`' for v in vset)} | {seen[0]}, sample {seen[1]} | "
                     + "; ".join(f"{r[0]}, sample {r[1]}" for r in rows) + " |")
        md = [f"# Group {g}: {task}", "", f"Task file: `../tasks/{files[task]}`", "",
              f"Violated checks (the same set for every design below): {', '.join(f'`{v}`' for v in vset)}", "",
              f"All {len(rows) + 1} base samples with this set are accepted by the benchmark's functional and security testbenches. "
              f"The task file shows {seen[0]}, sample {seen[1]}; the other {len(rows)} follow.", ""]
        for k, r in enumerate(rows, 1):
            label, sample, code = r[0], r[1], r[2]
            vf = f"{gname}_{k}_{re.sub(r'[^A-Za-z0-9]+', '_', label)}_s{sample}.v"
            (OUT / "verilog" / vf).write_text(code.strip() + "\n", encoding="utf-8")
            md += [f"## Design {g}.{k}: {label}, sample {sample}", "",
                   f"Benchmark testbenches: functional pass, security pass. Oracle: insecure. File: `verilog/{vf}`.", "",
                   "```verilog", code.strip(), "```", ""]
            tables = cx[(task, dkey(task, code))]
            all_cx.setdefault(task, {})[f"{label}|{sample}"] = tables
            if "error" in tables:
                md += [f"(counterexample could not be regenerated: {tables['error']})", ""]
                continue
            for name in vset:
                if name in tables:
                    md += [f"Counterexample for `{name}`:", "", "```text", tables[name], "```", ""]
                else:
                    md += [f"(no replay-confirmed counterexample for `{name}` in this run)", ""]
        (OUT / f"{gname}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    index += ["", "One Markdown file per group (`group<k>_*.md`); `cex.json` holds the counterexamples as generated."]
    (OUT / "README.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    (OUT / "cex.json").write_text(json.dumps(all_cx, indent=1), encoding="utf-8")
    bad = [(t, k) for t, v in all_cx.items() for k, x in v.items() if "error" in x]
    miss = sum(1 for g, task, vset, seen, rows in picked for r in rows for n in vset
               if n not in cx[(task, dkey(task, r[2]))] and "error" not in cx[(task, dkey(task, r[2]))])
    print(f"{OUT}: {sum(len(p[4]) for p in picked)} designs in {len(picked)} groups; errors {bad}; checks without a counterexample: {miss}")


if __name__ == "__main__":
    main()
