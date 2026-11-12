"""Ablation: property monitor + random stimulus (no formal engine).
For every mutant with a replay-confirmed narrow violation, drive the narrow harness in Icarus with
reset in cycle 1 and uniformly random inputs for N cycles (seeds 0..S-1). A violation is 'found' if
the simulation-side checker fires in any seed. Compares against the benchmark security TB (S).
Results: results/random_ablation.json"""
import json, random, pathlib, tempfile, sys
from concurrent.futures import ProcessPoolExecutor
from cases import cases
from mutate import mutants
from formal import replay, _ports

N_CYCLES, SEEDS = 1000, 3
R = pathlib.Path(__file__).parent / "results"


def rand_trace(ports, n, seed, reset_name="rst_n", active_low=True):
    rng = random.Random(seed); tr = []
    for k in range(n):
        step = {}
        for p, w in ports.items():
            if p == "clk":
                continue
            if p in ("rst_n", "rst"):
                v = (0 if k == 0 else 1) if p == "rst_n" else (1 if k == 0 else 0)
                step[p] = str(v)
            else:
                step[p] = format(rng.getrandbits(w), f"0{w}b")
        tr.append(step)
    return tr


def job(args):
    case, idx, src = args
    with tempfile.TemporaryDirectory() as td:
        mp = pathlib.Path(td) / "topmodule.v"; mp.write_text(src)
        ports = _ports(case["harness_narrow"])
        for s in range(SEEDS):
            r = replay(mp, case["harness_narrow"], rand_trace(ports, N_CYCLES, s), timeout=300)
            if r.get("confirmed"):
                return case["key"], idx, True
    return case["key"], idx, False


if __name__ == "__main__":
    fname = sys.argv[1] if len(sys.argv) > 1 else "mutants.jsonl"
    rows = [json.loads(l) for l in (R / fname).read_text().splitlines()]
    cs = {c["key"]: c for c in cases()}
    jobs = []
    for r in rows:
        if r["status"] == "evaluated" and r.get("formal_narrow") == "cex" and r.get("replay_confirmed_narrow") and r["case"] in cs:
            c = cs[r["case"]]
            jobs.append((c, r["idx"], mutants(c["golden"].read_text())[r["idx"]]["src"]))
    with ProcessPoolExecutor(2) as ex:
        found = {(k, i): f for k, i, f in ex.map(job, jobs)}
    idx = {(r["case"], r["idx"]): r for r in rows}
    out = {"n_cycles": N_CYCLES, "seeds": SEEDS, "violations": len(found)}
    for label, sel in (("all_V", lambda r: True), ("F&V", lambda r: r.get("F")), ("F&S&V (TB-missed)", lambda r: r.get("F") and r.get("S"))):
        ks = [k for k in found if sel(idx[k])]
        out[label] = {"n": len(ks), "random_found": sum(found[k] for k in ks)}
    miss_by_case = {}
    for k in found:
        r = idx[k]
        if r.get("F") and r.get("S"):
            a = miss_by_case.setdefault(k[0], [0, 0]); a[1] += 1; a[0] += found[k]
    out["TB-missed: random_found/n per case"] = {c: f"{a}/{b}" for c, (a, b) in sorted(miss_by_case.items())}
    (R / "random_ablation.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
