"""Second counterexamples for unconfirmed checks (CPU only; append-only and resumable).

  python -m secpipe second_cex --files jobs/second_cex_jobs.jsonl.gz --out results/second_cex_checks.jsonl [--workers 4]

A check is unconfirmed when the counterexample that bounded model checking returned does not replay in the simulator, or
the golden design is not clean on it. That says nothing about other stimuli: the independent reviewer found a design
whose replayed counterexample of one check visibly violates another check whose own counterexample did not replay
(HardSecBench cwe-1244), and asked us to look for another counterexample instead of leaving the check unconfirmed.
For every unconfirmed check of a functionally correct design we therefore try further stimuli:

  other   the counterexamples of the design's other checks (cross-replay), when they drive every input of the harness
          (a two-copy harness whose secret x a stimulus drives as one input x gets x in both copies, see _fit);
  bmc@k   the counterexamples that bounded model checking returns at the shorter bounds k in BOUNDS;
  self    the check's own counterexample at the oracle's bound, re-run.

A stimulus confirms the check exactly as in the oracle (secpipe.oracle): the check fires on the design in Icarus without
breaking an assumption, and the golden design is clean on the same stimulus. Otherwise the check stays unconfirmed.
Typical cause of a counterexample that does not replay: a design that clocks its registers with an input other than the
harness clock (cwe-1244: tck_in). The solver steps every register in every cycle, the simulator only at the edges of
that input, so the solver's stimulus need not toggle it; the counterexample of another check may.

Checks are compiled from the current specifications (revision 3 where a task has one). analysis/panel.py applies the
rows (with the replay-fix rows, panel._replayfix) to every record whose check is the same as in the current
specification. Rows: {"task", "dk", "check", "verdict": insecure|unconfirmed|error, "source", "tried", "seconds"}.
"""
import gzip, json, pathlib, time, traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from . import spec as specmod

BOUNDS = (4, 8, 12, 16)


def write_jobs(todo, path):
    """todo: {(task, dk): (code, {check, ...})} -> a gzipped JSON-lines job list (with the design code)."""
    with gzip.open(path, "wt", encoding="utf-8") as f:
        for (task, dk), (code, need) in sorted(todo.items()):
            f.write(json.dumps({"task": task, "dk": dk, "code": code, "need": sorted(need)}) + "\n")
    print(f"{len(todo)} designs, {sum(len(v[1]) for v in todo.values())} checks -> {path}")


def _fit(trace, ports):
    """The stimulus `trace` for a harness with input ports `ports`, or None if it does not drive them all. A two-copy
    harness has an input x_a, x_b for each secret x; a stimulus that drives a single x (from a harness in which x is
    not secret) gives both copies the same value, a special case of what the two-copy harness allows."""
    if not trace:
        return None
    out = []
    for step in trace:
        st = dict(step)
        for p in ports:
            if p not in st and p[-2:] in ("_a", "_b") and p[:-2] in st:
                st[p] = st[p[:-2]]
        if not all(p in st for p in ports):
            return None
        out.append(st)
    return out


def _run(task, dk, spec_path, code, need):
    from . import formal
    from .oracle import Oracle
    t0 = time.time()
    try:
        o = Oracle(specmod.load(spec_path))
        by = {c["name"]: c for c in o.checks}
        own, other = {}, []
        for c in o.checks:                               # the counterexamples of every check of the design
            r = formal.check(code, c["harness"], o.depth)
            if r["verdict"] == "cex":
                (own.__setitem__(c["name"], r["trace"]) if c["name"] in need else None)
                other.append((c["name"], r["trace"]))
        rows = []
        for n in need:
            c = by.get(n)
            if c is None:
                rows.append({"task": task, "dk": dk, "check": n, "verdict": "error", "err": "not in the current specification"})
                continue
            ports = [p for p in formal.harness_inputs(c["harness"]) if p != "clk"]
            cands = [("self", own[n])] if n in own else []
            cands += [(s, tr) for s, tr in other if s != n]
            for k in BOUNDS:
                r = formal.check(code, c["harness"], k)
                if r["verdict"] == "cex":
                    cands.append((f"bmc@{k}", r["trace"]))
            verdict, src, tried = ("unconfirmed" if n in own else "secure_now"), None, 0
            for s, tr in cands:
                tr = _fit(tr, ports)
                if tr is None:
                    continue                             # a stimulus must drive every input of the harness
                tried += 1
                rp = formal.replay(code, c["harness"], tr, watch=c["watch"])
                if not rp.get("violated") or rp.get("assume_broken") or "error" in rp:
                    continue
                gp = formal.replay(o.task.golden, c["harness"], tr, watch=c["watch"])
                if gp.get("violated") or gp.get("assume_broken") or "error" in gp:
                    continue
                verdict, src = "insecure", s
                break
            rows.append({"task": task, "dk": dk, "check": n, "verdict": verdict, "source": src, "tried": tried,
                         "seconds": round(time.time() - t0, 1)})
        return rows
    except Exception:
        return [{"task": task, "dk": dk, "check": n, "verdict": "error", "err": traceback.format_exc()[-600:]} for n in need]


def run(jobs_path, out, workers=4, limit=0):
    specs = {s["task_id"]: s["_path"] for s in specmod.all_specs()}
    todo = []
    with gzip.open(jobs_path, "rt", encoding="utf-8") as f:
        for l in f:
            d = json.loads(l)
            todo.append((d["task"], d["dk"], specs[d["task"]], d["code"], d["need"]))
    outp = pathlib.Path(out)
    done = set()
    if outp.exists():
        for l in outp.read_text(encoding="utf-8").splitlines():
            d = json.loads(l)
            if d.get("verdict") != "error":
                done.add((d["task"], d["dk"], d["check"]))
    work = [(t, dk, sp, code, [n for n in need if (t, dk, n) not in done]) for t, dk, sp, code, need in todo]
    work = [w for w in work if w[4]][: limit or None]
    print(f"{len(todo)} designs in the job list; {len(work)} still to do", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(workers) as ex, open(outp, "a", encoding="utf-8") as f:
        futs = [ex.submit(_run, *w) for w in work]
        for i, fu in enumerate(as_completed(futs), 1):
            for r in fu.result():
                f.write(json.dumps(r) + "\n")
            f.flush()
            if i % 25 == 0:
                print(f"{i}/{len(work)} designs, {time.time() - t0:.0f}s", flush=True)
    print("done", flush=True)
