"""Deep-proof jobs for the gaps that later corrections leave (CPU, local).

  python analysis/deep_gaps.py                     -> jobs/deep_second_jobs.jsonl.gz and a summary
  python -m secpipe deep --jobs jobs/deep_second_jobs.jsonl.gz --out results/deep_second.jsonl --workers 3

analysis/validity.deep() counts a certified-secure functional base design as covered only if every evaluated check of
its specification has a deep-proof row (bound doubled, temporal induction, PDR). The corrections made after the
Kaggle deep runs (specs/rev3_later.json: the second review's two-copy denied-write checks of CWE-1256/19 and /21, the
added check of CWE-1189/10, and the two-copy isolation check that replaced the cwe-1209 equations after the replay
fix) leave two kinds of gaps, which this script lists:
  * a check that was replaced or added later: every golden design and every certified-secure base design of its task
    needs a new row (a row of the check's earlier form does not count; results/deep_second.jsonl is read last, so its
    rows replace those);
  * a design that became certified-secure only under the later corrections has no rows at all for its other checks.
Rows already in results/deep_second.jsonl are not listed again (the run is resumable as well).
"""
import collections, gzip, json, os, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "analysis"))
import panel as P  # noqa: E402
from secpipe import spec as specmod  # noqa: E402
from secpipe.selftb import dkey  # noqa: E402

JOBS = ROOT / "jobs" / "deep_second_jobs.jsonl.gz"
DEEP = [ROOT / "kaggle/out/deep/results/deep.jsonl"] + [ROOT / "results" / f for f in ("deep_local.jsonl", "deep_rev3.jsonl")]
SECOND = ROOT / "results" / "deep_second.jsonl"


def cert(t):
    vs = [c["verdict"] for c in t.get("checks", [])]
    return "insecure" if "insecure" in vs else "secure" if vs and set(vs) == {"secure"} else "unknown"


def rows(paths):
    have = set()
    for p in paths:
        if p.exists():
            for l in open(p, encoding="utf-8"):
                r = json.loads(l)
                if r.get("kind") in ("golden", "design"):
                    have.add((r["kind"], r["task"], r["dk"], r["check"]))
    return have


def main():
    assert P.oracle_rev() >= 3, "run under oracle revision 3"
    later = collections.defaultdict(set)              # task -> checks replaced or added after the Kaggle deep runs
    for task, cls, name, _ in json.loads((ROOT / "specs" / "rev3_later.json").read_text(encoding="utf-8")):
        later[task].add(name)
    specs = {s["task_id"]: s for s in specmod.all_specs()}
    names = {t: [c["name"] for c in s["checks"] if c.get("strength") != "behaviour"] for t, s in specs.items()}
    for t in later:
        later[t] &= set(names[t])                      # the checks of the earlier form are behaviour now
    rel = lambda t: str(pathlib.Path(specs[t]["_path"]).relative_to(ROOT)).replace("\\", "/")
    old, new = rows(DEEP), rows([SECOND])
    need = lambda kind, t, dk, n: (kind, t, dk, n) not in new and (n in later.get(t, ()) or (kind, t, dk, n) not in old)
    jobs, why = [], collections.Counter()
    for t in sorted(later):
        todo = [n for n in names[t] if need("golden", t, "golden", n)]
        if todo:
            jobs.append((rel(t), t, "golden", "golden", "golden", None, todo)); why["golden"] += len(todo)
    seen = set()
    for label, slug, dev, params, bp, *_ in P.MODELS:
        if not (ROOT / bp).exists():
            continue
        for r in P.load(bp):
            t = r["trajectory"][0]
            if r["strategy"] != "vanilla" or not t.get("F") or cert(t) != "secure" or r["task"] not in names:
                continue
            k = (r["task"], dkey(r["task"], t["code"]))
            if k in seen:
                continue
            seen.add(k)
            todo = [n for n in names[r["task"]] if need("design", r["task"], k[1], n)]
            if todo:
                jobs.append((rel(r["task"]), r["task"], "design", slug, k[1], t["code"], todo))
                for n in todo:
                    why["design: " + ("replaced or added check" if n in later.get(r["task"], ()) else "design newly secure")] += 1
    from secpipe.deep import write_jobs
    write_jobs(jobs, JOBS)
    by_task = collections.Counter(j[1] for j in jobs)
    print(f"{len(seen)} distinct certified-secure functional base designs; {len(jobs)} jobs, "
          f"{sum(len(j[6]) for j in jobs)} checks -> {JOBS.relative_to(ROOT)}")
    for k, v in sorted(why.items()):
        print(f"   {v:5d}  {k}")
    for k, v in by_task.most_common():
        print(f"   {v:5d}  {k}")


if __name__ == "__main__":
    main()
