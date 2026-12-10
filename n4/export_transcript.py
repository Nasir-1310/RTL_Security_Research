"""Keep the record of an Antigravity conversation of the second author, outside the workspace and the repository.

  python n4/export_transcript.py --list
  python n4/export_transcript.py <conversation-id> D:/RTL_N4_transcripts/<label> [--workspace D:/RTL_N4_workspace]

--list shows the conversations stored by Antigravity (in %USERPROFILE%/.gemini/antigravity) with their times and first
user message. Otherwise the conversation's files (conversations/<id>.db, brain/<id>/, annotations/<id>.pbtxt) are
copied unchanged into <out>/raw/ (only if raw/ does not exist yet), and from Antigravity's own step log
(brain/<id>/.system_generated/logs/transcript_full.jsonl) the script writes into <out>:
  transcript.md          every step in order, local time (UTC+06:00), with tool calls and their outputs
  commands.txt           every terminal command the agent ran
  files_touched.txt      every file the agent read, wrote or edited
  process_summary.json   counts and checks: paths outside the workspace, writes outside specs/ and LOG.md, tools other
                         than file, terminal and task tools, commands other than tools/check.py
  README.md              what the folder holds, where it came from, the summary and the sha256 of every raw file
"""
import argparse
import collections
import datetime as dt
import hashlib
import json
import os
import pathlib
import re
import shutil

AG = pathlib.Path(os.environ.get("USERPROFILE", str(pathlib.Path.home()))) / ".gemini" / "antigravity"
TZ = dt.timezone(dt.timedelta(hours=6))
KNOWN_TOOLS = {"read_file", "write_file", "edit_file", "run_command", "update_focus", "manage_task"}


def local(ts):
    return dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(TZ).strftime("%Y-%m-%d %H:%M:%S")


def block(text, lang=""):
    f = "`" * max([3] + [len(m) + 1 for m in re.findall(r"`{3,}", text)])
    return f"{f}{lang}\n{text.rstrip()}\n{f}\n"


def steps(brain):
    log = brain / ".system_generated" / "logs" / "transcript_full.jsonl"
    return [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines() if l.strip()]


def user_text(content):
    m = re.search(r"(?s)<USER_REQUEST>\n?(.*?)\n?</USER_REQUEST>", content)
    return m.group(1) if m else content


def do_list():
    for brain in sorted((AG / "brain").iterdir(), key=lambda p: p.stat().st_mtime):
        try:
            recs = steps(brain)
        except (OSError, ValueError):
            continue
        first = next((user_text(r["content"]) for r in recs if r["type"] == "USER_INPUT"), "")
        print(f"{brain.name}  {local(recs[0]['created_at'])} .. {local(recs[-1]['created_at'])}  {len(recs):4d} steps  "
              f"{first[:70]!r}")


def export(conv, out, ws):
    out, raw = pathlib.Path(out), pathlib.Path(out) / "raw"
    if not raw.exists():
        (raw / "conversations").mkdir(parents=True)
        shutil.copy2(AG / "conversations" / f"{conv}.db", raw / "conversations")
        shutil.copytree(AG / "brain" / conv, raw / "brain" / conv)
        ann = AG / "annotations" / f"{conv}.pbtxt"
        if ann.exists():
            (raw / "annotations").mkdir()
            shutil.copy2(ann, raw / "annotations")
    recs = steps(raw / "brain" / conv)
    W = ws.replace("/", "\\").lower().rstrip("\\")

    def rel(p):
        q = str(p).replace("/", "\\").lower()
        return q[len(W) + 1:] if q.startswith(W + "\\") else None

    models = collections.Counter(r.get("model") for r in recs if r.get("model"))
    tools = collections.Counter(tc["name"] for r in recs for tc in r.get("tool_calls") or [])
    files, outside, own_logs, bad_writes, cmds = collections.Counter(), [], [], [], []
    own = str(AG / "brain" / conv / ".system_generated" / "tasks").replace("/", "\\").lower()
    own_log = lambda p: str(p).replace("/", "\\").lower().startswith(own + "\\")
    GATE = r"python tools/check\.py (examples/)?specs/\S+\.json"
    for r in recs:
        for tc in r.get("tool_calls") or []:
            name, a = tc["name"], tc.get("args", {})
            if name in ("read_file", "write_file", "edit_file"):
                p = a.get("Path") or a.get("TargetFile") or a.get("AbsolutePath")
                rp = rel(p)
                files[(name, rp if rp is not None else str(p))] += 1
                if rp is None and name == "read_file" and own_log(p):
                    own_logs.append([r["step_index"], name, p])       # the output log of the agent's own command
                elif rp is None:
                    outside.append([r["step_index"], name, p])
                elif name != "read_file" and not (rp.startswith("specs\\") or rp == "log.md"):
                    bad_writes.append([r["step_index"], name, p])
            elif name == "run_command":
                cmds.append((r["step_index"], local(r["created_at"]), a.get("CommandLine", ""), a.get("Cwd")))
    # one command line may chain several gate runs with ";"
    gate = [c for c in cmds if re.fullmatch(rf"{GATE}(\s*;\s*{GATE})*", c[2])]
    n_gate = sum(len(re.findall(GATE, c[2])) for c in gate)
    status = [c for c in cmds if c[2] == "python tools/check.py --status"]
    other = [c for c in cmds if c not in gate and c not in status]
    users = [r for r in recs if r["type"] == "USER_INPUT"]
    settings = re.findall(r"changed setting `([^`]+)` from (.+?) to (.+?)\. ", "\n".join(r["content"] for r in users))
    summary = {
        "conversation_id": conv, "workspace": ws, "timezone": "UTC+06:00",
        "first_step": local(recs[0]["created_at"]), "last_step": local(recs[-1]["created_at"]), "steps": len(recs),
        "step_types": dict(collections.Counter(r["type"] for r in recs)),
        "user_messages": [user_text(r["content"]) for r in users],
        "settings_changes": [{"setting": s, "from": f, "to": t} for s, f, t in settings],
        "models": dict(models), "tool_calls": dict(tools), "unexpected_tools": sorted(set(tools) - KNOWN_TOOLS),
        "file_reads": sum(v for (n, _), v in files.items() if n == "read_file"),
        "file_writes": sum(v for (n, _), v in files.items() if n == "write_file"),
        "file_edits": sum(v for (n, _), v in files.items() if n == "edit_file"),
        "paths_outside_workspace": outside, "reads_of_own_command_logs": own_logs,
        "writes_outside_specs_and_LOG": bad_writes,
        "commands": len(cmds), "gate_commands": len(gate), "gate_runs": n_gate, "status_runs": len(status),
        "other_commands": [{"step": s, "time": t, "command": c} for s, t, c, _ in other],
        "tokens": {k: sum(r.get(k) or 0 for r in recs) for k in ("input_tokens", "cache_read_tokens", "output_tokens")},
    }
    (out / "process_summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    def write(name, text):
        with open(out / name, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)

    write("commands.txt", f"# Terminal commands of conversation {conv}; local time UTC+06:00; workspace {ws}\n" + "".join(
        f"{t}  step {s:3d}  {c}" + (f"   (cwd {cwd})" if cwd else "") + "\n" for s, t, c, cwd in cmds))
    write("files_touched.txt", f"# Files read, written or edited by the agent; paths relative to {ws}\n" + "".join(
        f"{n:10s} {k:3d}  {p}\n" for (n, p), k in sorted(files.items())))

    md = [f"# Antigravity conversation {conv}\n",
          f"Made from Antigravity's own step log (`transcript_full.jsonl`). Times are local (UTC+06:00). {len(recs)} "
          f"steps from {summary['first_step']} to {summary['last_step']}. Model: "
          + ", ".join(f"`{m}` ({k} turns)" for m, k in models.items()) + ".\n"]
    for r in recs:
        head = f"## Step {r['step_index']} · {r['type']} · {local(r['created_at'])}"
        if r.get("model"):
            head += (f" · tokens in {r.get('input_tokens', 0)}, cached {r.get('cache_read_tokens', 0)}, "
                     f"out {r.get('output_tokens', 0)}")
        md.append(head + "\n")
        if r.get("thinking"):
            md.append("**Thinking**\n\n" + block(r["thinking"]))
        if r.get("content"):
            md.append(r["content"].rstrip() + "\n" if r["type"] == "PLANNER_RESPONSE" else block(r["content"]))
        for tc in r.get("tool_calls") or []:
            md.append(f"**Tool call `{tc['name']}`**\n\n"
                      + block(json.dumps(tc.get("args", {}), indent=1, ensure_ascii=False), "json"))
        if r.get("truncated_fields"):
            md.append(f"(fields truncated by Antigravity: {r['truncated_fields']})\n")
    write("transcript.md", "\n".join(md))

    sums = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(out).as_posix()}"
            for p in sorted(raw.rglob("*")) if p.is_file()]
    ok = not outside and not bad_writes and not summary["unexpected_tools"]
    nl = "\n"
    write("README.md", f"""# Antigravity conversation `{conv}`

The conversation in which the author of the second specification set (N4) worked. Kept outside the workspace and
outside the repository. Made by `n4/export_transcript.py` of the repository.

- `raw/`: the conversation's files from `%USERPROFILE%\\.gemini\\antigravity\\` (conversations/{conv}.db,
  brain/{conv}/, annotations/{conv}.pbtxt), copied unchanged.
- `transcript.md`: every step in order, made from `raw/brain/{conv}/.system_generated/logs/transcript_full.jsonl`.
- `commands.txt`, `files_touched.txt`, `process_summary.json`: what the agent ran, read and wrote.

## Summary

- {summary['first_step']} to {summary['last_step']} (UTC+06:00), {len(recs)} steps. Model: {", ".join(f"`{m}`" for m in models)}.
- User messages: {"; ".join(repr(u) for u in summary['user_messages'])}.
- Settings changes noted in them: {"; ".join(f"{s['setting']}: {s['from']} -> {s['to']}" for s in summary['settings_changes']) or "none"}.
- Tool calls: {", ".join(f"{k} {v}" for k, v in tools.most_common())}. Other tools (web, browser, install): {summary['unexpected_tools'] or "none"}.
- Terminal commands: {len(cmds)}. Gate runs `python tools/check.py <spec>`: {n_gate} in {len(gate)} command lines.
  Status runs: {len(status)}. Other: {len(other)}{(", all listed in process_summary.json" if other else "")}.
- Files: {summary['file_reads']} reads, {summary['file_writes']} writes, {summary['file_edits']} edits. Paths outside the
  workspace: {len(outside)}, plus {len(own_logs)} read(s) of the output log of the agent's own command in Antigravity's
  folder. Writes outside `specs/` and `LOG.md`: {len(bad_writes)}.
- {"Every file access was inside the workspace, and every write went to specs/ or LOG.md." if ok else "CHECK process_summary.json."}

## sha256 of the raw files

```
{nl.join(sums)}
```
""")
    return summary


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("conversation", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--workspace", default="D:/RTL_N4_workspace")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        return do_list()
    if not (a.conversation and a.out):
        ap.error("give a conversation id and an output folder, or --list")
    s = export(a.conversation, a.out, a.workspace)
    keys = ("steps", "models", "tool_calls", "unexpected_tools", "commands", "gate_commands", "gate_runs", "status_runs",
            "other_commands", "paths_outside_workspace", "reads_of_own_command_logs", "writes_outside_specs_and_LOG",
            "settings_changes", "user_messages")
    print(json.dumps({k: s[k] for k in keys}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
