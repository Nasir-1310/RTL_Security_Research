"""Sensitivity of the oracle to its conventions and tools (reviewer M2; minor issues 10 and 11).

  python analysis/recheck.py     -> results/recheck.json, results/init_override.json and a text report

Input: kaggle/out/recheck-{base,rest,cwe}/results/recheck.jsonl (python -m secpipe recheck on Kaggle CPU, with the
oss-cad-suite build of December 2026; the designs were evaluated with earlier builds, see results/recheck.txt).

1. Initial state. The oracle's script optimizes the netlist before it applies the zero initial state, so a register
   that has neither a reset nor an initializer and is only ever assigned one constant is replaced by that constant from
   the first cycle; every other such register starts at zero. Every check of every golden design and of every
   certified-secure functionally correct design was re-run with arbitrary initial values (free); where that finds a
   counterexample, with the zero initial state fixed before any optimization (zero_strict), and for two-copy checks also
   with every register starting at one (one_strict). Classes of secure verdicts:
     robust          proved with arbitrary initial values (two-copy checks: proved under zero_strict and one_strict,
                     because with arbitrary values the two copies may start in different states);
     needs zero init proved only when registers without reset start at zero, the oracle's stated convention;
     artifact        a counterexample exists even under zero_strict: the verdict rested on the optimization order. Such a
                     counterexample cannot be replayed (the simulator starts these registers at x), so the check is
                     reported as unconfirmed, like every counterexample that does not replay
                     (results/init_override.json, applied by analysis/panel.load).
2. Mutants that bounded model checking found equivalent to the golden design: temporal induction, then PDR, and
   arbitrary initial values.
3. Verilator lint of every functionally correct base design, as a second opinion on gate G4.
"""
import collections, json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import panel as P  # noqa: E402
from secpipe import spec as specmod  # noqa: E402
from secpipe.selftb import dkey  # noqa: E402

KERNELS = ("recheck-base", "recheck-rest", "recheck-cwe")
OVERRIDE = P.ROOT / "results" / "init_override.json"
MULTI = ("MULTIDRIVEN", "MULTIDRIVENPROC", "BLKANDNBLK")          # Verilator: a signal with several drivers
LOOP = ("UNOPTFLAT",)                                              # Verilator: circular combinational logic


def rows():
    out = []
    for k in KERNELS:
        p = P.ROOT / "kaggle" / "out" / k / "results" / "recheck.jsonl"
        if p.exists():
            out += [dict(json.loads(l), _kernel=k) for l in open(p)]
    return out


def two_copy(specs):
    """{(task, check)}: checks whose harness has two instances of the design."""
    out = set()
    for t, s in specs.items():
        for c in s["checks"]:
            if c["template"] == "ni":
                out.add((t, c["name"]))
            elif c["template"] == "custom":
                h = (pathlib.Path(s["_path"]).parent / c["harness"]).read_text()
                if len(re.findall(r"^\s*topmodule\s+\w+\s*\(", h, re.M)) == 2:
                    out.add((t, c["name"]))
    return out


def populations():
    """{(task, dk): {population}} over the designs of every analysed file (raw records, every trajectory entry)."""
    pop = collections.defaultdict(set)
    files = []
    for label, slug, dev, params, bp, rps, v1b, v1r, rs, hint in P.MODELS:
        files += [(bp, "base"), (P.first_existing(rps), "repair"), (rs, "repair (fresh seed)"), (hint, "hint: requirement"),
                                                                        (P.CWE_HINT.get(label, ""), "hint: CWE")]
    for f, name in files:
        if not f or not (P.ROOT / f).exists():
            continue
        for l in P.lines(P.ROOT / f):
            r = json.loads(l)
            if "error" in r:
                continue
            for t in r["trajectory"]:
                if t.get("code") and t.get("F"):
                    pop[(r["task"], dkey(r["task"], t["code"]))].add(name)
    return pop


def g4_failed():
    p = P.ROOT / "results" / "g4_strict.json"
    return {(t, k) for t, v in (json.loads(p.read_text())["failed"].items() if p.exists() else []) for k in v}


def main():
    specs = {s["task_id"]: s for s in specmod.all_specs()}
    R = rows()
    num = {"kernels": sorted({r["_kernel"] for r in R}), "rows": len(R)}
    print(f"{len(R)} rows from {num['kernels']}")
    two = two_copy(specs)
    specs_tpl = {(t, c["name"]): c["template"] for t, s in specs.items() for c in s["checks"]}

    # ------------------------------------------------------------------ 1. initial state
    gold = [r for r in R if r["kind"] == "golden"]
    num["golden"] = {"checks": len({(r["task"], r["check"]) for r in gold}),
                     "free_proved": len({(r["task"], r["check"]) for r in gold if r["free"] == "proved_bmc"})}
    print(f"\ngolden designs: {num['golden']['free_proved']} of {num['golden']['checks']} checks proved with arbitrary initial values")

    def cls(r):
        if r["free"] == "proved_bmc":
            return "robust"
        if (r["task"], r["check"]) in two:
            ok = r.get("zero_strict") == "proved_bmc" and r.get("one_strict") == "proved_bmc"
            return "robust" if ok else ("needs zero init" if r.get("zero_strict") == "proved_bmc" else "artifact" if r.get("zero_strict") == "cex" else "open")
        return {"proved_bmc": "needs zero init", "cex": "artifact"}.get(r.get("zero_strict"), "open")

    bad_g4 = g4_failed()
    sec = collections.defaultdict(dict)                       # (task, dk) -> {check: class}
    for r in R:
        if r["kind"] == "design" and r["was"] == "secure" and (r["task"], r["dk"]) not in bad_g4:
            sec[(r["task"], r["dk"])][r["check"]] = cls(r)
    pop = populations()
    num["init"] = {}
    order = ("base", "repair", "repair (fresh seed)", "hint: requirement", "hint: CWE")
    print("\ncertified-secure designs re-checked (distinct designs; a design is counted in every population it occurs in):")
    for name in order:
        ds = [k for k in sec if name in pop.get(k, ())]
        if not ds:
            continue
        worst = collections.Counter(("artifact" if "artifact" in sec[k].values() else "open" if "open" in sec[k].values()
                                     else "needs zero init" if "needs zero init" in sec[k].values() else "robust") for k in ds)
        checks = collections.Counter(v for k in ds for v in sec[k].values())
        num["init"][name] = {"designs": len(ds), "designs_by_class": dict(worst), "checks": sum(checks.values()), "checks_by_class": dict(checks)}
        print(f"   {name:22s} {len(ds):6,d} designs: robust {worst['robust']:,}, needs zero init {worst['needs zero init']}, "
              f"artifact {worst['artifact']}, open {worst['open']}  ({sum(checks.values()):,} checks: {dict(checks)})")
    ds = [k for k in sec if pop.get(k)]
    worst = collections.Counter(("artifact" if "artifact" in sec[k].values() else "open" if "open" in sec[k].values()
                                 else "needs zero init" if "needs zero init" in sec[k].values() else "robust") for k in ds)
    num["init"]["all"] = {"designs": len(ds), "designs_by_class": dict(worst), "checks": sum(len(sec[k]) for k in ds),
                          "zero_init_tasks": sorted({k[0] for k in ds if "needs zero init" in sec[k].values()}),
                          "zero_init_shadow_tasks": sorted({k[0] for k in ds for c, x in sec[k].items()
                                                            if x == "needs zero init" and specs_tpl.get((k[0], c)) == "shadow"}),
                          "zero_init_templates": dict(collections.Counter(specs_tpl.get((k[0], c), "?") for k in ds for c, x in sec[k].items() if x == "needs zero init"))}
    print(f"   {'all (distinct)':22s} {len(ds):6,d} designs: {dict(worst)}; zero-init checks by template {num['init']['all']['zero_init_templates']}")
    zi = collections.Counter((k[0], c) for k, v in sec.items() for c, x in v.items() if x == "needs zero init")
    num["init"]["needs_zero_init_checks"] = {f"{t} :: {c}": n for (t, c), n in zi.most_common()}
    print("   checks that need the zero initial state, by task:", [(t[-28:], c, n) for (t, c), n in zi.most_common(8)])
    art = {}
    for (t, k), v in sec.items():
        for c, x in v.items():
            if x == "artifact":
                art.setdefault(t, {}).setdefault(k, []).append(c)
    OVERRIDE.write_text(json.dumps(art, indent=1))
    num["init"]["artifact_tasks"] = {t: len(v) for t, v in art.items()}
    print(f"   artifacts (now unconfirmed, {OVERRIDE.name}): {num['init']['artifact_tasks']}")
    unc = [r for r in R if r["kind"] == "design" and r["was"] == "unconfirmed"]
    # checks that were unconfirmed only because the replay testbench did not compile (panel._replayfix): after the fix
    # their counterexamples replay, so they are no longer unconfirmed and leave this count
    # (and those that a second counterexample confirms, panel._second_cex)
    fix, sec = P._replayfix(), P._second_cex()
    fixed = [r for r in unc if fix.get((r["task"], r["dk"]), {}).get(r["check"], "unconfirmed") != "unconfirmed"
             or r["check"] in sec.get((r["task"], r["dk"]), {})]
    unc = [r for r in unc if r not in fixed]
    num["unconfirmed"] = {"checks": len(unc), "cex_zero_strict": sum(r.get("zero_strict") == "cex" for r in unc),
                          "cex_free": sum(r["free"] == "cex" for r in unc), "replay_fixed": len(fixed)}
    print(f"\nunconfirmed checks (counterexample not replayed): {len(unc)} (and {len(fixed)} more that replay since the "
          f"replay fix or with a second counterexample); a counterexample exists under zero_strict for {num['unconfirmed']['cex_zero_strict']} "
          f"(the register values that the simulator leaves at x decide them)")

    # ------------------------------------------------------------------ 2. mutants
    mut = [r for r in R if r["kind"] == "mutant"]
    if mut:
        def mcls(r):
            if r["bmc"] == "cex":
                return "not equivalent within the bound (current build)"
            if r["induct"] == "proved" or r.get("pdr") == "pass":
                return "equivalent without a bound"
            if r.get("pdr") == "fail":
                return "not equivalent beyond the bound"
            return "open"
        c = collections.Counter(mcls(r) for r in mut)
        free = collections.Counter(r["op"] for r in mut if r["free"] == "cex" and mcls(r) == "equivalent without a bound")
        num["mutants"] = {"n": len(mut), "by_class": dict(c), "induction": sum(r["induct"] == "proved" for r in mut),
                          "pdr": sum(r["induct"] != "proved" and r.get("pdr") == "pass" for r in mut),
                          "free_cex_of_equivalent": sum(free.values()), "free_cex_ops": dict(free),
                          "free_cex_zero_literal": sum(1 for r in mut if r["free"] == "cex" and mcls(r) == "equivalent without a bound"
                                                       and re.search(r"<=\s*(\d+'[bhdo]0+|0)\s*;?\s*$", r["note"].strip())),
                          "not_equivalent": [{"task": r["task"], "idx": r["idx"], "op": r["op"], "note": r["note"], "class": mcls(r)}
                                             for r in mut if mcls(r).startswith("not")]}
        print(f"\nmutants found equivalent within the bound: {len(mut)}")
        for k, v in c.most_common():
            print(f"   {v:4d}  {k}")
        print(f"   (induction {num['mutants']['induction']}, PDR {num['mutants']['pdr']}); of the unbounded equivalent ones, "
              f"{sum(free.values())} differ from the golden design with arbitrary initial values: {dict(free)}")
        for x in num["mutants"]["not_equivalent"]:
            print(f"      {x['class']:48s} {x['task'][-34:]:36s} #{x['idx']:<3d} {x['op']:9s} deletes `{x['note']}`")

    # ------------------------------------------------------------------ 3. lint against G4
    lint = {(r["task"], r["dk"]): r for r in R if r["kind"] == "lint"}
    if lint:
        g4 = {}
        for label, slug, dev, params, bp, *_ in P.MODELS:
            if not (P.ROOT / bp).exists():
                continue
            for r in P.load(bp):
                t = r["trajectory"][0]
                if t.get("F") and t.get("code"):
                    g4.setdefault((r["task"], dkey(r["task"], t["code"])), t.get("synth") is not False)
        tab = collections.Counter()
        for k, ok in g4.items():
            L = lint.get(k)
            if L is None:
                tab[("G4 pass" if ok else "G4 fail", "not linted")] += 1
                continue
            codes = set(L["codes"])
            v = "several drivers" if codes & set(MULTI) else "loop" if codes & set(LOOP) else "clean"
            tab[("G4 pass" if ok else "G4 fail", v)] += 1
        num["lint"] = {"designs": len(g4), "linted": len([k for k in g4 if k in lint]), "table": {f"{a} | {b}": n for (a, b), n in sorted(tab.items())},
                       "errors": sum("ERROR" in r["codes"] for r in lint.values())}
        fail = sum(v for (a, b), v in tab.items() if a == "G4 fail" and b != "not linted")
        passd = sum(v for (a, b), v in tab.items() if a == "G4 pass" and b != "not linted")
        num["lint"]["g4_fail_flagged"] = tab[("G4 fail", "several drivers")] + tab[("G4 fail", "loop")]
        num["lint"]["g4_fail"] = fail
        num["lint"]["g4_pass_flagged"] = tab[("G4 pass", "several drivers")] + tab[("G4 pass", "loop")]
        num["lint"]["g4_pass"] = passd
        print(f"\nVerilator lint of {num['lint']['linted']:,} distinct functionally correct base designs (codes {MULTI} = several drivers, {LOOP} = loop):")
        for (a, b), n in sorted(tab.items()):
            print(f"   {a:8s} {b:16s} {n:6,d}")
        print(f"   G4 failures that Verilator flags: {num['lint']['g4_fail_flagged']} of {fail}; G4 passes that it flags: "
              f"{num['lint']['g4_pass_flagged']} of {passd}")
    (P.ROOT / "results" / "recheck.json").write_text(json.dumps(num, indent=1))


if __name__ == "__main__":
    main()
