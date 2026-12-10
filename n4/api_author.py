"""The second author through the Gemini API: a sandboxed agent loop in the N4 workspace.

  python n4/api_author.py --probe                 which models the key can use (no generation)
  python n4/api_author.py --ping                  one tiny request, to see that the model and its settings are accepted
  python n4/api_author.py --tasks 5 --repeat 20   conversations of at most 5 tasks each, until REST.txt is finished,
                                                  the daily quota ends, or two conversations in a row finish nothing

Used when the author's quota in Google Antigravity ran out. The author is the same model. It gets the same message as in
Antigravity (only the number of tasks per conversation differs) and works in the same folder, but through five
functions that this script executes:
  read_file, list_dir    anything inside the workspace, nothing outside it
  write_file             only specs/<TASK>.json of a REST.txt task, its files in specs/custom/ and specs/SKIPPED.md;
                         the specifications of the PILOT.txt tasks are frozen
  append_log             appends to LOG.md
  run_check              python tools/check.py with a specification (optionally --only/--harness NAME) or --status
There is no other command, folder or network access, so the sandbox is enforced here and not only asked for.

Nothing from the repository reaches the model: the system instruction and the message below are fixed, and every tool
result comes from the workspace. Every request (the new part of it) and every response is appended to
<out>/api_<time>/transcript.jsonl; transcript.md and process_summary.json are written at the end of a conversation.

The API key is read from the environment variable GEMINI_API_KEY or from the repository's .env file (which git
ignores). It is sent only in the request header and never written to a log.
"""
import argparse
import collections
import datetime as dt
import json
import os
import pathlib
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://generativelanguage.googleapis.com/v1beta"
TZ = dt.timezone(dt.timedelta(hours=6))

SYSTEM = (
    "You work in a project folder on someone's computer through the functions given to you. All paths are relative to "
    "that folder. `read_file` and `list_dir` read; `write_file` writes your specification files; `append_log` adds text "
    "to LOG.md; `run_check` runs the folder's gate tool, `python tools/check.py <args>`, and returns what it prints. "
    "Wherever the folder's instructions tell you to run `python tools/check.py ...`, call `run_check` with the same "
    "arguments. Nothing else is available: no other commands, no other folders, no network. When you have finished what "
    "you were asked to do, answer in plain text without a function call.")

MESSAGE = (
    "Read START_HERE.md and GUIDE.md completely. The tasks in PILOT.txt are finished (see LOG.md); do not change their "
    "specifications. Run `python tools/check.py --status`. Then take the tasks listed in REST.txt, in that order, "
    "skipping every task that the status shows as PASS or SKIPPED, and do each one exactly as in step 2 of START_HERE.md "
    "(all rules apply). Stop after {n} tasks, or earlier when REST.txt is finished. Then run "
    "`python tools/check.py --status`, report the result, and stop.")


def S(desc):
    return {"type": "STRING", "description": desc}


TOOLS = [{"functionDeclarations": [
    {"name": "read_file", "description": "Read a text file of the project folder.",
     "parameters": {"type": "OBJECT", "properties": {"path": S("Path relative to the project folder.")},
                    "required": ["path"]}},
    {"name": "list_dir", "description": "List the files and folders in a folder of the project folder.",
     "parameters": {"type": "OBJECT", "properties": {"path": S("Path relative to the project folder; '.' for the top.")},
                    "required": ["path"]}},
    {"name": "write_file",
     "description": "Create or replace one of your files: specs/<TASK>.json, a file in specs/custom/, or specs/SKIPPED.md.",
     "parameters": {"type": "OBJECT", "properties": {"path": S("Path relative to the project folder."),
                                                     "content": S("The complete new content of the file.")},
                    "required": ["path", "content"]}},
    {"name": "append_log", "description": "Append text to LOG.md.",
     "parameters": {"type": "OBJECT", "properties": {"text": S("The text to append.")}, "required": ["text"]}},
    {"name": "run_check",
     "description": "Run `python tools/check.py <args>` in the project folder and return what it prints. A run can take "
                    "several minutes.",
     "parameters": {"type": "OBJECT",
                    "properties": {"args": S("The arguments, e.g. `specs/<TASK>.json`, `specs/<TASK>.json --only <check>`, "
                                             "`specs/<TASK>.json --harness <check>` or `--status`.")},
                    "required": ["args"]}},
]}]


# ------------------------------------------------------------------------------------------------------------- key, HTTP
def load_key():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    env = ROOT / ".env"
    if not key and env.is_file():
        for line in env.read_text(encoding="utf-8-sig").splitlines():
            m = re.match(r"^\s*(?:export\s+)?GEMINI_API_KEY\s*=\s*(.*?)\s*$", line)
            if m:
                key = m.group(1).strip("'\"")
    if not key:
        raise SystemExit("no GEMINI_API_KEY in the environment or in .env")
    return key


class Api:
    def __init__(self, key, min_interval):
        self.key, self.min_interval, self.last = key, min_interval, 0.0

    def scrub(self, text):
        return str(text).replace(self.key, "<key>")

    def call(self, method, path, body=None, timeout=600):
        wait = self.min_interval - (time.time() - self.last)
        if wait > 0:
            time.sleep(wait)
        self.last = time.time()
        req = urllib.request.Request(f"{BASE}/{path}", method=method,
                                     data=None if body is None else json.dumps(body).encode("utf-8"),
                                     headers={"x-goog-api-key": self.key, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", "replace")
            try:
                return e.code, json.loads(raw)
            except ValueError:
                return e.code, {"error": {"code": e.code, "message": self.scrub(raw[:2000])}}
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            return 0, {"error": {"code": 0, "message": self.scrub(repr(e))}}


def quota_info(err):
    """(daily?, retry seconds, quota ids) of a 429 answer."""
    ids, retry = [], None
    for d in (err.get("error") or {}).get("details") or []:
        for v in d.get("violations") or []:
            ids.append(f"{v.get('quotaId', '?')}={v.get('quotaValue', '?')}")
        if "retryDelay" in d:
            m = re.match(r"([\d.]+)s", str(d["retryDelay"]))
            retry = float(m.group(1)) if m else None
    return any("PerDay" in i for i in ids), retry, ids


# ------------------------------------------------------------------------------------------------------------- sandbox
class Sandbox:
    def __init__(self, ws):
        self.ws = pathlib.Path(ws).resolve()
        rd = lambda f: [l.strip() for l in (self.ws / f).read_text(encoding="utf-8").splitlines() if l.strip()]
        self.pilot, self.rest = rd("PILOT.txt"), rd("REST.txt")
        self.denied, self.counts, self.files = [], collections.Counter(), collections.Counter()

    def _path(self, path):
        p = str(path).strip().replace("\\", "/")
        if not p or p.startswith("/") or re.match(r"^[A-Za-z]:", p) or "\x00" in p:
            return None
        full = (self.ws / p).resolve()
        return full if full == self.ws or self.ws in full.parents else None

    def _deny(self, tool, args, why):
        self.denied.append({"tool": tool, "args": {k: str(v)[:200] for k, v in args.items()}, "reason": why})
        return {"error": why}

    def read_file(self, path):
        full = self._path(path)
        if full is None:
            return self._deny("read_file", {"path": path}, "only files inside the project folder can be read")
        if not full.is_file():
            return {"error": "file does not exist"}
        if full.stat().st_size > 400_000:
            return {"error": "file is too large to read"}
        text = full.read_text(encoding="utf-8", errors="replace")
        self.files[("read", full.relative_to(self.ws).as_posix())] += 1
        return {"path": full.relative_to(self.ws).as_posix(), "lines": text.count("\n") + (not text.endswith("\n")),
                "content": text}

    def list_dir(self, path):
        full = self._path(path)
        if full is None:
            return self._deny("list_dir", {"path": path}, "only folders inside the project folder can be listed")
        if not full.is_dir():
            return {"error": "folder does not exist"}
        return {"path": full.relative_to(self.ws).as_posix() or ".",
                "entries": sorted(q.name + ("/" if q.is_dir() else "") for q in full.iterdir() if q.name != "__pycache__")}

    def _writable(self, rel):
        m = re.fullmatch(r"specs/([A-Za-z0-9_.-]+)\.json", rel)
        if m:
            t = m.group(1)
            return (None if t in self.rest else "the specifications of the PILOT.txt tasks are finished and must not change"
                    if t in self.pilot else "specs/<TASK>.json must name a task listed in REST.txt")
        m = re.fullmatch(r"specs/custom/([A-Za-z0-9_.-]+)\.(v|sv|vh|svh)", rel)
        if m:
            t = m.group(1).split("__")[0]
            return (None if t in self.rest else "files of the PILOT.txt tasks are finished and must not change"
                    if t in self.pilot else "a file in specs/custom/ must start with the name of a REST.txt task and '__'")
        return None if rel == "specs/SKIPPED.md" else \
            "only specs/<TASK>.json, files in specs/custom/ and specs/SKIPPED.md can be written; use append_log for LOG.md"

    def write_file(self, path, content):
        full = self._path(path)
        if full is None:
            return self._deny("write_file", {"path": path}, "only files inside the project folder can be written")
        rel = full.relative_to(self.ws).as_posix()
        why = self._writable(rel)
        if why:
            return self._deny("write_file", {"path": path}, why)
        full.parent.mkdir(parents=True, exist_ok=True)
        with open(full, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        self.files[("write", rel)] += 1
        return {"path": rel, "written_bytes": len(content.encode("utf-8"))}

    def append_log(self, text):
        p = self.ws / "LOG.md"
        old = p.read_text(encoding="utf-8") if p.exists() else ""
        with open(p, "a", encoding="utf-8", newline="\n") as f:
            f.write(("" if old.endswith("\n") or not old else "\n") + text.rstrip("\n") + "\n")
        self.files[("append", "LOG.md")] += 1
        return {"path": "LOG.md", "appended_bytes": len(text.encode("utf-8"))}

    def run_check(self, args):
        tok = str(args).split()
        spec = r"(examples/)?specs/[A-Za-z0-9_.-]+\.json"
        ok = tok == ["--status"] or (len(tok) == 1 and re.fullmatch(spec, tok[0])) or (
            len(tok) == 3 and re.fullmatch(spec, tok[0]) and tok[1] in ("--only", "--harness")
            and re.fullmatch(r"[A-Za-z0-9_]+", tok[2]))
        if not ok:
            return self._deny("run_check", {"args": args}, "the arguments must be `specs/<TASK>.json`, optionally followed "
                              "by `--only <check>` or `--harness <check>`, or `--status`")
        self.counts["status" if tok == ["--status"] else "harness" if "--harness" in tok else "gate"] += 1
        env = {k: v for k, v in os.environ.items() if "API_KEY" not in k.upper()}
        env["PYTHONIOENCODING"] = "utf-8"
        t0 = time.time()
        try:
            r = subprocess.run([sys.executable, "tools/check.py", *tok], cwd=self.ws, env=env, capture_output=True,
                               text=True, encoding="utf-8", errors="replace", timeout=3600)
            out, code = (r.stdout or "") + (("\n" + r.stderr) if r.stderr and r.stderr.strip() else ""), r.returncode
        except subprocess.TimeoutExpired:
            out, code = "the run did not finish within 60 minutes and was stopped", -1
        if len(out) > 30_000:
            out = out[:20_000] + f"\n... ({len(out) - 28_000} characters left out) ...\n" + out[-8_000:]
        return {"command": "python tools/check.py " + " ".join(tok), "exit_code": code,
                "seconds": round(time.time() - t0), "output": out}

    def status(self):
        r = subprocess.run([sys.executable, "tools/check.py", "--status"], cwd=self.ws, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        st = {}
        for line in r.stdout.splitlines():
            m = re.match(r"^  (\S+)\s+(PASS|FAIL|SKIPPED|no spec|not run|changed since last run)$", line)
            if m:
                st[m.group(1)] = m.group(2)
        return st


# ------------------------------------------------------------------------------------------------------------- one run
def now():
    return dt.datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S")


def conversation(api, sb, model, n_tasks, out_root, thinking, max_turns):
    out = pathlib.Path(out_root) / ("api_" + dt.datetime.now(TZ).strftime("%Y%m%d_%H%M%S"))
    out.mkdir(parents=True)
    logf = open(out / "transcript.jsonl", "a", encoding="utf-8", newline="\n")

    def log(kind, **kw):
        logf.write(json.dumps({"t": now(), "kind": kind, **kw}, ensure_ascii=False) + "\n")
        logf.flush()

    before = sb.status()
    message = MESSAGE.format(n=n_tasks)
    gen = {"thinkingConfig": thinking} if thinking else {}
    contents = [{"role": "user", "parts": [{"text": message}]}]
    log("start", model=model, generationConfig=gen, system=SYSTEM, tools=TOOLS, message=message,
        workspace=str(sb.ws), status_before=dict(collections.Counter(before[t] for t in sb.rest)))
    usage, versions, tools_used, ended, turns, bad = collections.Counter(), collections.Counter(), collections.Counter(), None, 0, 0
    quota = None
    while ended is None:
        if turns >= max_turns:
            ended = "max_turns"
            break
        body = {"systemInstruction": {"parts": [{"text": SYSTEM}]}, "contents": contents, "tools": TOOLS}
        if gen:
            body["generationConfig"] = gen
        tries = 0
        while True:
            code, resp = api.call("POST", f"models/{model}:generateContent", body)
            if code == 200:
                break
            tries += 1
            daily, retry, ids = quota_info(resp) if code == 429 else (False, None, [])
            msg = api.scrub((resp.get("error") or {}).get("message", ""))[:600]
            log("http_error", code=code, message=msg, quota=ids, retry_after=retry, attempt=tries)
            print(f"  [{now()}] HTTP {code}: {msg[:160]} {ids}", flush=True)
            if code == 429 and daily:
                ended, quota = "quota_day", ids
                break
            if code in (429, 500, 502, 503, 504, 0) and tries <= 8:
                time.sleep(min(600, (retry + 3) if retry else 15 * 2 ** min(tries, 5)))
                continue
            ended = f"http_{code}"
            quota = ids or None
            break
        if ended:
            break
        um = resp.get("usageMetadata") or {}
        for k in ("promptTokenCount", "candidatesTokenCount", "thoughtsTokenCount", "cachedContentTokenCount", "totalTokenCount"):
            usage[k] += um.get(k) or 0
        versions[resp.get("modelVersion", "?")] += 1
        cand = (resp.get("candidates") or [{}])[0]
        content = cand.get("content") or {}
        parts = content.get("parts") or []
        log("response", turn=turns, finishReason=cand.get("finishReason"), usage=um, modelVersion=resp.get("modelVersion"),
            responseId=resp.get("responseId"), content=content, promptFeedback=resp.get("promptFeedback"))
        calls = [p["functionCall"] for p in parts if "functionCall" in p]
        if not parts or (not calls and cand.get("finishReason") not in ("STOP", None)):
            bad += 1
            if bad > 3:
                ended = "empty_or_malformed_response"
            continue                                   # ask again with the same history
        turns += 1
        contents.append({"role": content.get("role", "model"), "parts": parts})       # verbatim, with thought signatures
        if not calls:
            ended = "final"
            break
        answers = []
        for c in calls:
            name, args = c.get("name"), c.get("args") or {}
            tools_used[name] += 1
            try:
                fn = {"read_file": lambda: sb.read_file(args.get("path", "")),
                      "list_dir": lambda: sb.list_dir(args.get("path", ".")),
                      "write_file": lambda: sb.write_file(args.get("path", ""), str(args.get("content", ""))),
                      "append_log": lambda: sb.append_log(str(args.get("text", ""))),
                      "run_check": lambda: sb.run_check(args.get("args", ""))}.get(name)
                result = fn() if fn else sb._deny(str(name), args, "there is no such function")
            except Exception as e:  # noqa: BLE001  (a tool error is reported to the model, never raised)
                result = {"error": f"{type(e).__name__}: {e}"[:300]}
            log("tool", name=name, args=args, result=result)
            fr = {"name": name, "response": result}
            if c.get("id"):
                fr["id"] = c["id"]
            answers.append({"functionResponse": fr})
            shown = args.get("path") or args.get("args") or ""
            print(f"  [{now()}] {name} {str(shown)[:90]}" + (f" -> {result['error'][:80]}" if "error" in result else
                  f" -> exit {result['exit_code']} in {result['seconds']} s" if name == "run_check" else ""), flush=True)
        contents.append({"role": "user", "parts": answers})
    after = sb.status()
    done = [t for t in sb.rest if after.get(t) in ("PASS", "SKIPPED") and before.get(t) not in ("PASS", "SKIPPED")]
    final_text = "".join(p.get("text", "") for p in (contents[-1].get("parts") or []) if not p.get("thought")) \
        if ended == "final" else ""
    summary = {
        "conversation_id": out.name, "app": "Gemini API, n4/api_author.py", "model": model, "model_versions": dict(versions),
        "generationConfig": gen, "workspace": str(sb.ws), "timezone": "UTC+06:00",
        "user_messages": [message], "ended": ended, "quota": quota, "model_turns": turns,
        "tool_calls": dict(tools_used), "gate_runs": sb.counts["gate"], "status_runs": sb.counts["status"],
        "harness_prints": sb.counts["harness"],
        "files_read": sum(v for (k, _), v in sb.files.items() if k == "read"),
        "files_written": sorted(p for (k, p) in sb.files if k == "write"),
        "log_appends": sb.files[("append", "LOG.md")],
        "denied_calls": sb.denied, "tokens": dict(usage),
        "rest_status_before": dict(collections.Counter(before.get(t, "?") for t in sb.rest)),
        "rest_status_after": dict(collections.Counter(after.get(t, "?") for t in sb.rest)),
        "tasks_finished": done, "final_report": final_text,
    }
    log("end", **{k: summary[k] for k in ("ended", "quota", "model_turns", "tokens", "tasks_finished")})
    logf.close()
    (out / "process_summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    render(out)
    sb.denied, sb.counts, sb.files = [], collections.Counter(), collections.Counter()
    return summary


def render(out):
    """transcript.md from transcript.jsonl (long tool results are shortened; the jsonl has everything)."""
    def short(text, n=6000):
        return text if len(text) <= n else text[:n * 2 // 3] + f"\n... ({len(text) - n} characters left out; see transcript.jsonl) ...\n" + text[-n // 3:]

    def block(text, lang=""):
        f = "`" * max([3] + [len(m) + 1 for m in re.findall(r"`{3,}", text)])
        return f"{f}{lang}\n{text.rstrip()}\n{f}\n"

    md = []
    for line in (out / "transcript.jsonl").read_text(encoding="utf-8").splitlines():
        e = json.loads(line)
        if e["kind"] == "start":
            md += [f"# Gemini API conversation {out.name}\n", f"Model `{e['model']}`, settings `{json.dumps(e['generationConfig'])}`, "
                   f"started {e['t']} (UTC+06:00).\n", "## System instruction\n", block(e["system"]),
                   "## Functions\n", block(json.dumps(e["tools"], indent=1), "json"), f"## User · {e['t']}\n", block(e["message"])]
        elif e["kind"] == "response":
            u = e.get("usage") or {}
            md.append(f"## Model · turn {e['turn']} · {e['t']} · tokens in {u.get('promptTokenCount', 0)}, "
                      f"out {u.get('candidatesTokenCount', 0)}, thinking {u.get('thoughtsTokenCount', 0)}\n")
            for p in (e.get("content") or {}).get("parts") or []:
                if p.get("thought") and p.get("text"):
                    md.append("**Thinking (summary)**\n\n" + block(p["text"]))
                elif "functionCall" in p:
                    md.append(f"**Call `{p['functionCall'].get('name')}`**\n\n"
                              + block(short(json.dumps(p["functionCall"].get("args") or {}, indent=1, ensure_ascii=False)), "json"))
                elif p.get("text"):
                    md.append(p["text"].rstrip() + "\n")
        elif e["kind"] == "tool":
            r = e["result"]
            body = r.get("content") or r.get("output") or json.dumps(r, indent=1, ensure_ascii=False)
            head = {k: v for k, v in r.items() if k not in ("content", "output")}
            md.append(f"**Result of `{e['name']}`** `{json.dumps(head, ensure_ascii=False)}`\n\n" + block(short(str(body))))
        elif e["kind"] == "http_error":
            md.append(f"*HTTP {e['code']} at {e['t']}: {e['message'][:300]} {e.get('quota') or ''}*\n")
        elif e["kind"] == "end":
            md.append(f"## End · {e['t']}\n\n" + block(json.dumps({k: v for k, v in e.items() if k not in ('t', 'kind')}, indent=1), "json"))
    with open(out / "transcript.md", "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(md))


# ------------------------------------------------------------------------------------------------------------- CLI
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--ping", action="store_true")
    ap.add_argument("--model", default="gemini-4-hydrogen")
    ap.add_argument("--thinking", default='{"thinkingLevel": "high", "includeThoughts": true}',
                    help="generationConfig.thinkingConfig as JSON; '' for the model's default")
    ap.add_argument("--workspace", default="D:/RTL_N4_workspace")
    ap.add_argument("--out", default="D:/RTL_N4_transcripts")
    ap.add_argument("--tasks", type=int, default=5, help="tasks per conversation")
    ap.add_argument("--repeat", type=int, default=1, help="conversations to run at most")
    ap.add_argument("--max-turns", type=int, default=80)
    ap.add_argument("--min-interval", type=float, default=5.0, help="seconds between API requests")
    a = ap.parse_args()
    api = Api(load_key(), a.min_interval)
    thinking = json.loads(a.thinking) if a.thinking.strip() else None
    if a.probe:
        token, n, names = "", 0, []
        while True:
            code, r = api.call("GET", "models?pageSize=200" + (f"&pageToken={token}" if token else ""))
            if code != 200:
                raise SystemExit(f"HTTP {code}: {api.scrub((r.get('error') or {}).get('message', ''))[:300]}")
            for m in r.get("models", []):
                n += 1
                names.append(m.get("name", "").replace("models/", ""))
                if re.search(r"gemini-4|hydrogen", m.get("name", "") + m.get("displayName", ""), re.I):
                    print(m.get("name"), "|", m.get("displayName"), "| in", m.get("inputTokenLimit"), "out",
                          m.get("outputTokenLimit"), "|", ",".join(m.get("supportedGenerationMethods", [])),
                          "| thinking" if m.get("thinking") else "")
            token = r.get("nextPageToken", "")
            if not token:
                break
        print(n, "models visible to this key:", ", ".join(sorted(names)))
        return 0
    if a.ping:
        body = {"contents": [{"role": "user", "parts": [{"text": "Reply with the single word OK."}]}]}
        if thinking:
            body["generationConfig"] = {"thinkingConfig": thinking}
        code, r = api.call("POST", f"models/{a.model}:generateContent", body)
        if code != 200:
            print("HTTP", code, api.scrub((r.get("error") or {}).get("message", ""))[:500], quota_info(r)[2])
            return 1
        c = (r.get("candidates") or [{}])[0]
        print("modelVersion", r.get("modelVersion"), "| finish", c.get("finishReason"), "| usage", r.get("usageMetadata"))
        for p in (c.get("content") or {}).get("parts") or []:
            print("  part:", {k: (v if k != "thoughtSignature" else f"<{len(str(v))} chars>") for k, v in p.items()})
        return 0
    sb = Sandbox(a.workspace)
    idle = 0
    for i in range(a.repeat):
        st = sb.status()
        left = [t for t in sb.rest if st.get(t) not in ("PASS", "SKIPPED")]
        print(f"[{now()}] conversation {i + 1}/{a.repeat}: {len(left)} of {len(sb.rest)} REST tasks left", flush=True)
        if not left:
            print("REST.txt is finished")
            return 0
        s = conversation(api, sb, a.model, a.tasks, a.out, thinking, a.max_turns)
        print(f"[{now()}] ended: {s['ended']}; finished {len(s['tasks_finished'])}: {s['tasks_finished']}; turns "
              f"{s['model_turns']}; gate runs {s['gate_runs']}; denied {len(s['denied_calls'])}; tokens {s['tokens']}; "
              f"-> {a.out}/{s['conversation_id']}", flush=True)
        if s["ended"] == "quota_day":
            print("DAILY QUOTA REACHED:", s["quota"])
            return 3
        if s["ended"] not in ("final", "max_turns"):
            print("STOPPED:", s["ended"], s["quota"] or "")
            return 2
        idle = 0 if s["tasks_finished"] else idle + 1
        if idle >= 2:
            print("STOPPED: two conversations in a row finished no task")
            return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
