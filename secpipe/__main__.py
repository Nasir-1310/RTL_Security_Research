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
        audit.run(args.out, args.bench, args.workers)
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
    if args.cmd == "reeval":
        from . import reeval
        reeval.run(args.inp, args.out, args.workers, args.cache)
    if args.cmd == "report":
        from . import metrics
        print(json.dumps(metrics.summarize(args.path), indent=1))


if __name__ == "__main__":
    main()
