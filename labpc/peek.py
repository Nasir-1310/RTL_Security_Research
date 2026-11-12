"""Inspect a generation JSONL on the lab PC: per-conversation summary and, optionally, raw tails."""
import json, sys
path = sys.argv[1]
for r in map(json.loads, open(path)):
    if "error" in r:
        print("ERROR", r["task"], r["strategy"], r["error"][-400:]); continue
    print(r["task"], r["strategy"], "rounds", r["rounds"], "sec", r["seconds"])
    for t in r["trajectory"]:
        print("   r%d compiles=%s parse_err=%s F=%s S=%s formal=%s usage=%s codelen=%d" % (
            t["round"], t.get("compiles"), t.get("parse_error"), t.get("F"), t.get("S"), t.get("formal_narrow"),
            t.get("usage"), len(t.get("code") or "")))
