"""Kaggle CPU kernel: validate every oracle (gates G1-G3) and run the security mutation audit (experiment E1)."""
import glob, json, os, shutil, subprocess, sys, time, urllib.request, zipfile

CFG = __CFG__
T0 = time.time()
WORK, TMP = "/kaggle/working", "/tmp/secaudit"
os.makedirs(TMP, exist_ok=True)
os.makedirs(f"{WORK}/results", exist_ok=True)


def say(*a):
    print(f"[{(time.time() - T0) / 60:7.1f} min]", *a, flush=True)


def sh(cmd, check=True, **kw):
    say("$", cmd)
    return subprocess.run(cmd, shell=True, check=check, **kw)


proj = None
for z in glob.glob("/kaggle/input/**/secaudit_bundle.bin", recursive=True) + glob.glob("/kaggle/input/**/secaudit_lab_bundle.zip", recursive=True):   # .bin = zip that Kaggle does not unpack
    zipfile.ZipFile(z).extractall(TMP)
    proj = f"{TMP}/RTL_SecAudit"
    break
if proj is None:
    for d in glob.glob("/kaggle/input/**/secpipe", recursive=True):
        shutil.copytree(os.path.dirname(d), f"{TMP}/RTL_SecAudit", dirs_exist_ok=True)
        proj = f"{TMP}/RTL_SecAudit"
        break
assert proj, "project bundle not found"
want = f"{proj}/external/HardSecBench/data/HardSecBench_Data"
hz = want + ".zip"
if os.path.isfile(hz):
    zipfile.ZipFile(hz).extractall(os.path.dirname(hz))
found = glob.glob(f"{proj}/external/HardSecBench/data/**/result_filtered.json", recursive=True)
assert found, "HardSecBench data not found"
if os.path.dirname(found[0]) != want:
    shutil.move(os.path.dirname(found[0]), want + "_flat")
    shutil.rmtree(want, ignore_errors=True)
    shutil.move(want + "_flat", want)
sh(f"chmod -R u+w {proj}")

rel = json.load(urllib.request.urlopen("https://api.github.com/repos/YosysHQ/oss-cad-suite-build/releases/latest"))
url = [a["browser_download_url"] for a in rel["assets"] if "linux-x64" in a["name"] and a["name"].endswith(".tgz")][0]
sh(f"curl -fsSL '{url}' -o {TMP}/oss.tgz && tar xzf {TMP}/oss.tgz -C {TMP} && rm {TMP}/oss.tgz")
os.environ["PATH"] = f"{TMP}/oss-cad-suite/bin:" + os.environ["PATH"]
os.environ["SECPIPE_YOSYS"] = "yosys"
sh("yosys -V | head -1; iverilog -V 2>&1 | head -1; nproc")
sh(f"{sys.executable} -m pip install -q pyyaml", check=False)

if CFG.get("mode") == "reeval":
    os.environ["SECPIPE_DEADLINE"] = str(T0 + CFG["budget_h"] * 3600)
    gens = sorted(g for g in glob.glob("/kaggle/input/**/gen_*.jsonl", recursive=True) if CFG.get("match", "") in os.path.basename(g))
    say("generation files:", gens)
    for g in gens:
        name = os.path.basename(g).replace("gen_", "full_")
        cache = f"{WORK}/results/{name}.cache"
        with open(cache, "w") as cf:                       # merge the caches of all attached re-evaluation kernels
            for prev in sorted(glob.glob(f"/kaggle/input/**/{name}.cache", recursive=True)):
                cf.write(open(prev).read())
        sh(f"cd {proj} && {sys.executable} -m secpipe reeval --in {g} --out {WORK}/results/{name} --cache {cache} --workers {CFG['workers']} 2>&1 | tail -5", check=False)
    say("DONE")
    raise SystemExit(0)
if CFG.get("mode") == "patch3":
    # specification revision 3: re-run the weakened checks where the revision-2 verdict was not secure and run the
    # added checks (python -m secpipe patch3) on one shard of the frozen job list in the bundle; attach the same
    # kernel's earlier output with --prev to resume
    os.environ["SECPIPE_DEADLINE"] = str(T0 + CFG["budget_h"] * 3600)
    kind = CFG.get("kind", "rev3")                    # rev3: revision-3 verdicts; lag3: latency sensitivity
    outp = f"{WORK}/results/{kind}_checks_{CFG['shard'].replace('/', 'of')}.jsonl"
    for prev in glob.glob(f"/kaggle/input/**/{os.path.basename(outp)}", recursive=True):
        if not os.path.exists(outp):
            shutil.copy(prev, outp)
            say("resuming from", prev)
    sh(f"cd {proj} && {sys.executable} -m secpipe patch3 --files {proj}/jobs/{kind}_jobs.jsonl.gz --out {outp} "
       f"--workers {CFG['workers']} --shard {CFG['shard']} > {outp}.log 2>&1", check=False)
    sh(f"tail -5 {outp}.log; wc -l {outp}", check=False)
    say("DONE")
    raise SystemExit(0)
if CFG.get("mode") == "n4":
    # N4, the second specification set (n4/evaluate.py run) on one shard of a frozen job list in the bundle; attach
    # the same kernel's earlier output with --prev to resume
    os.environ["SECPIPE_DEADLINE"] = str(T0 + CFG["budget_h"] * 3600)
    outp = f"{WORK}/results/{CFG['out']}_{CFG['shard'].replace('/', 'of')}.jsonl"
    for prev in glob.glob(f"/kaggle/input/**/{os.path.basename(outp)}", recursive=True):
        if not os.path.exists(outp):
            shutil.copy(prev, outp)
            say("resuming from", prev)
    sh(f"cd {proj} && {sys.executable} n4/evaluate.py run --jobs {CFG['jobs']} --out {outp} "
       f"--workers {CFG['workers']} --shard {CFG['shard']} > {outp}.log 2>&1", check=False)
    sh(f"tail -5 {outp}.log; wc -l {outp}", check=False)
    say("DONE")
    raise SystemExit(0)
if CFG.get("mode") == "monitor":
    # the oracle's property monitors on the benchmark's own stimuli (python -m secpipe monitor), on every functionally
    # correct base design with a verdict, one shard per kernel. The monitors are those of the witness tests, i.e. of
    # specification revision 2 (jobs/specs_rev2.tar.gz). Attach the base-evaluation kernels (v3-*-base).
    sh(f"cd {proj} && rm -rf specs && tar xzf jobs/specs_rev2.tar.gz && ls specs | head")
    uniq = {}
    for p in sorted(glob.glob("/kaggle/input/**/full_*_base.jsonl", recursive=True)):
        uniq.setdefault(os.path.basename(p), p)
    bases = list(uniq.values())
    say("base files:", bases)
    outp = f"{WORK}/results/monitor_{CFG['shard'].replace('/', 'of')}.jsonl"
    sh(f"cd {proj} && {sys.executable} -m secpipe monitor --base {' '.join(bases)} --out {outp} --workers {CFG['workers']} "
       f"--all-functional --shard {CFG['shard']} > {outp}.log 2>&1", check=False)
    sh(f"tail -5 {outp}.log; wc -l {outp}", check=False)
    say("DONE")
    raise SystemExit(0)
if CFG.get("mode") == "deepjobs":
    # bound adequacy for specification revision 3: doubled bound, temporal induction and PDR for the checks that
    # revision 3 added and the designs that it made certified-secure (frozen job list in the bundle)
    os.environ["SECPIPE_DEADLINE"] = str(T0 + CFG["budget_h"] * 3600)
    outp = f"{WORK}/results/{CFG['out']}"
    for prev in glob.glob(f"/kaggle/input/**/{CFG['out']}", recursive=True):
        if not os.path.exists(outp):
            shutil.copy(prev, outp)
            say("resuming from", prev)
    sh("which sby yosys-abc; sby --version", check=False)
    sh(f"cd {proj} && {sys.executable} -m secpipe deep --jobs {proj}/{CFG['jobs']} --out {outp} --workers {CFG['workers']} "
       f"> {outp}.log 2>&1", check=False)
    sh(f"tail -5 {outp}.log; wc -l {outp}", check=False)
    say("DONE")
    raise SystemExit(0)
if CFG.get("mode") == "recheck":
    # the oracle's conventions: secure verdicts under other initial states, equivalent mutants by induction, and
    # Verilator's lint as a second opinion on gate G4 (python -m secpipe recheck). Attach the evaluation kernels.
    os.environ["SECPIPE_DEADLINE"] = str(T0 + CFG["budget_h"] * 3600)
    files = sorted(glob.glob("/kaggle/input/**/full_*.jsonl", recursive=True))
    say("design files:", files)
    outp = f"{WORK}/results/recheck.jsonl"
    for prev in glob.glob("/kaggle/input/**/recheck.jsonl", recursive=True):
        if not os.path.exists(outp):
            shutil.copy(prev, outp)
            say("resuming from", prev)
    sh("which verilator verilator_bin sby; verilator_bin --version", check=False)
    cmd = (f"-m secpipe recheck --files {' '.join(files)} --out {outp} --mutants {proj}/specs/equiv_mutants.json "
           f"--workers {CFG['workers']} --parts {CFG.get('parts', 'init,mutants,lint')}"
           + (f" --limit {CFG['limit']}" if CFG.get("limit") else ""))
    sh(f"cd {proj} && {sys.executable} {cmd} > {outp}.log 2>&1", check=False)
    sh(f"tail -5 {outp}.log; wc -l {outp}", check=False)
    say("DONE")
    raise SystemExit(0)
if CFG.get("mode") in ("witness", "tbx", "deep"):
    # witness: mining + amplified-testbench matrix + minimal counterexample depth; tbx: model-written testbenches on all
    # designs; deep: doubled bound, temporal induction and PDR. Inputs are the attached kernels' output files.
    os.environ["SECPIPE_DEADLINE"] = str(T0 + CFG["budget_h"] * 3600)

    def inputs(pattern):
        uniq = {}
        for p in sorted(glob.glob(f"/kaggle/input/**/{pattern}", recursive=True)):
            uniq.setdefault(os.path.basename(p), p)          # several attached kernels may carry the same file
        return list(uniq.values())
    bases = inputs("full_*_base.jsonl")
    say("base files:", bases)
    name = {"witness": "witness.jsonl", "tbx": "tbx.jsonl", "deep": "deep.jsonl"}[CFG["mode"]]
    outp = f"{WORK}/results/{name}"
    for prev in glob.glob(f"/kaggle/input/**/{name}", recursive=True):
        if not os.path.exists(outp):
            shutil.copy(prev, outp)
            say("resuming from", prev)
    if CFG["mode"] == "witness":
        cmd = f"-m secpipe witness --base {' '.join(bases)} --out {outp} --mine '{CFG.get('mine', '')}' --workers {CFG['workers']}"
    elif CFG["mode"] == "tbx":
        tbs = inputs("tbgen_*.jsonl")
        say("testbench files:", tbs)
        cmd = f"-m secpipe tbx --tb {' '.join(tbs)} --designs {' '.join(bases)} --out {outp} --workers {CFG['workers']}"
    else:
        sh("which sby yosys-abc; sby --version", check=False)
        cmd = (f"-m secpipe deep --base {' '.join(bases)} --out {outp} --sample {CFG['sample']} --workers {CFG['workers']}"
               + (f" --limit {CFG['limit']}" if CFG.get("limit") else ""))
    sh(f"cd {proj} && {sys.executable} {cmd} > {outp}.log 2>&1", check=False)
    sh(f"tail -5 {outp}.log; wc -l {outp}", check=False)
    say("DONE")
    raise SystemExit(0)
sh(f"cd {proj} && {sys.executable} analysis/validate_some.py all > {WORK}/results/validate.txt 2>&1", check=False)
sh(f"grep -c '^OK' {WORK}/results/validate.txt; grep -v '^OK' {WORK}/results/validate.txt | head -60", check=False)

out = f"{proj}/results/{CFG['out']}"
os.makedirs(os.path.dirname(out), exist_ok=True)
for prev in glob.glob(f"/kaggle/input/**/{CFG['out']}", recursive=True):
    shutil.copy(prev, out)
    say("resuming from", prev)
p = subprocess.Popen(f"cd {proj} && {sys.executable} -m secpipe audit --out {out} --workers {CFG['workers']} "
                     f"--min-rev {CFG.get('min_rev', 0)} > {out}.log 2>&1", shell=True)
last = 0
while p.poll() is None:
    time.sleep(30)
    if time.time() - T0 > CFG["budget_h"] * 3600:
        say("time budget reached; stopping audit (resumable)")
        sh("pkill -f 'secpipe audit'", check=False)
        break
    if time.time() - last > 900:
        last = time.time()
        sh(f"tail -1 {out}.log", check=False)
for f in (out, out + ".log"):
    if os.path.exists(f):
        shutil.copy(f, f"{WORK}/results/")
shutil.copy(f"{WORK}/results/validate.txt", f"{WORK}/results/validate_{CFG['out']}.txt")
sh(f"cd {proj} && {sys.executable} -m secpipe audit-summary {out}", check=False)
say("DONE")
