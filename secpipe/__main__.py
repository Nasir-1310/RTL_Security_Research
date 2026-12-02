"""secpipe command line.

  python -m secpipe validate [--bench secrtl|hsb]
  python -m secpipe audit    --out results/audit_secrtl.jsonl [--bench secrtl] [--workers 3]
  python -m secpipe audit-summary results/audit_secrtl.jsonl
  python -m secpipe generate --out results/gen_<model>.jsonl --backend openai|anthropic|mock
                             [--model M] [--base-url URL] [--strategies vanilla,cwe_hint,obligation_hint,tb_feedback,cex_feedback]
                             [--samples 5] [--rounds 4] [--temperature 0.6] [--workers 3] [--bench ...] [--tasks id1,id2]
  python -m secpipe report   results/gen_<model>.jsonl
"""
import argparse, json, sys


def main(argv=None):
    ap = argparse.ArgumentParser(prog="secpipe")
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate"); v.add_argument("--bench")
    a = sub.add_parser("audit"); a.add_argument("--out", required=True); a.add_argument("--bench"); a.add_argument("--workers", type=int, default=3)
    a.add_argument("--min-rev", type=int, default=0, help="only tasks whose specification has at least this revision")
    s = sub.add_parser("audit-summary"); s.add_argument("path")
    g = sub.add_parser("generate")
    g.add_argument("--out", required=True); g.add_argument("--backend", default="openai")
    g.add_argument("--model"); g.add_argument("--base-url")
    g.add_argument("--strategies", default="vanilla,cwe_hint,obligation_hint,tb_feedback,cex_feedback")
    g.add_argument("--samples", type=int, default=5); g.add_argument("--rounds", type=int, default=4)
    g.add_argument("--temperature", type=float, default=0.6); g.add_argument("--workers", type=int, default=3)
    g.add_argument("--bench"); g.add_argument("--tasks")
    g.add_argument("--branch-from", help="vanilla results JSONL; start each conversation from its saved round-0 answer")
    r = sub.add_parser("report"); r.add_argument("path")
    e = sub.add_parser("reeval"); e.add_argument("--in", dest="inp", nargs="+", required=True); e.add_argument("--out", required=True)
    e.add_argument("--workers", type=int, default=4); e.add_argument("--cache")
    t = sub.add_parser("gentb"); t.add_argument("--out", required=True); t.add_argument("--backend", default="openai")
    t.add_argument("--model"); t.add_argument("--base-url"); t.add_argument("--samples", type=int, default=4)
    t.add_argument("--workers", type=int, default=16); t.add_argument("--temperature", type=float, default=0.6); t.add_argument("--tasks")
    x = sub.add_parser("tbx"); x.add_argument("--tb", nargs="+", required=True); x.add_argument("--designs", nargs="+", required=True)
    x.add_argument("--out", required=True); x.add_argument("--workers", type=int, default=4); x.add_argument("--timeout", type=int, default=10)
    w = sub.add_parser("witness"); w.add_argument("--base", nargs="+", required=True); w.add_argument("--out", required=True)
    w.add_argument("--mine", default="", help="comma-separated model slugs to mine witnesses from (default: all)")
    w.add_argument("--mine-from", type=int, default=16, help="mine from base samples with index >= this value")
    w.add_argument("--cap", type=int, default=8, help="mined designs per task and model")
    w.add_argument("--depth-sample", type=int, default=150, help="extra insecure designs per model for the minimal-depth search")
    w.add_argument("--workers", type=int, default=4)
    d = sub.add_parser("deep"); d.add_argument("--base", nargs="+", required=True); d.add_argument("--out", required=True)
    d.add_argument("--sample", type=int, default=100, help="certified-secure designs per model"); d.add_argument("--workers", type=int, default=4)
    d.add_argument("--limit", type=int, default=0, help="stop after this many jobs (smoke test)")
    args = ap.parse_args(argv)

    if args.cmd == "validate":
        from . import spec
        from .oracle import Oracle
        bad = 0
        for sp in spec.all_specs(args.bench):
            rep = Oracle(sp).validate()
            ok = rep["valid"]
            bad += not ok
            print(f"{'OK ' if ok else 'BAD'} G1={rep['G1_golden_tbs']!s:5} {sp['task_id']}",
                  [(c["name"], c["G2_proves"], c["G3_non_vacuous"]) for c in rep["checks"]], flush=True)
        sys.exit(1 if bad else 0)
    if args.cmd == "audit":
        from . import audit
        audit.run(args.out, args.bench, args.workers, args.min_rev)
    if args.cmd == "audit-summary":
        from . import audit
        print(json.dumps(audit.summarize(args.path), indent=1))
    if args.cmd == "generate":
        from . import experiment
        cfg = {"kind": args.backend}
        if args.backend in ("openai", "anthropic") and args.model:
            cfg["model"] = args.model
        if args.backend == "openai" and args.base_url:
            cfg["base_url"] = args.base_url
        experiment.run(args.out, cfg, args.strategies.split(","), args.samples, args.bench,
                       set(args.tasks.split(",")) if args.tasks else None, args.workers, args.rounds, args.temperature,
                       branch_from=args.branch_from)
    if args.cmd == "gentb":
        from . import selftb
        cfg = {"kind": args.backend}
        if args.backend in ("openai", "anthropic") and args.model:
            cfg["model"] = args.model
        if args.backend == "openai" and args.base_url:
            cfg["base_url"] = args.base_url
        selftb.generate(args.out, cfg, args.samples, set(args.tasks.split(",")) if args.tasks else None, args.workers, args.temperature)
    if args.cmd == "tbx":
        from . import selftb
        selftb.cross(args.tb, args.designs, args.out, args.workers, args.timeout)
    if args.cmd == "witness":
        from . import witness
        witness.run(args.base, args.out, set(filter(None, args.mine.split(","))), args.mine_from, args.cap, args.depth_sample, args.workers)
    if args.cmd == "deep":
        from . import deep
        deep.run(args.base, args.out, args.sample, args.workers, args.limit)
    if args.cmd == "reeval":
        from . import reeval
        reeval.run(args.inp, args.out, args.workers, args.cache)
    if args.cmd == "report":
        from . import metrics
        print(json.dumps(metrics.summarize(args.path), indent=1))


if __name__ == "__main__":
    main()
