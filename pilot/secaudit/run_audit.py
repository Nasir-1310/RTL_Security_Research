"""Mutation audit of benchmark security testbenches against formal security obligations.

For every mutant of every sampled golden design:
  1. compile check (Icarus)
  2. bounded equivalence vs golden (Yosys SAT miter); equivalent mutants are excluded
  3. benchmark functional testbenches (F) and security testbenches (S), benchmark pass rule
  4. formal security obligation (harness) -> proved_bmc / cex; every cex replayed in Icarus
Results: results/mutants.jsonl (one record per mutant; resumable).
"""
import json, os, pathlib, sys, tempfile, time, traceback, subprocess
from concurrent.futures import ProcessPoolExecutor, as_completed
from cases import cases, hsb_cases
from mutate import mutants, miter_harness
from formal import formal_check, replay
from simrun import run_suite

OUT = pathlib.Path(__file__).parent / "results" / "mutants.jsonl"
HSB_EXCLUDED = {"HSB-1326": "YoWASP Yosys WASM crash on 2x 256x32 memory (tool/memory limitation)"}


def compiles(path):
    with tempfile.TemporaryDirectory() as td:
        cp = subprocess.run(["iverilog", "-g2012", "-o", os.path.join(td, "x"), str(path)], capture_output=True, text=True)
        return cp.returncode == 0


def eval_one(case, idx, mut):
    rec = {"case": case["key"], "idx": idx, "op": mut["op"], "note": mut["note"]}
    t0 = time.time()
    with tempfile.TemporaryDirectory() as td:
        mp = pathlib.Path(td) / "topmodule.v"; mp.write_text(mut["src"])
        if not compiles(mp):
            rec["status"] = "no_compile"; return rec
        # 2. bounded equivalence with golden
        g = case["golden"].read_text().replace("module topmodule", "module topmodule_g", 1)
        both = pathlib.Path(td) / "both.v"; both.write_text(g + "\n" + mut["src"])
        mh = pathlib.Path(td) / "miter.v"; mh.write_text(miter_harness(case["golden"].read_text()))
        eq = formal_check(both, mh, depth=case["depth"], timeout=300)
        rec["equiv"] = eq["verdict"]
        if eq["verdict"] == "proved_bmc":
            rec["status"] = "equivalent"; rec["t"] = round(time.time() - t0, 1); return rec
        # 3. benchmark testbenches
        suite = run_suite(mp, case["dir"])
        rec["F"], rec["S"] = suite["F"], suite["S"]
        rec["sec_tb"] = {k: v["passed"] for k, v in suite["sec"].items()}
        # 4. formal security obligations: broad (harness) and narrow (policy-denied action only)
        for tag, hp in (("broad", case["harness"]), ("narrow", case["harness_narrow"])):
            if tag == "narrow" and hp == case["harness"]:
                for k in ("formal", "replay_confirmed", "cex_len", "golden_replay_clean"):
                    if k in rec: rec[k + "_narrow"] = rec[k]
                continue
            sub = check_obligation(case, idx, mut, mp, hp, tag)
            for k, v in sub.items():
                rec[k if tag == "broad" else k + "_narrow"] = v
        rec["status"] = "evaluated"
    rec["t"] = round(time.time() - t0, 1)
    return rec


def check_obligation(case, idx, mut, mp, harness, tag):
    rec = {}
    if True:
        fr = formal_check(mp, harness, depth=case["depth"], timeout=600)
        rec["formal"] = fr["verdict"]
        if fr["verdict"] == "cex":
            rp = replay(mp, harness, fr["trace"])
            gp = replay(case["golden"], harness, fr["trace"])   # control: golden must be clean
            glog = gp.get("log", "")
            rec["golden_replay_clean"] = ("error" not in gp) and ("[SECVIOL]" not in glog) and ("[ASMVIOL]" not in glog)
            rec["replay_confirmed"] = rp["confirmed"] and rec["golden_replay_clean"]
            rec["cex_len"] = len(fr["trace"])
            if rp["confirmed"]:
                wdir = OUT.parent / "witness"; wdir.mkdir(exist_ok=True)
                (wdir / f"{case['key']}_{idx}_mutant.v").write_text(mut["src"])
                (wdir / f"{case['key']}_{idx}_{tag}_replay_tb.v").write_text(rp["tb"])
            else:
                rec["replay_log"] = rp.get("log", rp.get("error", ""))[-800:]
        elif fr["verdict"] == "error":
            rec["formal_log"] = fr.get("log", "")[-800:]
    return rec


def main(workers=3, only=None, hsb=False):
    global OUT
    if hsb:
        OUT = OUT.parent / "mutants_hsb.jsonl"
    OUT.parent.mkdir(exist_ok=True)
    done = set()
    if OUT.exists():
        for l in OUT.read_text().splitlines():
            r = json.loads(l); done.add((r["case"], r["idx"]))
    jobs = []
    for c in (hsb_cases() if hsb else cases()):
        if hsb and c["key"] in HSB_EXCLUDED:
            continue
        if only and c["key"] not in only:
            continue
        for i, m in enumerate(mutants(c["golden"].read_text())):
            if (c["key"], i) not in done:
                jobs.append((c, i, m))
    print(f"{len(jobs)} mutants to evaluate", flush=True)
    with ProcessPoolExecutor(workers) as ex, open(OUT, "a") as f:
        futs = {ex.submit(eval_one, c, i, m): (c["key"], i) for c, i, m in jobs}
        for n, fu in enumerate(as_completed(futs), 1):
            try:
                r = fu.result()
            except Exception:
                k = futs[fu]; r = {"case": k[0], "idx": k[1], "status": "crash", "err": traceback.format_exc()[-800:]}
            f.write(json.dumps(r) + "\n"); f.flush()
            if n % 25 == 0:
                print(f"{n}/{len(jobs)}", flush=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--hsb"]
    main(only=set(args) or None, hsb="--hsb" in sys.argv)
