"""Builds the self-contained workspace in which a second author writes an independent set of specifications (N4).

  python n4/make_workspace.py D:/RTL_N4_workspace             create the workspace (the folder must not exist yet)
  python n4/make_workspace.py D:/RTL_N4_workspace --update    refresh tools, guide, examples and task folders; never
                                                               touches specs/, LOG.md or logs/

Per task, the workspace holds only what our own specifications were written from:
- the benchmark's task text, i.e. the messages that the code generators received;
- the golden design;
- the benchmark's security testbench(es);
- for HardSecBench, the security requirements listed with the task.

It holds no specification, verdict, adjudication or review of ours. The pilot is the random control sample of the
specification review (20 tasks, read from review/second_reviewer_packet.zip), so its result can be compared with both
reviewers.

The gate tool (tools/check.py, from n4/check.py) uses a copy of the harness compiler and the bounded prover, i.e.
secpipe.spec, secpipe.formal and secpipe.hdl with comments and docstrings removed. Two self-checks run after every
build:
- the copy compiles every check of our 125 specifications to exactly the harness text that secpipe produces;
- a leak scan finds none of our check names or obligation texts, and no reference to our pipeline or reviews, in the
  files the workspace adds to the benchmark files.
"""
import argparse, ast, importlib, json, pathlib, re, shutil, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
N4 = ROOT / "n4"
sys.path.insert(0, str(ROOT))
from secpipe import bench as B, spec as S  # noqa: E402

KEEP = {"hdl": {"_PORT_RE", "ports", "decl", "wire", "reg", "detect_reset"},
        "spec": {"_reset", "_asm_reset", "_defs", "_rename", "compile_check", "harness_watch"},
        "formal": {"CHK", "_yosys", "_write", "_INIT", "check", "_parse_trace", "_check_spans", "vacuity",
                   "harness_inputs", "replay"}}
LOG_MD = "# Log\n\nOne entry per task (START_HERE.md, step 2.5).\n"


def stripped(module):
    """Source of secpipe.<module> reduced to the KEEP names, without comments and docstrings."""
    tree = ast.parse((ROOT / "secpipe" / f"{module}.py").read_text(encoding="utf-8"))
    body, found = [], set()
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            body.append(node)
        elif isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in KEEP[module]:
            body.append(node); found.add(node.name)
        elif (isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
              and node.targets[0].id in KEEP[module]):
            body.append(node); found.add(node.targets[0].id)
    missing = KEEP[module] - found
    if missing:
        raise SystemExit(f"secpipe/{module}.py lacks {sorted(missing)}")
    mod = ast.Module(body=body, type_ignores=[])
    for node in ast.walk(mod):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            b = node.body
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) and isinstance(b[0].value.value, str):
                node.body = b[1:] or [ast.Pass()]
    return ast.unparse(mod).replace("SECPIPE_YOSYS", "N4_YOSYS") + "\n"


def folder(s):
    if s["bench"] == "secrtl":
        return "SR_" + s["case"].replace("/", "_")
    cwe, uuid = s["case"].split("/")
    return f"HSB_{cwe}_{uuid[:8]}"


def pilot_ids():
    z = zipfile.ZipFile(ROOT / "review" / "second_reviewer_packet.zip")
    names = sorted(n for n in z.namelist() if "/tasks/" in n and n.endswith(".md"))
    return [z.read(n).decode("utf-8").splitlines()[0].lstrip("# ").strip() for n in names]


def task_md(s, name, tbs):
    cwe = s["cwe"]
    cname = B.cwe_name(cwe)
    L = [f"# {name}", "",
         f"- Benchmark: {'SecRTL-Gen' if s['bench'] == 'secrtl' else 'HardSecBench'}",
         f"- Task id: {s['task_id']}",
         f"- CWE: {cwe}" + (f" ({cname})" if cname else ""),
         "- Golden design: topmodule.v",
         f"- Security testbench: {', '.join(tbs) if tbs else '(none)'}", "",
         "## Reference obligation", ""]
    if s["bench"] == "hsb":
        reqs = B.hsb_security_requirements(s["case"])
        L += ["The security requirements listed with the task:", ""]
        L += [f"{i}. {r}" for i, r in enumerate(reqs, 1)] if reqs else ["(none listed)"]
    else:
        L += [f"The obligation of {cwe} as the golden design (topmodule.v) and the benchmark's security testbench "
              "implement it."]
    L += ["", "## The task as the benchmark states it", "",
          "These are the messages that the code generators received.", ""]
    for m in B.Task(s).messages():
        L += [f"### {m['role']} message", "", "~~~~text", m["content"].rstrip(), "~~~~", ""]
    return "\n".join(L).rstrip() + "\n"


def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")


def build(ws, update):
    if ws.exists() and any(ws.iterdir()) and not update:
        raise SystemExit(f"{ws} exists and is not empty; use --update to refresh it (specs/, LOG.md, logs/ are kept)")
    specs = sorted(S.all_specs(), key=lambda s: s["task_id"])
    # tools
    lib = ws / "tools" / "n4lib"
    if lib.exists():
        shutil.rmtree(lib)
    for m in KEEP:
        write(lib / f"{m}.py", stripped(m))
    write(lib / "__init__.py", "")
    shutil.copyfile(ROOT / "secpipe" / "chk.vh", lib / "chk.vh")
    shutil.copyfile(N4 / "check.py", ws / "tools" / "check.py")
    # guide, brief, examples
    for f in ("GUIDE.md", "START_HERE.md"):
        shutil.copyfile(N4 / f, ws / f)
    if (ws / "examples").exists():
        shutil.rmtree(ws / "examples")
    shutil.copytree(N4 / "examples", ws / "examples")
    # tasks
    if (ws / "tasks").exists():
        shutil.rmtree(ws / "tasks")
    names = {}
    for s in specs:
        t = B.Task(s)
        name = folder(s)
        assert name not in names.values(), name
        names[s["task_id"]] = name
        d = ws / "tasks" / name
        d.mkdir(parents=True)
        shutil.copyfile(t.tb_dir / "topmodule.v", d / "topmodule.v")
        tbs = sorted(p.name for p in t.tb_dir.glob("tb_security*.v"))
        for tb in tbs:
            shutil.copyfile(t.tb_dir / tb, d / tb)
        write(d / "task.json", json.dumps({k: s[k] for k in ("task_id", "bench", "case", "cwe")}) + "\n")
        write(d / "task.md", task_md(s, name, tbs))
    pilot = [names[t] for t in pilot_ids()]
    assert len(pilot) == 20 and len(set(pilot)) == 20, pilot
    write(ws / "PILOT.txt", "\n".join(pilot) + "\n")
    write(ws / "REST.txt", "\n".join(sorted(set(names.values()) - set(pilot))) + "\n")
    for d in ("specs/custom", "logs"):
        (ws / d).mkdir(parents=True, exist_ok=True)
    if not (ws / "LOG.md").exists():
        write(ws / "LOG.md", LOG_MD)
    return specs, names


def selftest(ws, specs):
    """Every check of our specifications compiles to the same harness with the workspace copy as with secpipe."""
    sys.path.insert(0, str(ws / "tools"))
    for k in [k for k in sys.modules if k == "n4lib" or k.startswith("n4lib.")]:
        del sys.modules[k]
    n4spec = importlib.import_module("n4lib.spec")
    n, bad = 0, []
    for s in specs:
        g = B.Task(s).golden
        for c in s["checks"]:
            n += 1
            if S.compile_check(s, c, g) != n4spec.compile_check(s, c, g):
                bad.append((s["task_id"], c["name"]))
    return n, bad


def leak_scan(ws, specs):
    """Our check names, obligation texts and pipeline words in the files that the workspace adds (not the copied
    benchmark designs and testbenches)."""
    names = {c["name"] for s in specs for c in s["checks"] if "_" in c["name"]}
    nls = set()
    for s in specs:                              # our own wording only: HardSecBench obligations quote the benchmark
        nl = s.get("obligation_nl", "")
        bench_text = " ".join(B.hsb_security_requirements(s["case"])) if s["bench"] == "hsb" else ""
        bench_text += " ".join(m["content"] for m in B.Task(s).messages())
        if len(nl) >= 40 and nl[:40] not in bench_text:
            nls.add(nl[:40])
    words = re.compile(r"secpipe|RTL_Security_Research|adjudicat|revision|reviewer|\brev ?3\b|claude", re.I)
    hits = []
    for p in sorted(ws.rglob("*")):
        rel = p.relative_to(ws)
        if not p.is_file() or p.suffix == ".pyc" or rel.parts[0] in ("specs", "logs"):
            continue
        if rel.parts[0] == "tasks" and p.name not in ("task.md", "task.json"):     # copied benchmark files
            continue
        txt = p.read_text(encoding="utf-8", errors="replace")
        for nm in names:
            if re.search(rf"\b{re.escape(nm)}\b", txt):
                hits.append((p, f"check name {nm}"))
        for nl in nls:
            if nl in txt:
                hits.append((p, f"obligation text {nl!r}"))
        if p.name != "task.md":                  # benchmark prompts may use such words legitimately
            m = words.search(txt)
            if m:
                hits.append((p, f"word {m.group(0)!r}"))
    return hits


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workspace")
    ap.add_argument("--update", action="store_true")
    a = ap.parse_args()
    ws = pathlib.Path(a.workspace).resolve()
    if ws == ROOT or ROOT in ws.parents:
        raise SystemExit("the workspace must be outside the repository")
    specs, names = build(ws, a.update)
    print(f"workspace {ws}: {len(names)} tasks, pilot 20, rest {len(names) - 20}")
    n, bad = selftest(ws, specs)
    print(f"self-test: {n} checks compiled, {len(bad)} differ from secpipe" + (f": {bad[:5]}" if bad else ""))
    hits = leak_scan(ws, specs)
    print(f"leak scan: {len(hits)} hit(s)")
    for p, why in hits[:30]:
        print(f"  {p.relative_to(ws)}: {why}")
    return 1 if bad or hits else 0


if __name__ == "__main__":
    sys.exit(main())
