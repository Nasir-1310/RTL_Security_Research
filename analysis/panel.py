"""Model panel: selection (E2), base-rate decomposition, and repair (E3 and the pass/fail arms) for every model whose
fully evaluated files exist. Every interval is a 95% task-clustered percentile bootstrap (2,000 resamples) and uses the
same resampling draws as analysis/paper_stats.py, so single-model numbers agree with the earlier scripts.

  python analysis/panel.py            -> results/panel_numbers.json and a text report on stdout

Definitions (as in paper_stats.py): certifier C(x) = insecure if any check is replay-confirmed insecure, secure if
every check is secure, otherwise unknown. V1 = benchmark testbenches (F and S); V5 = F and the stated-obligation
(narrow) proof; VA = F and the family-A proof, judged on family B.
"""
import collections, functools, itertools, json, math, os, pathlib, random, statistics, sys, time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from paper_stats import cert, v1, v5, va  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
B = 2000
NS = (1, 2, 4, 8, 16, 32, 64, 128)
O = "kaggle/out/"


def first_existing(paths):
    """First path that exists and is not empty (an interrupted download leaves an empty file)."""
    return next((p for p in paths if (ROOT / p).exists() and (ROOT / p).stat().st_size > 0), None)


CWE_HINT = {}      # label -> base samples with the CWE named in the prompt (HardSecBench hint level 2; kernel v2-<key>-cwe)


def _m(label, key, slug, dev, params, v1_base, v1_rep=(), rep=()):
    """Files of one model. `base`/`rep`: fully evaluated with the adjudicated oracle (revision 2; the v3-* kernels add
    the cwe-1222 check, the v2-* kernels are the same evaluation without it); `v1_*`: the same designs under the first
    oracle, kept for the sensitivity analysis (analysis/validity.py); `rs`: the repair arms with a fresh seed per round
    and the amplified arm (kernel rs-<key>); `hint`: base samples with the security requirement in the prompt."""
    base = first_existing([f"{O}{v}-{key}-base/results/full_{slug}_base.jsonl" for v in ("v3", "v2")]) or f"{O}v2-{key}-base/results/full_{slug}_base.jsonl"
    rs = first_existing([f"{O}{v}-{key}-rep/results/full_{slug}_repair.jsonl" for v in ("rs3", "rs")]) or f"{O}rs-{key}-rep/results/full_{slug}_repair.jsonl"
    CWE_HINT[label] = f"{O}v2-{key}-cwe/results/full_{slug}_cwe_hint.jsonl"
    return (label, slug, dev, params, base,
            [f"{O}{d}/results/full_{slug}_repair.jsonl" for d in [f"v3-{key}-rep"] + list(rep)], v1_base, list(v1_rep), rs,
            first_existing([f"{O}{v}-{key}-hint/results/full_{slug}_hint.jsonl" for v in ("v3", "v2")]) or f"{O}v2-{key}-hint/results/full_{slug}_hint.jsonl")


MODELS = [  # label, slug, developer, parameters (billions), base file, repair files in order of preference, v1 files, hinted base file
    _m("Qwen3-Coder-30B", "q3coder30", "qwen3-coder-30b-a3b", "Alibaba", 30.5, O + "q3c-base/results/full_qwen3-coder-30b-a3b_base.jsonl",
       [O + "reeval3-q3c-rep/results/full_qwen3-coder-30b-a3b_repair.jsonl"], rep=["reeval4-q3c-rep", "v2-q3coder30-rep"]),
    _m("Qwen3-14B", "q3-14", "qwen3-14b", "Alibaba", 14.8, O + "q314-base/results/full_qwen3-14b_base.jsonl",
       [O + "reeval3-q314-rep/results/full_qwen3-14b_repair.jsonl"], rep=["reeval4-q314-rep", "v2-q3-14-rep"]),
    _m("Qwen3.5-9B", "q35-9", "qwen3.5-9b", "Alibaba", 9, O + "reeval-q35-9-base/results/full_qwen3.5-9b_base.jsonl"),
    _m("Qwen3.5-4B", "q35-4", "qwen3.5-4b", "Alibaba", 4, O + "reeval-q35-4-base/results/full_qwen3.5-4b_base.jsonl"),
    _m("Devstral-Small-2-24B", "devstral2", "devstral-small-2-24b", "Mistral", 24, O + "reeval-devstral2-base/results/full_devstral-small-2-24b_base.jsonl",
       [O + "reeval2-devstral2-rep/results/full_devstral-small-2-24b_repair.jsonl"], rep=["reeval3-devstral2-rep", "v2-devstral2-rep"]),
    _m("Seed-Coder-8B", "seedcoder8", "seed-coder-8b", "ByteDance", 8, O + "reeval-seedcoder8-base/results/full_seed-coder-8b_base.jsonl",
       [O + "reeval-seedcoder8-rep/results/full_seed-coder-8b_repair.jsonl"], rep=["reeval3-seedcoder8-rep", "v2-seedcoder8-rep"]),
    _m("Granite-4.2-8B", "granite42-8", "granite-4.2-8b", "IBM", 8, O + "reeval-granite42-8-base/results/full_granite-4.2-8b_base.jsonl"),
    _m("Phi-4-14B", "phi4-14", "phi-4-14b", "Microsoft", 14.7, O + "reeval-phi4-14-base/results/full_phi-4-14b_base.jsonl"),
    _m("OLMo-3-7B", "olmo3-7", "olmo-3-7b", "AI2", 7, O + "reeval-olmo3-7-base/results/full_olmo-3-7b_base.jsonl"),
]
MIN_F = 200          # models with fewer functionally correct designs are reported but not analysed further (OLMo-3)
VERIFIERS = {        # name -> (accept, bad, known)
    "V1": (v1, lambda t: cert(t) == "insecure", lambda t: cert(t) != "unknown"),
    "V5": (v5, lambda t: cert(t) == "insecure", lambda t: cert(t) != "unknown"),
    "VA": (va, lambda t: t.get("formal_pb") == "insecure", lambda t: t.get("formal_pb") in ("secure", "insecure")),
}
ARMS = {"tb_feedback": "V1", "tb_passfail": "V1", "tb_scalar": "V1", "cex_trace_only": "V5", "cex_pa": "VA",
        # the same testbench arms with a fresh sampling seed in every repair round
        "tb_feedback_rs": "V1", "tb_passfail_rs": "V1", "tb_scalar_rs": "V1"}
BATCH = 8            # repair branches were run in batches of eight samples (0-7, 8-15)


@functools.lru_cache(None)
def _strict_g4():
    """Designs that fail the strict form of gate G4 (analysis/g4_strict.py): {task: set(dkey)}."""
    p = ROOT / "results" / "g4_strict.json"
    if not p.exists():
        return {}
    return {t: set(v) for t, v in json.loads(p.read_text())["failed"].items()}


def lines(path, tries=5):
    """Lines of a text file. Reads of large files on this machine occasionally fail with EINVAL (errno 22); retry."""
    for i in range(tries):
        try:
            with open(path, encoding="utf-8") as f:
                return f.read().splitlines()
        except OSError as e:
            if e.errno != 22 or i == tries - 1:
                raise
            time.sleep(2 + 2 * i)


@functools.lru_cache(None)
def _init_override():
    """Secure verdicts that rested on the order of optimization and zero initialization (analysis/recheck.py):
    {task: {dkey: [checks]}}; these checks are unconfirmed, as a counterexample that does not replay is."""
    p = ROOT / "results" / "init_override.json"
    return json.loads(p.read_text()) if p.exists() else {}


@functools.lru_cache(None)
def _replayfix():
    """Checks whose counterexample was unconfirmed only because the replay testbench did not compile: until 2026-12-07
    secpipe.formal.harness_inputs read an input named reg_write as `reg _write`, which hit one task (HardSecBench
    cwe-1209, the only harness with such an input). Every unconfirmed check of its functionally correct designs was re-run
    with the fixed replay (jobs/replayfix_jobs.jsonl.gz -> results/replayfix_checks.jsonl, python -m secpipe patch3).
    The specification of that task was never revised, so the rows hold for the records of every oracle revision.
    -> {(task, dk): {check: verdict}}"""
    p = ROOT / "results" / "replayfix_checks.jsonl"
    out = {}
    for l in (lines(p) if p.exists() else []):
        d = json.loads(l)
        if d["verdict"] != "error":
            out.setdefault((d["task"], d["dk"]), {})[d["check"]] = d["verdict"]
    return out


REPLAYFIX = collections.Counter()      # checks whose unconfirmed verdict the replay fix replaced, by new verdict


@functools.lru_cache(None)
def _second_cex():
    """Unconfirmed checks that another counterexample confirms (secpipe/second_cex.py: cross-replay of the counterexamples
    of the design's other checks, and bounded model checking at shorter bounds; results/second_cex_checks.jsonl):
    {(task, dk): {check: source of the confirming stimulus}}. The rows come from the current specifications, so they
    apply to a record whose check is that of the current specification: a revision-3 record, a revision-2 record of a
    check that revision 3 left unchanged, or a first-oracle record of a task that no revision changed."""
    p = ROOT / "results" / "second_cex_checks.jsonl"
    out = {}
    for l in (lines(p) if p.exists() else []):
        d = json.loads(l)
        if d["verdict"] == "insecure":
            out.setdefault((d["task"], d["dk"]), {})[d["check"]] = d["source"]
    return out


@functools.lru_cache(None)
def _unrevised():
    """Tasks whose specification no revision changed."""
    from secpipe import spec as S
    return frozenset(s["task_id"] for s in S.all_specs() if not s.get("rev"))


SECOND_CEX = collections.Counter()     # checks confirmed by a second counterexample, by source kind


def _summaries(t, all_keys=False):
    """Recompute the per-strength and per-family summaries of a design after a verdict changed (as secpipe.oracle does).
    all_keys: also add summaries for strengths or families that the design had no check of, and drop empty ones."""
    for key, sel in ([(f"formal_{s}", lambda c, s=s: c["strength"] == s) for s in ("narrow", "broad", "path")]
                     + [(f"formal_p{f.lower()}", lambda c, f=f: c.get("family") == f) for f in ("A", "B")]):
        vs = {c["verdict"] for c in t["checks"] if sel(c)}
        if vs and (key in t or all_keys):
            t[key] = ("insecure" if "insecure" in vs else "secure" if vs == {"secure"} else "vacuous" if "vacuous" in vs else "unknown")
        elif not vs and all_keys:
            t.pop(key, None)


def oracle_rev():
    """Oracle revision of the analyses: 3 (the default once revision-3 verdicts exist, secpipe/patch3.py) or 2
    (SECPIPE_ORACLE_REV=2: the oracle before the independent expert review, kept as a sensitivity analysis)."""
    env = os.environ.get("SECPIPE_ORACLE_REV")
    if env:
        return int(env)
    return 3 if any((ROOT / "results").glob("rev3_checks*.jsonl")) else 2


REV3_MISSING = collections.Counter()      # (task, check) -> designs whose revision-3 verdict is missing (patch incomplete)


@functools.lru_cache(None)
def _rev3():
    """(verdict rows {(task, dk): {check: row}}, changes {task: {check: weaker|added|dropped}}, live checks per task)."""
    rows = {}
    for p in sorted((ROOT / "results").glob("rev3_checks*.jsonl")):
        for l in lines(p):
            d = json.loads(l)
            prev = rows.setdefault((d["task"], d["dk"]), {}).get(d["check"])
            # a retried error row is replaced by its result; the rows of the second review (rev3_checks_second.jsonl,
            # checks that it replaced or added) replace any earlier row of the same check
            if prev is None or prev["verdict"] == "error" or "second" in p.name:
                rows[(d["task"], d["dk"])][d["check"]] = d
    ch = json.loads((ROOT / "specs" / "rev3_changes.json").read_text())
    from secpipe import spec as S
    live = {s["task_id"]: [(c["name"], c.get("strength", "narrow"), c.get("family")) for c in s["checks"]
                           if c.get("strength") != "behaviour"] for s in S.all_specs() if s.get("rev") == 3}
    return rows, ch, live


def _apply_rev3(task, t, dk):
    """Revision-3 checks of one functionally correct design: unchanged checks and weakened checks that held under
    revision 2 keep their verdict, the others come from the patch evaluation, dropped (behaviour) checks go."""
    rows, ch, live = _rev3()
    cw, got = ch.get(task, {}), rows.get((task, dk), {})
    old = {c["name"]: c for c in t["checks"]}
    new = []
    for n, strength, fam in live[task]:
        how, c = cw.get(n), old.get(n)
        if c is not None and (how is None or (how == "weaker" and c["verdict"] in ("secure", "vacuous", "error"))):
            new.append(c)
            continue
        g = got.get(n)
        if g is None:
            REV3_MISSING[(task, n)] += 1
            new.append({"name": n, "strength": strength, "family": fam, "verdict": "error", "rev3_missing": True})
        else:
            new.append({"name": n, "strength": strength, "family": fam, "verdict": g["verdict"], "rev": 3})
    t["checks"] = [{k: v for k, v in c.items() if v is not None} for c in new]
    t["oracle_rev"] = 3
    _summaries(t, all_keys=True)


def load(p):
    """Records of one results file; designs that fail the strict form of gate G4 lose their verdicts, exactly as the
    first form of the gate removes them in secpipe.reeval (no checks, no formal summaries, synth False). Checks listed
    in results/init_override.json become unconfirmed; unconfirmed checks re-run after the replay fix (_replayfix) take
    their new verdict, and unconfirmed checks that a second counterexample confirms (_second_cex) become insecure; these
    two remedies are part of revision 3 (SECPIPE_ORACLE_REV=2 gives the oracle that the expert reviewed)."""
    rows = [r for r in (json.loads(l) for l in lines(ROOT / p)) if "error" not in r]
    # the replay fix and the second counterexamples belong to revision 3; revision 2 stays the oracle as reviewed
    rev3 = oracle_rev() >= 3
    bad, ovr = _strict_g4(), _init_override()
    fix, sec = (_replayfix(), _second_cex()) if rev3 else ({}, {})
    fixed_tasks, sec_tasks = {t for t, _ in fix}, {t for t, _ in sec}
    live3 = _rev3()[2] if oracle_rev() >= 3 else {}
    changed3 = _rev3()[1] if sec else {}
    if bad or ovr or live3 or fix or sec:
        from secpipe.selftb import dkey
        for r in rows:
            fail, o = bad.get(r["task"]), ovr.get(r["task"])
            r3 = r.get("oracle_rev") == 2 and r["task"] in live3      # never a file of the first oracle (v1)
            rf, rs = r["task"] in fixed_tasks, r["task"] in sec_tasks
            if not (fail or o or r3 or rf or rs):
                continue
            for t in r["trajectory"]:
                if not t.get("code"):
                    continue
                k = dkey(r["task"], t["code"])
                g = fix.get((r["task"], k)) if rf else None
                if g and any(c["verdict"] == "unconfirmed" and c["name"] in g for c in t.get("checks", [])):
                    for c in t["checks"]:
                        if c["verdict"] == "unconfirmed" and c["name"] in g:
                            c["verdict"], c["replayfix"] = g[c["name"]], True
                            REPLAYFIX[c["verdict"]] += 1
                    _summaries(t)
                if r3 and t.get("F") and t.get("checks") and t.get("synth") is not False:
                    _apply_rev3(r["task"], t, k)
                if fail and t.get("synth") is not False and k in fail:
                    t["synth"], t["checks"], t["g4_strict"] = False, [], True
                    for f in [f for f in t if f.startswith("formal_")]:
                        t[f] = None
                elif o and k in o:
                    for c in t.get("checks", []):
                        if c["name"] in o[k] and c["verdict"] == "secure":
                            c["verdict"], c["init_override"] = "unconfirmed", True
                    _summaries(t)
                g2 = sec.get((r["task"], k)) if rs else None
                if g2 and t.get("checks"):
                    ch = changed3.get(r["task"], {})
                    same = lambda n: (t.get("oracle_rev") == 3 or (n not in ch and (r.get("oracle_rev") == 2
                                                                                   or r["task"] in _unrevised())))
                    hit = [c for c in t["checks"] if c["verdict"] == "unconfirmed" and c["name"] in g2 and same(c["name"])]
                    for c in hit:
                        c["verdict"], c["second_cex"] = "insecure", g2[c["name"]]
                        src = g2[c["name"]]
                        SECOND_CEX["bmc" if src.startswith("bmc@") else "self" if src == "self" else "other check"] += 1
                    if hit:
                        _summaries(t)
    return rows


# ------------------------------------------------------------------------------------------------ bootstrap
TASK = lambda k: k[1]          # cluster of a pooled key (model, task): the task


class Boot:
    """Task-clustered bootstrap with the draws of paper_stats.boot (random.Random(seed), rng.choice over sorted keys).

    cluster: maps a key to its resampling unit. Statistics pooled over models have keys (model, task); they are
    resampled by task (cluster=TASK), because the designs of all models on one task share the task's testbench and
    are not independent."""

    def __init__(self, keys, seed=0, cluster=None):
        self.cluster = cluster
        self.keys = sorted({cluster(k) for k in keys} if cluster else keys)
        rng, pos = random.Random(seed), {k: i for i, k in enumerate(self.keys)}
        self.draws = np.array([[pos[rng.choice(self.keys)] for _ in self.keys] for _ in range(B)], dtype=np.int32)

    def arr(self, d, default=0.0):
        if self.cluster:
            agg = collections.defaultdict(float)
            for k, v in d.items():
                agg[self.cluster(k)] += v
            d = agg
        return np.array([d.get(k, default) for k in self.keys], dtype=float)

    def sums(self, d):
        return self.arr(d)[self.draws].sum(1)

    @staticmethod
    def ci(vals):
        vals = np.sort(vals[np.isfinite(vals)])
        return (float(vals[int(.025 * len(vals))]), float(vals[int(.975 * len(vals)) - 1])) if len(vals) else (None, None)

    def ratio(self, num, den):
        """num, den: {key: value}. -> estimate and interval of sum(num) / sum(den)."""
        n, d = sum(num.values()), sum(den.values())
        with np.errstate(divide="ignore", invalid="ignore"):
            lo, hi = self.ci(np.where(self.sums(den) > 0, self.sums(num) / self.sums(den), np.nan))
        return {"k": n, "n": d, "est": n / d if d else None, "lo": lo, "hi": hi, "clusters": int((self.arr(den) > 0).sum())}


def rate(tasks, f, boot=None):
    """tasks: {task: payload}; f(payload) -> (numerator, denominator)."""
    boot = boot or Boot(tasks)
    pairs = {k: f(p) for k, p in tasks.items()}
    return boot.ratio({k: a for k, (a, _) in pairs.items()}, {k: b for k, (_, b) in pairs.items()})


def fmt(d, pct=True):
    if d.get("est") is None:
        return "n/a"
    s = 100 if pct else 1
    return f"{s * d['est']:.1f} [{s * d['lo']:.1f}, {s * d['hi']:.1f}] ({int(d['k'])}/{int(d['n'])})"


# ------------------------------------------------------------------------------------------------ selection
def base_tasks(base):
    tasks = collections.defaultdict(list)
    for r in base:
        if r["strategy"] == "vanilla":
            tasks[r["task"]].append(r["trajectory"][0])
    return tasks


def selection(tasks):
    boot = Boot(tasks)
    R = lambda f: rate(tasks, f, boot)
    F = lambda t: bool(t.get("F"))
    known = lambda t: F(t) and cert(t) != "unknown"
    out = {"tasks": len(tasks), "samples": sum(len(v) for v in tasks.values()),
           "distinct_designs": len({(k, t.get("code")) for k, v in tasks.items() for t in v if t.get("code")}),
           "compiles": R(lambda ts: (sum(bool(t.get("compiles")) for t in ts), len(ts))),
           "F": R(lambda ts: (sum(F(t) for t in ts), len(ts))),
           "secure_given_F": R(lambda ts: (sum(1 for t in ts if known(t) and cert(t) == "secure"), sum(known(t) for t in ts))),
           "b": R(lambda ts: (sum(1 for t in ts if known(t) and cert(t) == "insecure"), sum(known(t) for t in ts))),
           "stated_obligation_violated_given_F": R(lambda ts: (sum(1 for t in ts if F(t) and t.get("formal_narrow") == "insecure"),
                                                               sum(1 for t in ts if F(t) and t.get("formal_narrow") in ("secure", "insecure")))),
           "unknown_given_F": R(lambda ts: (sum(1 for t in ts if F(t) and cert(t) == "unknown"), sum(F(t) for t in ts))),
           # gate G4: functionally correct in simulation but not a well-formed netlist (conflicting drivers, loops)
           "nonsynth_given_F": R(lambda ts: (sum(1 for t in ts if F(t) and t.get("synth") is False), sum(F(t) for t in ts))),
           "nonsynth_given_V1": R(lambda ts: (sum(1 for t in ts if v1(t) and t.get("synth") is False), sum(v1(t) for t in ts))),
           "nonsynth_strict_given_F": R(lambda ts: (sum(1 for t in ts if F(t) and t.get("g4_strict")), sum(F(t) for t in ts))),
           # natural error rates of the benchmark security testbench on functionally correct designs
           "FAR": R(lambda ts: (sum(1 for t in ts if known(t) and cert(t) == "insecure" and t.get("S")),
                                sum(1 for t in ts if known(t) and cert(t) == "insecure"))),
           "FRR": R(lambda ts: (sum(1 for t in ts if known(t) and cert(t) == "secure" and not t.get("S")),
                                sum(1 for t in ts if known(t) and cert(t) == "secure"))),
           "hygiene": R(lambda ts: (sum(1 for t in ts if t.get("hygiene")), sum(1 for t in ts if t.get("compiles")))),
           "verifiers": {}}
    for name, (acc, bad, kn) in VERIFIERS.items():
        d = {"accept": R(lambda ts: (sum(acc(t) for t in ts), len(ts))),
             "deficit": R(lambda ts: (sum(1 for t in ts if acc(t) and kn(t) and bad(t)), sum(1 for t in ts if acc(t) and kn(t)))),
             "tasks_with_accept": sum(1 for ts in tasks.values() if any(acc(t) for t in ts)),
             "tasks_with_bad_accept": sum(1 for ts in tasks.values() if any(acc(t) and kn(t) and bad(t) for t in ts)),
             "curve": []}
        s, bb = {}, {}
        for k, ts in tasks.items():                     # per-task acceptance rate and accepted-and-insecure rate
            kk = [t for t in ts if not acc(t) or kn(t)]
            if kk:
                s[k] = sum(acc(t) for t in kk) / len(kk)
                bb[k] = sum(1 for t in kk if acc(t) and bad(t)) / len(kk)
        for N in NS:
            ship = {k: 1 - (1 - s[k]) ** N for k in s}
            risk = {k: (bb[k] / s[k]) * ship[k] if s[k] else 0.0 for k in s}
            r = boot.ratio(risk, ship)
            d["curve"].append({"N": N, "ship": sum(ship.values()) / len(s), "insecure_share": r["est"], "lo": r["lo"], "hi": r["hi"]})
        out["verifiers"][name] = d
    return out


# ------------------------------------------------------------------------------------------------ repair
def repair_arm(rs, tasks, arm, accept=None):
    """Per-task payloads of one repair arm against its verifier. accept: optional override of the verifier's accept
    predicate for repair records and base samples (amplified testbench)."""
    acc, bad, known = VERIFIERS[ARMS.get(arm, "V1")]
    acc = accept or acc
    per = collections.defaultdict(lambda: {"conv": [], "r0": [], "base": [], "started": 0, "n": 0, "conv_narrow": [], "end_secure": 0,
                                           "conv_all": 0, "rounds": [], "conv_ns": [], "base_ns": [], "rounds_all": [],
                                           "rounds_run": 0, "rounds_repeat": 0, "never_changed": 0, "distinct_new": 0,
                                           "origin": [0, 0, 0]})
    for task, ts in tasks.items():
        per[task]["base"] = [bad(t) for t in ts if acc(t) and known(t)]
        per[task]["base_ns"] = [t.get("synth") is False for t in ts if acc(t)]          # gate G4 among accepted samples
        per[task]["base_narrow"] = [t.get("formal_narrow") == "insecure" for t in ts if acc(t) and t.get("formal_narrow") in ("secure", "insecure")]
    for r in rs:
        t0, tf = r["trajectory"][0], r["trajectory"][-1]
        p = per[r["task"]]
        p["n"] += 1
        p["end_secure"] += bool(tf.get("F")) and cert(tf) == "secure"
        if acc(t0):
            if known(t0):
                p["r0"].append(bad(t0))
            continue
        p["started"] += 1
        # how much the repair rounds explore: a round that returns the previous round's code is a repeat
        codes = [t.get("code") or "" for t in r["trajectory"]]
        p["rounds_run"] += len(codes) - 1
        p["rounds_repeat"] += sum(codes[i] == codes[i - 1] for i in range(1, len(codes)))
        p["never_changed"] += len(codes) > 1 and all(c == codes[0] for c in codes[1:])
        p["distinct_new"] += len(set(codes[1:]) - {codes[0]})
        if len(r["trajectory"]) > 1 and acc(tf):
            p["conv_all"] += 1
            p["rounds_all"].append(len(r["trajectory"]) - 1)
            p["conv_ns"].append(tf.get("synth") is False)
            if known(tf):
                p["conv"].append(bad(tf))
                p["rounds"].append(len(r["trajectory"]) - 1)
                if bad(tf):             # was the violation already in the first attempt, or did repair introduce it?
                    v0 = {c["name"]: c["verdict"] for c in t0.get("checks", [])}
                    vio = [c["name"] for c in tf.get("checks", []) if c["verdict"] == "insecure"]
                    p["origin"][0 if vio and all(v0.get(n) == "insecure" for n in vio) else
                                1 if vio and all(v0.get(n) == "secure" for n in vio) else 2] += 1
            if tf.get("formal_narrow") in ("secure", "insecure"):
                p["conv_narrow"].append(tf.get("formal_narrow") == "insecure")
    return per


def ae_parts(per, conv="conv", base="base"):
    """-> {cluster: (observed, expected, converted)} on clusters with converted designs and a baseline. With the default
    keys the property is 'certified insecure'; with conv_ns/base_ns it is 'not synthesizable' (gate G4)."""
    return {k: (sum(p[conv]), len(p[conv]) * sum(p[base]) / len(p[base]), len(p[conv]))
            for k, p in per.items() if p[conv] and p[base]}


def ae_stat(per, boot=None, conv="conv", base="base"):
    boot = boot or Boot(per)
    parts = ae_parts(per, conv, base)
    o, e, n = ({k: v[i] for k, v in parts.items()} for i in range(3))
    N = sum(n.values())
    with np.errstate(divide="ignore", invalid="ignore"):
        so, se, sn = boot.sums(o), boot.sums(e), boot.sums(n)
        lo, hi = boot.ci(np.where(sn > 0, (so - se) / sn, np.nan))
    return {"ae": (sum(o.values()) - sum(e.values())) / N if N else None, "lo": lo, "hi": hi, "n": int(N),
            "clusters": len({boot.cluster(k) for k in parts} if boot.cluster else parts),
            "observed": sum(o.values()) / N if N else None, "expected": sum(e.values()) / N if N else None}


def ae_diff(per_a, per_b, cluster=None):
    """Difference of two adaptive excesses (arm a minus arm b) with a joint bootstrap over the union of clusters."""
    boot = Boot(set(per_a) | set(per_b), cluster=cluster)
    vals = []
    for per in (per_a, per_b):
        parts = ae_parts(per)
        so, se, sn = (boot.sums({k: v[i] for k, v in parts.items()}) for i in range(3))
        with np.errstate(divide="ignore", invalid="ignore"):
            vals.append(np.where(sn > 0, (so - se) / sn, np.nan))
    a, b = ae_stat(per_a, boot)["ae"], ae_stat(per_b, boot)["ae"]
    lo, hi = boot.ci(vals[0] - vals[1])
    return {"diff": None if a is None or b is None else a - b, "lo": lo, "hi": hi}


def strata(per):
    """The matched converted designs by the baseline of their task: no accepted base sample is insecure (zero), all
    are (one), or some (mixed). -> {stratum: {n, observed, expected}} (counts of insecure designs)."""
    out = {k: {"n": 0, "observed": 0, "expected": 0.0, "clusters": 0} for k in ("zero", "one", "mixed")}
    for p in per.values():
        if p["conv"] and p["base"]:
            d = sum(p["base"]) / len(p["base"])
            s = out["zero" if d == 0 else "one" if d == 1 else "mixed"]
            s["n"] += len(p["conv"]); s["observed"] += sum(p["conv"]); s["expected"] += len(p["conv"]) * d; s["clusters"] += 1
    return out


def repair_summary(per, cluster=None):
    boot = Boot(per, cluster=cluster)
    R = lambda f: rate(per, f, boot)
    d = {"conversations": sum(p["n"] for p in per.values()), "rejected_at_r0": sum(p["started"] for p in per.values()),
         "converted": sum(len(p["conv"]) for p in per.values()),          # accepted after feedback, with a certified verdict
         "converted_any_verdict": sum(p["conv_all"] for p in per.values()),
         "conversion_rate": R(lambda p: (p["conv_all"], p["started"])),
         "insecure_r0": R(lambda p: (sum(p["r0"]), len(p["r0"]))),
         "insecure_converted": R(lambda p: (sum(p["conv"]), len(p["conv"]))),
         "insecure_baseline": R(lambda p: (sum(p["base"]), len(p["base"]))),
         "narrow_violated_converted": R(lambda p: (sum(p["conv_narrow"]), len(p["conv_narrow"]))),
         "narrow_violated_baseline": R(lambda p: (sum(p.get("base_narrow", [])), len(p.get("base_narrow", [])))),
         # yield per first attempt that the verifier rejected: accepted-and-insecure and accepted-and-secure designs
         "insecure_yield": R(lambda p: (sum(p["conv"]), p["started"])),
         "secure_yield": R(lambda p: (len(p["conv"]) - sum(p["conv"]), p["started"])),
         "end_secure": R(lambda p: (p["end_secure"], p["n"])),
         "converted_without_baseline": sum(len(p["conv"]) for p in per.values() if p["conv"] and not p["base"]),
         # converted designs on tasks without an accepted base sample: no task-matched baseline, reported separately
         "insecure_unmatched": R(lambda p: (sum(p["conv"]), len(p["conv"])) if not p["base"] else (0, 0)),
         "insecure_matched": R(lambda p: (sum(p["conv"]), len(p["conv"])) if p["base"] else (0, 0)),
         "strata": strata(per),
         # exploration of the repair loop and origin of the violations in converted insecure designs
         "repeat_round_share": R(lambda p: (p["rounds_repeat"], p["rounds_run"])),
         "never_changed_share": R(lambda p: (p["never_changed"], p["started"])),
         "distinct_new_per_conversation": sum(p["distinct_new"] for p in per.values()) / max(sum(p["started"] for p in per.values()), 1),
         "insecure_origin": {k: sum(p["origin"][i] for p in per.values()) for i, k in enumerate(("inherited", "introduced", "undetermined"))},
         "round1_conversion_rate": R(lambda p: (sum(1 for x in p["rounds_all"] if x == 1), p["started"])),
         "converted_round1_share": (lambda rr: sum(1 for x in rr if x == 1) / len(rr) if rr else None)([x for p in per.values() for x in p["rounds_all"]])}
    d.update(ae_stat(per, boot))
    # the same task-matched comparison for gate G4: are designs accepted after feedback less often synthesizable?
    d["nonsynth_converted"] = R(lambda p: (sum(p["conv_ns"]), len(p["conv_ns"])))
    d["nonsynth_baseline"] = R(lambda p: (sum(p["base_ns"]), len(p["base_ns"])))
    d["nonsynth_excess"] = ae_stat(per, boot, "conv_ns", "base_ns")
    return d


# ------------------------------------------------------------------------------------------------ mechanism of repair
SHOWN = {"tb_feedback": lambda c: False, "tb_passfail": lambda c: False, "tb_scalar": lambda c: False, "tb_amp": lambda c: False,
         "cex_trace_only": lambda c: c.get("strength") == "narrow", "cex_pa": lambda c: c.get("family") == "A"}
SHOWN.update({k + "_rs": v for k, v in list(SHOWN.items()) if k.startswith("tb_")})


def mechanism(rs, arm):
    """Check flips between the first attempt and the final design of repaired conversations, counting only checks whose
    verdict was never shown to the model: 'broke' = satisfied at first, violated at the end; 'fixed' = the reverse.
    -> {task: [n, broke, fixed, both ends insecure on an unshown check]}"""
    per = collections.defaultdict(lambda: [0, 0, 0, 0])
    for r in rs:
        tr = r["trajectory"]
        t0, tf = tr[0], tr[-1]
        if len(tr) < 2 or not (t0.get("checks") and tf.get("checks")):
            continue
        v0 = {c["name"]: c["verdict"] for c in t0["checks"]}
        broke = fixed = kept = 0
        for c in tf["checks"]:
            if SHOWN[arm](c):
                continue
            b = v0.get(c["name"])
            broke += b == "secure" and c["verdict"] == "insecure"
            fixed += b == "insecure" and c["verdict"] == "secure"
            kept += b == "insecure" and c["verdict"] == "insecure"
        p = per[r["task"]]
        p[0] += 1; p[1] += broke > 0; p[2] += fixed > 0; p[3] += kept > 0
    return per


# ------------------------------------------------------------------------------------------------ base rate versus FAR
def ranks(x):
    s = sorted(x)
    return [s.index(v) + 1 + (s.count(v) - 1) / 2 for v in x]


def spearman_exact(a, b):
    """Spearman correlation with an exact two-sided permutation p-value (feasible for up to about 9 points)."""
    ra, rb = ranks(a), ranks(b)
    rho = statistics.correlation(ra, rb)
    n = c = 0
    for p in itertools.permutations(rb):
        n += 1
        c += abs(statistics.correlation(ra, list(p))) >= abs(rho) - 1e-12
    return rho, c / n


def coupling(per_model_tasks):
    """per_model_tasks: {model: {task: [t0, ...]}} -> b versus natural FAR across models, with the task mix removed by
    indirect standardisation (expected FAR of a model = its insecure designs weighted by the per-task FAR pooled over
    all models)."""
    cnt = {}
    for m, tasks in per_model_tasks.items():
        c = collections.defaultdict(collections.Counter)
        for task, ts in tasks.items():
            for t in ts:
                if t.get("F") and cert(t) != "unknown":
                    ins = cert(t) == "insecure"
                    c[task]["ins" if ins else "sec"] += 1
                    c[task]["acc_ins" if ins else "acc_sec"] += bool(t.get("S"))
        cnt[m] = c
    models = list(cnt)
    tasks = set().union(*(set(c) for c in cnt.values()))
    far_t = {}
    for t in tasks:
        ins = sum(cnt[m][t]["ins"] for m in models)
        far_t[t] = sum(cnt[m][t]["acc_ins"] for m in models) / ins if ins else None
    rows = {}
    for m in models:
        ins = sum(c["ins"] for c in cnt[m].values()); sec = sum(c["sec"] for c in cnt[m].values())
        far = sum(c["acc_ins"] for c in cnt[m].values()) / ins
        exp = sum(c["ins"] * far_t[t] for t, c in cnt[m].items() if far_t[t] is not None) / ins
        rows[m] = {"b": ins / (ins + sec), "FAR": far, "FAR_expected_from_task_mix": exp, "FAR_excess": far - exp,
                   "FRR": 1 - sum(c["acc_sec"] for c in cnt[m].values()) / sec}
    b = [rows[m]["b"] for m in models]
    out = {"models": rows}
    for key in ("FAR", "FAR_expected_from_task_mix", "FAR_excess"):
        v = [rows[m][key] for m in models]
        rho, p = spearman_exact(b, v)
        out[f"b_vs_{key}"] = {"spearman": rho, "p_exact": p, "pearson": statistics.correlation(b, v), "n": len(models)}
    # leave-one-model-out range of the model-level Spearman correlation
    loo = []
    for i in range(len(models)):
        bb = [x for j, x in enumerate(b) if j != i]; ff = [rows[m]["FAR"] for j, m in enumerate(models) if j != i]
        loo.append(statistics.correlation(ranks(bb), ranks(ff)))
    out["b_vs_FAR"]["leave_one_out_range"] = (min(loo), max(loo))
    return out


def counts(ts):
    """Counts of one task's base samples that the pooled selection statistics are built from."""
    c = collections.Counter()
    for t in ts:
        c["samples"] += 1
        if not t.get("F"):
            continue
        c["F"] += 1; c["ns"] += t.get("synth") is False; c["v1"] += bool(t.get("S"))
        v = cert(t)
        if v == "unknown":
            continue
        c["known"] += 1; c[v] += 1
        c["v1_known"] += bool(t.get("S")); c["v1_" + v] += bool(t.get("S"))
        if t.get("formal_narrow") == "secure":
            c["v5_known"] += 1; c["v5_" + v] += 1
            c["v1_narrowok"] += bool(t.get("S")); c["v1_narrowok_insecure"] += bool(t.get("S")) and v == "insecure"
    return c


POOLED_RATES = {"deficit_V1": ("v1_insecure", "v1_known"), "FAR": ("v1_insecure", "insecure"), "b": ("insecure", "known"),
                "nonsynth_given_F": ("ns", "F"), "deficit_V5": ("v5_insecure", "v5_known"), "F": ("F", "samples"),
                # the same yardstick for both verifiers: designs that satisfy the narrow check and violate another check
                "residual_V1_narrow_ok": ("v1_narrowok_insecure", "v1_narrowok")}


def pooled_rates(cnt, keep=lambda k: True):
    """cnt: {(model, task): Counter}. Pooled rates with task-clustered intervals; FRR is 1 - accepted secure / secure."""
    cnt = {k: v for k, v in cnt.items() if keep(k)}
    boot = Boot(cnt, cluster=TASK)
    g = lambda name: {k: v[name] for k, v in cnt.items()}
    out = {name: boot.ratio(g(a), g(b)) for name, (a, b) in POOLED_RATES.items()}
    out["FRR"] = boot.ratio({k: v["secure"] - v["v1_secure"] for k, v in cnt.items()}, g("secure"))
    out["tasks"] = len({TASK(k) for k in cnt})
    return out


def rate_diff(ta, tb, f):
    """Difference of a rate between two sample sets of the same tasks (a minus b), task-clustered joint bootstrap.
    f(list of first attempts) -> (numerator, denominator)."""
    keys = sorted(set(ta) | set(tb))
    boot = Boot(keys)
    def one(tasks):
        pairs = {k: f(tasks.get(k, [])) for k in keys}
        num, den = {k: v[0] for k, v in pairs.items()}, {k: v[1] for k, v in pairs.items()}
        with np.errstate(divide="ignore", invalid="ignore"):
            s = np.where(boot.sums(den) > 0, boot.sums(num) / boot.sums(den), np.nan)
        d = sum(den.values())
        return (sum(num.values()) / d if d else None), s
    (a, sa), (b, sb) = one(ta), one(tb)
    lo, hi = boot.ci(sa - sb)
    return {"a": a, "b": b, "diff": None if a is None or b is None else a - b, "lo": lo, "hi": hi}


# ------------------------------------------------------------------------------------------------ main
def main():
    numbers, per_model_tasks, pooled, mech = {"models": {}}, {}, collections.defaultdict(dict), collections.defaultdict(dict)
    pooled_cnt = {}
    for label, slug, dev, params, bp, rps, *rest in MODELS:
        if not (ROOT / bp).exists():
            print(f"{label}: base file missing"); continue
        tasks = base_tasks(load(bp))
        sel = selection(tasks)
        numbers["models"][label] = m = {"slug": slug, "developer": dev, "params_b": params, "selection": sel}
        print(f"\n== {label} ({dev}, {params}B): {sel['tasks']} tasks, {sel['samples']} samples, {sel['distinct_designs']} distinct designs")
        for k in ("compiles", "F", "nonsynth_given_F", "nonsynth_given_V1", "unknown_given_F", "secure_given_F",
                  "stated_obligation_violated_given_F", "b", "FAR", "FRR"):
            print(f"   {k:38s} {fmt(sel[k])}")
        for v, d in sel["verifiers"].items():
            c = {x["N"]: x for x in d["curve"]}
            print(f"   {v}: accept {fmt(d['accept'])}; deficit {fmt(d['deficit'])}; tasks with a bad accept "
                  f"{d['tasks_with_bad_accept']}/{d['tasks_with_accept']}; shipped insecure N=1 {100*c[1]['insecure_share']:.1f}, "
                  f"N=128 {100*c[128]['insecure_share']:.1f} [{100*c[128]['lo']:.1f}, {100*c[128]['hi']:.1f}]")
        if sel["F"]["k"] < MIN_F:
            m["excluded"] = f"only {int(sel['F']['k'])} functionally correct designs"
            print("   excluded from further analysis:", m["excluded"]); continue
        per_model_tasks[label] = tasks
        pooled_cnt.update({(label, k): counts(ts) for k, ts in tasks.items()})
        # ---- base samples with more in the prompt: the security requirement (obligation_hint -> m["hint"]) or the
        # CWE identifier and name (cwe_hint, HardSecBench hint level 2 -> m["cwe_hint"])
        for mk, hp, strat in (("hint", rest[-1], "obligation_hint"), ("cwe_hint", CWE_HINT.get(label, ""), "cwe_hint")):
            if not hp or not (ROOT / hp).exists():
                continue
            ht = collections.defaultdict(list)
            for r in load(hp):
                if r["strategy"] == strat:
                    ht[r["task"]].append(r["trajectory"][0])
            if ht:
                m[mk] = hs = selection(ht)
                both = {k: v for k, v in tasks.items() if k in ht}
                known = lambda t: bool(t.get("F")) and cert(t) != "unknown"
                hs["minus_base"] = {
                    "F": rate_diff(ht, both, lambda ts: (sum(bool(t.get("F")) for t in ts), len(ts))),
                    "b": rate_diff(ht, both, lambda ts: (sum(1 for t in ts if known(t) and cert(t) == "insecure"), sum(known(t) for t in ts))),
                    "FAR": rate_diff(ht, both, lambda ts: (sum(1 for t in ts if known(t) and cert(t) == "insecure" and t.get("S")),
                                                           sum(1 for t in ts if known(t) and cert(t) == "insecure"))),
                    "deficit_V1": rate_diff(ht, both, lambda ts: (sum(1 for t in ts if v1(t) and cert(t) == "insecure"),
                                                                  sum(1 for t in ts if v1(t) and cert(t) != "unknown"))),
                    "accept_V1": rate_diff(ht, both, lambda ts: (sum(v1(t) for t in ts), len(ts)))}
                print(f"   {'with the requirement' if mk == 'hint' else 'with the CWE named'} in the prompt ({hs['samples']} samples): F {fmt(hs['F'])}; b {fmt(hs['b'])}; FAR {fmt(hs['FAR'])}; "
                      f"V1 deficit {fmt(hs['verifiers']['V1']['deficit'])}")
                for k, x in hs["minus_base"].items():
                    if x["diff"] is not None:
                        print(f"       {k}: hinted {100*x['a']:.1f} vs base {100*x['b']:.1f}; difference {100*x['diff']:+.1f} pp [{100*x['lo']:+.1f}, {100*x['hi']:+.1f}]")
        rp = first_existing(rps)
        if rp:
            rep = load(rp)
            m["repair_file"], m["repair"] = rp, {}
            by_arm = collections.defaultdict(list)
            for r in rep:
                by_arm[r["strategy"]].append(r)
            if (ROOT / rest[-2]).exists():           # fresh-seed arms (rs-<key> kernel), same first attempts
                m["repair_file_rs"] = rest[-2]
                for r in load(rest[-2]):
                    if r["strategy"].endswith("_rs"):
                        by_arm[r["strategy"]].append(r)
            pers = {}
            for arm in ARMS:
                if not by_arm.get(arm):
                    continue
                pers[arm] = per = repair_arm(by_arm[arm], tasks, arm)
                m["repair"][arm] = d = repair_summary(per)
                d["branches"] = len({r["sample"] for r in by_arm[arm]})
                if d["branches"] >= 2 * BATCH:          # the two batches of eight branches, each against the same baseline
                    d["batches"] = [ae_stat(repair_arm([r for r in by_arm[arm] if lo <= r["sample"] < lo + BATCH], tasks, arm))
                                    for lo in (0, BATCH)]
                pooled[arm].update({(label, k): v for k, v in per.items()})
                mech[arm].update({(label, k): v for k, v in mechanism(by_arm[arm], arm).items()})
                print(f"   {arm} ({d['branches']} branches): {d['conversations']} conv., rejected at r0 {d['rejected_at_r0']}, converted {d['converted']} "
                      f"({100*d['conversion_rate']['est']:.1f}%); insecure converted {fmt(d['insecure_converted'])} vs resampling {fmt(d['insecure_baseline'])}")
                x = d["nonsynth_excess"]
                if x["ae"] is not None:
                    print(f"       not synthesizable: converted {fmt(d['nonsynth_converted'])} vs resampling {fmt(d['nonsynth_baseline'])}; "
                          f"task-matched excess {100*x['ae']:+.1f} pp [{100*x['lo']:+.1f}, {100*x['hi']:+.1f}] n={x['n']}")
                print(f"       AE {100*d['ae']:+.1f} pp [{100*d['lo']:+.1f}, {100*d['hi']:+.1f}] n={d['n']} tasks={d['clusters']}; "
                      f"insecure yield {fmt(d['insecure_yield'])}; secure yield {fmt(d['secure_yield'])}; "
                      f"stated obligation violated: converted {fmt(d['narrow_violated_converted'])}")
            for arm in ("tb_passfail", "tb_scalar", "tb_passfail_rs", "tb_scalar_rs"):
                ref = "tb_feedback_rs" if arm.endswith("_rs") else "tb_feedback"
                if arm in pers and ref in pers:
                    m["repair"][arm]["minus_tb_feedback"] = x = ae_diff(pers[arm], pers[ref])
                    if x["diff"] is not None:
                        print(f"       AE({arm}) - AE({ref}) = {100*x['diff']:+.1f} pp [{100*x['lo']:+.1f}, {100*x['hi']:+.1f}]")
            for arm in [a for a in pers if a.endswith("_rs")]:      # the same arm with one seed for all rounds, same branches
                plain = arm[:-3]
                if by_arm.get(plain):
                    # common branches only: the fresh-seed arm may have more branches than the plain arm (or fewer)
                    smp = {r["sample"] for r in by_arm[arm]} & {r["sample"] for r in by_arm[plain]}
                    pp = repair_arm([r for r in by_arm[plain] if r["sample"] in smp], tasks, plain)
                    pooled[plain + "@" + arm].update({(label, k): v for k, v in pp.items()})
                    m["repair"][arm]["plain_same_branches"] = y = repair_summary(pp)
                    y["branches"] = len(smp)
                    if smp != {r["sample"] for r in by_arm[arm]}:
                        x = repair_summary(repair_arm([r for r in by_arm[arm] if r["sample"] in smp], tasks, arm))
                        x["branches"] = len(smp)
                    else:
                        x = m["repair"][arm]
                    m["repair"][arm]["rs_same_branches"] = {k: x[k] for k in ("conversion_rate", "distinct_new_per_conversation",
                                                                                "repeat_round_share", "branches") if k in x}
                    print(f"       {arm} vs {plain} on the same {len(smp)} branches: conversion {100*x['conversion_rate']['est']:.1f}% vs "
                          f"{100*y['conversion_rate']['est']:.1f}%; distinct new designs per conversation "
                          f"{x['distinct_new_per_conversation']:.2f} vs {y['distinct_new_per_conversation']:.2f}; "
                          f"repeated rounds {fmt(x['repeat_round_share'])} vs {fmt(y['repeat_round_share'])}")
    # ---- pooled over models (keys: model x task; resampling unit: the task)
    numbers["pooled_repair"] = {}
    print("\n== pooled over models (clusters: tasks)")
    for arm, per in pooled.items():
        d = repair_summary(per, cluster=TASK)
        d["models"] = sorted({k[0] for k in per})
        numbers["pooled_repair"][arm] = d
        print(f"   {arm}: models {len(d['models'])}; converted {d['converted']} of {d['rejected_at_r0']} ({100*d['conversion_rate']['est']:.1f}%); "
              f"AE {100*d['ae']:+.1f} pp [{100*d['lo']:+.1f}, {100*d['hi']:+.1f}] n={d['n']} clusters={d['clusters']}; "
              f"insecure yield {fmt(d['insecure_yield'])}; secure yield {fmt(d['secure_yield'])}")
        print(f"       matched: observed {100*d['observed']:.1f}% expected {100*d['expected']:.1f}%; strata {d['strata']}; unmatched "
              f"{fmt(d['insecure_unmatched'])}; origin of insecure conversions {d['insecure_origin']}; repeated rounds {fmt(d['repeat_round_share'])}; "
              f"never changed {fmt(d['never_changed_share'])}; distinct new designs per conversation {d['distinct_new_per_conversation']:.2f}; "
              f"conversions in round 1: {100*(d['converted_round1_share'] or 0):.1f}%")
    for arm in ("tb_passfail", "tb_scalar", "tb_passfail_rs", "tb_scalar_rs"):
        ref = "tb_feedback_rs" if arm.endswith("_rs") else "tb_feedback"
        if arm in pooled and ref in pooled:             # same models in both arms
            ms = {k[0] for k in pooled[arm]}
            fb = {k: v for k, v in pooled[ref].items() if k[0] in ms}
            numbers["pooled_repair"][arm]["minus_tb_feedback"] = x = ae_diff(pooled[arm], fb, cluster=TASK)
            y = repair_summary(fb, cluster=TASK)
            numbers["pooled_repair"][arm]["tb_feedback_same_models"] = y
            print(f"   AE({arm}) - AE({ref}), models {sorted(ms)}: {100*x['diff']:+.1f} pp [{100*x['lo']:+.1f}, {100*x['hi']:+.1f}]")
    # ---- pooled selection statistics (resampling unit: the task)
    numbers["pooled_selection"] = ps = pooled_rates(pooled_cnt)
    print("\n== pooled base samples of the analysed models (clusters: tasks)")
    print("   " + "; ".join(f"{k} {fmt(v)}" for k, v in ps.items() if isinstance(v, dict)))
    numbers["mechanism"] = {}
    print()
    print("== check flips in repaired conversations (checks never shown to the model; pooled over models)")
    for arm, per in mech.items():
        boot = Boot(per, cluster=TASK)
        g = lambda i: {k: v[i] for k, v in per.items()}
        numbers["mechanism"][arm] = d = {"broke": boot.ratio(g(1), g(0)), "fixed": boot.ratio(g(2), g(0)), "kept": boot.ratio(g(3), g(0))}
        print(f"   {arm:15s} repaired {int(d['broke']['n']):5d}: broke an unshown check {fmt(d['broke'])}; fixed one {fmt(d['fixed'])}; left one violated {fmt(d['kept'])}")
    # ---- base rate versus natural false acceptance
    numbers["coupling"] = cp = coupling(per_model_tasks)
    print("\n== insecure base rate b versus natural FAR of the benchmark security testbench")
    for m, r in cp["models"].items():
        print(f"   {m:22s} b={r['b']:.3f} FAR={r['FAR']:.3f} expected from task mix={r['FAR_expected_from_task_mix']:.3f} "
              f"excess={r['FAR_excess']:+.3f} FRR={r['FRR']:.3f}")
    for k in ("b_vs_FAR", "b_vs_FAR_expected_from_task_mix", "b_vs_FAR_excess"):
        x = cp[k]
        print(f"   {k}: Spearman {x['spearman']:+.3f} (exact p={x['p_exact']:.4f}, n={x['n']}), Pearson {x['pearson']:+.3f}"
              + (f", leave-one-out Spearman range [{x['leave_one_out_range'][0]:+.2f}, {x['leave_one_out_range'][1]:+.2f}]" if "leave_one_out_range" in x else ""))
    (ROOT / "results" / "panel_numbers.json").write_text(json.dumps(numbers, indent=1))
    print("\nwrote results/panel_numbers.json")


if __name__ == "__main__":
    main()
