#!/usr/bin/env python3
"""Give a task to the cheapest model likely to pass it, within a budget.

    tools/run_task.py docs/tasks/<name>.md [--level 1|2|3] [--tool antigravity|copilot|claude]

Level 1: gemma4:12b through Cline, one file.   Level 2: Antigravity, Copilot or Claude Sonnet, a slice from a spec.
Level 3: Claude Opus, only when the task says so.
A task gets three tries: two with the first tool, the last with a stronger or another one. Then Claude Code takes it over.
A task header may name a `role` from .agents/roles/<name>.md; it leads the prompt and can set the level.
Every run is logged by usage.py. See docs/token-control.md.
"""
import argparse
import fcntl
import fnmatch
import json
import os
import shutil
import signal
import subprocess
import sys
import threading
import time
import uuid
from collections import Counter
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

import branches
import claims
import repos
import usage
from trim import failures_only

ROOT = usage.ROOT
WORK = ROOT / ".gemma"
SHARED = repos.MAIN / ".gemma"
ROLES = ROOT / ".agents" / "roles"

# Gemma's window is 32K. These limits keep it from ever filling up.
MAX_TASK_TOKENS = 10_000
MAX_READ_FILES = 3
ROTATE_AT = 24_000
WINDOW_FULL = "window nearly full"
QUOTA_USED = "quota used up"
DID_NOT_START = "did not start"
OFF_FILE = SHARED / "off.json"
OFF_HOURS = 24

TRIES = 3        # the first one and two more, for the whole task (the owner's rule)
SAME_TOOL = 2    # after two misses, fresh eyes help more than a third time
REPEAT_RUNS = 5
TEST_PATTERNS = ("test_*.py", "*.test.ts", "*.test.tsx", "*.stories.tsx", "*.spec.ts", "*Tests.cs")


@dataclass(frozen=True)
class Runner:
    tool: str
    level: int
    model: str
    sessions: int             # Gemma: a full window starts a new session, which is not a new try
    seconds: int              # Gemma: per session. Others: for the whole level.
    window: int = 0           # start a new session at this context size
    budget: int = 0           # stop the level at this many fresh tokens (in + out)


GEMMA = Runner("gemma", 1, os.environ.get("WH_MODEL", "gemma4:12b"), sessions=4, seconds=600, window=ROTATE_AT)
ANTIGRAVITY = Runner("antigravity", 2, os.environ.get("COACH_AGY_MODEL", ""), sessions=3, seconds=900, budget=300_000)
COPILOT = Runner("copilot", 2, os.environ.get("COACH_COPILOT_MODEL", "gpt-6.1-terra"), sessions=3, seconds=900, budget=300_000)
SONNET = Runner("claude", 2, "sonnet", sessions=3, seconds=900, budget=300_000)
OPUS = Runner("claude", 3, "opus", sessions=3, seconds=1200, budget=400_000)

COPILOT_USAGE = WORK / f"copilot-{os.getpid()}.json"  # one per run: several tasks may run at once


@dataclass
class Task:
    name: str
    edit: list[str]
    read: list[str]
    verify: str
    text: str
    level: int | None = None
    role: str | None = None
    role_text: str = ""
    role_level: int | None = None
    repeat: str = ""


@dataclass
class Session:
    ended: str = "finished"
    id: str = ""
    model: str = ""
    calls: dict = field(default_factory=dict)
    credits: float | None = None

    def total(self):
        return dict(sum((Counter(c) for c in self.calls.values()), Counter()))

    def fresh(self):
        return sum(c["tokens_in"] + c["tokens_out"] for c in self.calls.values())


# --- tasks and routing --------------------------------------------------------

def read_header(path):
    _, head, text = path.read_text().split("---\n", 2)
    fields = {k.strip(): v.strip() for k, v in (line.split(":", 1) for line in head.splitlines() if line.strip())}
    return fields, text.strip()


def load_role(name):
    file = ROLES / f"{name}.md"
    if not file.is_file():
        known = ", ".join(sorted(p.stem for p in ROLES.glob("*.md"))) or "none"
        sys.exit(f"There is no role {name}. Known: {known}")
    fields, text = read_header(file)
    if "tools" in fields:
        tools = {t.strip() for t in fields["tools"].split(",") if t.strip()}
        if not tools & {"Edit", "Write"}:
            sys.exit(f"{name} may not edit files")
    return text, int(fields["level"]) if "level" in fields else None


def load(path):
    fields, text = read_header(path)
    names = lambda key: [f.strip() for f in fields.get(key, "").split(",") if f.strip()]
    level = int(fields["level"]) if "level" in fields else None
    role = fields.get("role") or None
    role_text, role_level = load_role(role) if role else ("", None)
    if not fields.get("verify"):
        sys.exit("Task header needs a non-empty verify:.")
    if "repeat" in fields and not fields["repeat"]:
        sys.exit("Task header repeat: cannot be empty.")
    return Task(path.stem, names("edit"), names("read"), fields["verify"], text, level, role, role_text, role_level, fields.get("repeat", ""))


def content(name):
    file = ROOT / name
    return file.read_text() if file.is_file() else ""


def estimate(task):
    """A cautious size check before a run. It is only used to refuse big tasks, never logged."""
    return int(len(task.role_text + task.text + "".join(content(f) for f in task.edit + task.read)) / 3.5)


def too_big_for_gemma(task):
    if len(task.edit) != 1 or (ROOT / task.edit[0]).is_dir():
        return "edits more than one file"
    if len(task.read) > MAX_READ_FILES:
        return f"reads more than {MAX_READ_FILES} files"
    if estimate(task) > MAX_TASK_TOKENS:
        return f"needs about {estimate(task)} tokens, the limit is {MAX_TASK_TOKENS}"
    return ""


def off_tools():
    """Tools whose quota was used up in the last 24 hours: {tool: retry_after_text}."""
    try:
        data = json.loads(OFF_FILE.read_text())
    except (OSError, ValueError):
        return {}
    if not isinstance(data, dict):
        return {}
    now = datetime.now(timezone.utc)
    active = {}
    for tool, value in data.items():
        if not isinstance(tool, str) or not isinstance(value, str):
            continue
        try:
            until = datetime.fromisoformat(value)
        except ValueError:
            continue
        if until.tzinfo is None:
            until = until.replace(tzinfo=timezone.utc)
        if until > now:
            active[tool] = until.strftime("%Y-%m-%d %H:%M UTC")
    return active


def mark_off(tool):
    """Remember that a tool's quota is used up for the next 24 hours."""
    SHARED.mkdir(exist_ok=True)
    until = datetime.now(timezone.utc) + timedelta(hours=OFF_HOURS)
    try:
        data = json.loads(OFF_FILE.read_text())
    except (OSError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    data[tool] = until.isoformat(timespec="seconds")
    fresh = OFF_FILE.with_suffix(".tmp")
    fresh.write_text(json.dumps(data))
    fresh.replace(OFF_FILE)
    return until.strftime("%Y-%m-%d %H:%M UTC")


def available_level2(skip):
    off = off_tools()
    return [r for r in (ANTIGRAVITY, COPILOT) if r.tool not in skip and r.tool not in off and shutil.which(COMMANDS[r.tool][0])]


def second_level(records, wanted=None, role=None):
    """Antigravity or Copilot when installed, Sonnet only when neither is."""
    off = off_tools()
    if wanted:
        if wanted in off:
            other = available_level2({wanted})
            taker = other[0] if other else None
            tail = f"{taker.tool} takes over." if taker else "Claude Code takes over."
            print(f"{wanted} is off: its quota is used up. Next try after {off[wanted]}. {tail}", flush=True)
            return taker
        return {"claude": SONNET, "copilot": COPILOT, "antigravity": ANTIGRAVITY}[wanted]
    available = available_level2(set())
    if not available:
        if any(r.tool in off and shutil.which(COMMANDS[r.tool][0]) for r in (ANTIGRAVITY, COPILOT)):
            print("No level 2 tool left: quota is used up. Claude Code takes over.", flush=True)
            return None
        return SONNET
    if len(available) == 1:
        return available[0]
    runs = {r.tool: [x for x in usage.judged(usage.scripted_runs(records, r.tool))
                     if x.get("level") == 2 and x.get("role") == role] for r in available}
    if all(len(runs[r.tool]) >= usage.ENOUGH_RUNS for r in available):
        return min(available, key=lambda r: (usage.per_pass(runs[r.tool]) is None, usage.per_pass(runs[r.tool]) or 0))
    return min(available, key=lambda r: len(runs[r.tool]))


def route(task, records):
    """Return (starting level, why)."""
    if task.level:
        return task.level, "set in the task"
    if task.role_level:
        return task.role_level, f"set by the role {task.role}"
    if too_big_for_gemma(task):
        return 2, too_big_for_gemma(task)
    recent = usage.judged(usage.scripted_runs(records, "gemma"))[-20:]
    if len(recent) >= usage.ENOUGH_RUNS and usage.pass_rate(recent) < usage.LOW_PASS_RATE:
        return 2, f"gemma passes only {usage.pass_rate(recent):.0%}"
    return 1, "one small file"


# --- keeping a run inside its files -------------------------------------------

def lock_lane(name):
    """Wait for one lane file. The system frees it when the file closes or this process ends."""
    folder = SHARED if name == "gemma" else WORK  # there is one Gemma for all copies
    folder.mkdir(exist_ok=True)
    lane = open(folder / f"{name}.lane", "w")
    try:
        fcntl.flock(lane, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print(f"Waiting: another task is at work in {'Gemma' if name == 'gemma' else name}.", flush=True)
        fcntl.flock(lane, fcntl.LOCK_EX)
    return lane


def wait_for_lane(task):
    """One task at a time in each repo: two would break each other's build. Tasks for different repos run side by side.
    The system frees a lane when this process ends, also after a crash."""
    return [lock_lane(name) for name in sorted({repos.home(e)[0] or "shared" for e in task.edit})]  # sorted: two tasks never wait for each other


def owner_of(task):
    return f"task:{task.name}:{os.getpid()}"


def claim(task):
    """Take the task's files, or stop. Files the calling Claude session was editing are handed over."""
    session = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    claims.release(f"claude:{session[-12:]}", task.edit)
    if problem := claims.take(owner_of(task), task.edit):
        sys.exit(f"Not started. {problem}")
    os.environ["COACH_OWNER"] = owner_of(task)  # the hooks of the tools we start read this


def changed_files(task):
    """Every file that differs from HEAD in the repos of the task, with its content (None when deleted).
    Somebody else may be at work in the other repos, so what changes there is never ours to undo."""
    ours = {repos.home(e)[0] for e in task.edit}
    return {n: (ROOT / n).read_bytes() if (ROOT / n).is_file() else None for n in repos.changed() if repos.home(n)[0] in ours}


def allowed(name, task):
    return any(name == e or name.startswith(e.rstrip("/") + "/") for e in task.edit)


def committed_version(name):
    return repos.committed(name) if repos.in_last_commit(name) else None


def undo_strays(start, task, since):
    """Put back every file the model touched outside its task. Copies go to .gemma/strays.
    A new file that git does not know may be the owner's, so it stays and is only named."""
    before, commits = start
    after = changed_files(task)
    clean = b"\0clean"
    others = claims.protected(owner_of(task), since)  # another agent's work is not ours to undo
    strays = [n for n in {**before, **after} if not allowed(n, task) and before.get(n, clean) != after.get(n, clean)
              and not any(claims.overlap(n, o) for o in others)
              and (n not in commits or commits[n] == committed_version(n))]
    new = [n for n in strays if n not in before and not repos.in_last_commit(n) and not repos.tracked([n])]
    if new:
        print(f"  New, not part of the task, left in place: {', '.join(new)}", flush=True)
    strays = [n for n in strays if n not in new]
    for name in strays:
        file = ROOT / name
        if after.get(name) is not None:  # never lose anything: it may be someone else's edit
            kept = WORK / "strays" / name
            kept.parent.mkdir(parents=True, exist_ok=True)
            kept.write_bytes(after[name])
        original = before.get(name)
        if name not in before or after.get(name) is None:
            repos.unstage(name)  # `git mv` and `git rm` stage what they do
        if name not in before:
            original = committed_version(name)
        if original is None:
            file.unlink(missing_ok=True)
        else:
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(original)
    return strays


# --- the three tools ----------------------------------------------------------

COMMANDS = {
    "gemma": [os.environ.get("CLINE_BIN", "cline"), "--act", "--auto-approve", "true", "--json",
              "--data-dir", str(WORK / "cline"), "-P", "ollama"],
    # --no-server: the run must see COACH_SCRIPTED, a shared server would not.
    # Nobody can answer a prompt here and one denied command ends the run, so looking around is allowed. Never saved.
    "antigravity": [os.environ.get("AGY_BIN", "agy"), "--no-server", "--sandbox", "--mode", "accept-edits", "--output-format", "stream-json",
                    "--settings", json.dumps({"permissions": {"allow": [f"command({c})" for c in ("ls", "grep", "rg", "head", "wc")]}})],
    # Project settings only and no connectors: that halves the tokens spent before the first word.
    "claude": [os.environ.get("CLAUDE_BIN", "claude"), "--setting-sources", "project", "--strict-mcp-config",
               "--permission-mode", "acceptEdits", "--output-format", "stream-json", "--verbose", "--allowedTools",
               "Read,Edit,Write,Glob,Grep,Skill,Bash(dotnet build:*),Bash(dotnet ef migrations add:*),Bash(npm run:*)"],
    # No connectors, and only the commands that build and test. Whatever no rule allows is refused.
    # The credit limit is the brake, because tokens are only known at the end.
    "copilot": [os.environ.get("COPILOT_BIN", "copilot"), "--reasoning-effort", "medium", "--output-format", "json",
                "--no-ask-user", "--no-auto-update", "--disable-builtin-mcps", "--trust-folder", "--max-ai-credits", "60",
                "--available-tools", "view,apply_patch,edit,create,glob,rg,grep,skill,bash,read_bash", "--allow-tool", "write",
                *(a for c in ("dotnet build", "dotnet test", "npm run", "npx vitest") for a in ("--allow-tool", f"shell({c}:*)")),
                "--usage-output-file", str(COPILOT_USAGE)],
}


def command_for(runner, prompt):
    model = ["-m" if runner.tool == "gemma" else "--model", runner.model] if runner.model else []
    end = [prompt] if runner.tool == "gemma" else ["-p", prompt]
    return [*COMMANDS[runner.tool], *model, *end]


def note_call(session, tool, message):
    """Record the usage in one line of a tool's live output, as reported by the tool."""
    if tool == "gemma":
        event = message.get("event") or {}
        if event.get("type") == "usage":
            session.calls[len(session.calls)] = {"tokens_in": event.get("inputTokens", 0), "tokens_cached": event.get("cacheReadTokens", 0),
                                                 "tokens_out": event.get("outputTokens", 0)}
    elif tool == "antigravity":
        session.id = message.get("conversation_id") or session.id
        step = message.get("step_update") or {}
        if step.get("usage"):
            session.calls[step["step_index"]] = usage.agy_call(step["usage"])
    elif tool == "copilot":
        data = message.get("data") if isinstance(message.get("data"), dict) else {}
        if message.get("type") == "session.start":
            session.id = data.get("sessionId") or session.id
        elif message.get("type") == "session.error" and (
            data.get("errorType") == "quota" or data.get("errorCode") == "quota_exceeded" or data.get("statusCode") == 402
        ):
            session.ended = QUOTA_USED
    else:
        session.id = message.get("session_id") or session.id
        if message.get("type") == "assistant":
            session.calls[message["message"]["id"]] = usage.claude_call(message["message"].get("usage") or {})


def settle_copilot(session):
    """Copilot writes its tokens and credits to a file at the end; a missing or broken one leaves them at 0."""
    try:
        report = json.loads(COPILOT_USAGE.read_text())
    except (OSError, ValueError):
        return
    finally:
        COPILOT_USAGE.unlink(missing_ok=True)
    if not isinstance(report, dict):
        return
    nano = report.get("totalNanoAiu")
    if isinstance(nano, (int, float)) and not isinstance(nano, bool):
        session.credits = nano / 10**9
    metrics = report.get("modelMetrics")
    if not isinstance(metrics, dict):
        return
    totals = {}
    for model, info in metrics.items():
        u = info.get("usage") if isinstance(info, dict) else None
        if not isinstance(u, dict):
            continue
        values = [u.get(k, 0) for k in ("inputTokens", "cacheReadTokens", "outputTokens")]
        if not all(isinstance(v, int) and not isinstance(v, bool) for v in values):
            return
        tokens_in, cached, tokens_out = values
        totals[model] = {"tokens_in": tokens_in - cached, "tokens_cached": cached, "tokens_out": tokens_out}
    if totals:
        session.model = max(totals, key=lambda m: totals[m]["tokens_out"])
        session.calls = totals


def settle(session, runner):
    """Take the final numbers from the transcript: live output can be cut short, and it hides the exact model."""
    session.model = runner.model
    if runner.tool == "copilot":
        settle_copilot(session)
        return
    path = {"claude": lambda: next((p for p in usage.claude_transcripts() if p.stem == session.id), None),
            "antigravity": lambda: usage.agy_transcript(session.id) if session.id else None}.get(runner.tool, lambda: None)()
    if path:
        totals, _ = usage.READERS[runner.tool](path)
        if totals:
            session.model = max(totals, key=lambda m: totals[m]["tokens_out"])
            session.calls = dict(totals)


def stop_group(pid, sig):
    """Cline is a wrapper: stopping only the program we started would leave the real one running."""
    try:
        os.killpg(pid, sig)
    except ProcessLookupError:
        pass


def run_session(runner, prompt, limits):
    """Run once. `limits` is (seconds, fresh tokens) left; either can end the session early."""
    seconds, budget = limits
    session = Session()
    if runner.tool == "copilot":
        WORK.mkdir(exist_ok=True)
        COPILOT_USAGE.unlink(missing_ok=True)
    env = {**os.environ, "CLINE_TRUST_WORKSPACE": "1", "COACH_SCRIPTED": "1"}
    if runner.tool == "copilot":
        env["COPILOT_CLI"] = "1"
    else:
        env.pop("COPILOT_CLI", None)
    process = subprocess.Popen(command_for(runner, prompt), cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                               stdin=subprocess.DEVNULL, text=True, start_new_session=True, env=env)

    def end(reason):
        if session.ended != "finished":
            return
        session.ended = reason
        stop_group(process.pid, signal.SIGTERM)
        killer = threading.Timer(5, stop_group, [process.pid, signal.SIGKILL])
        killer.daemon = True
        killer.start()

    timer = threading.Timer(seconds, end, ["time budget"])
    timer.start()
    # Stopping the runner ends the session but not the loop below: the tokens are spent, so they are still counted.
    handlers = {s: signal.signal(s, lambda *_: end("interrupted")) for s in (signal.SIGINT, signal.SIGTERM)}
    for line in process.stdout:
        try:
            note_call(session, runner.tool, json.loads(line))
        except ValueError:
            continue
        if not session.calls or session.ended != "finished":
            continue
        if runner.window and sum(list(session.calls.values())[-1].values()) >= runner.window:
            end(WINDOW_FULL)
        elif budget and session.fresh() >= budget:
            end("token budget")
    process.wait()
    timer.cancel()
    for number, handler in handlers.items():
        signal.signal(number, handler)
    settle(session, runner)
    return session


# --- one level ------------------------------------------------------------------

def build_prompt(task, runner, handoff):
    files = ", ".join(task.read) or "nothing else"
    scope = f"\nEdit only {', '.join(task.edit)}. "
    if runner.level == 1:
        scope += f"Read only that file and: {files}. Do not run builds or tests; that is done for you.\nStop as soon as the file is saved."
    else:
        listing = "\n".join(repos.tracked(task.edit)[:150])
        scope += (f"Start with: {files}. Read the matching project skill first and nothing you do not need. Do not search the web. "
                  "The checks run after you finish, so do not run the test suite. Use your file tools instead of shell commands. "
                  f"Finish with one sentence.\n\nFiles that exist now:\n{listing}")
    return "\n".join(filter(None, [task.role_text, task.text, scope, handoff]))


def write_handoff(task, session, failure):
    """All the next session needs to know. Short on purpose."""
    diff = repos.diff(task.edit) or "\n".join(content(f) for f in task.edit)
    return "\n".join(filter(None, [
        f"\nA previous session worked on this and stopped: {session.ended}. Its changes are already saved.",
        f"What it did so far:\n{diff[:4000]}" if diff.strip() else "",
        f"The checks failed. Fix this:\n{failure}" if failure else "",
    ]))


NO_CHANGE = "No file was changed."


def first_check(task):
    """Run verify once before any session starts. Stop with exit 2 if it passes or cannot run."""
    result = subprocess.run(task.verify, shell=True, cwd=ROOT, capture_output=True, text=True)
    if result.returncode == 0:
        print("Not started. The check passes before any work is done, so it proves nothing.", file=sys.stderr)
        sys.exit(2)
    output = (result.stdout + result.stderr).strip()
    if result.returncode in (126, 127) or "syntax error" in result.stderr.lower():
        head = "\n".join(output.splitlines()[:5])
        print(f"Not started. The check cannot run (exit {result.returncode})." + (f"\n{head}" if head else ""), file=sys.stderr)
        sys.exit(2)
    reason = failures_only(output) or output or "no output"
    print(f"The check fails now, as it should: {reason.splitlines()[0][:160]}", flush=True)


def is_test_file(path):
    name = Path(path).name
    return any(fnmatch.fnmatch(name, pattern) for pattern in TEST_PATTERNS)


def changed_test_file(before, after):
    return any(is_test_file(p) and before.get(p) != after.get(p) for p in {*before, *after})


def check(task, original):
    """Return what failed, or an empty string."""
    after = snapshot(task)
    if after == original:
        return NO_CHANGE
    result = subprocess.run(task.verify, shell=True, cwd=ROOT, capture_output=True, text=True)
    if result.returncode:
        return failures_only(result.stdout + result.stderr) or "The check failed."
    if not changed_test_file(original, after):
        return ""
    command = task.repeat or task.verify
    for run in range(2, REPEAT_RUNS + 1):
        result = subprocess.run(command, shell=True, cwd=ROOT, capture_output=True, text=True)
        if result.returncode:
            output = failures_only(result.stdout + result.stderr) or "The check failed."
            return f"Passed at first, then failed in run {run} of {REPEAT_RUNS}: the test depends on chance or on time.\n{output}"
    print(f"The new tests passed {REPEAT_RUNS} times.", flush=True)
    return ""


def snapshot(task):
    files = [p for e in task.edit for p in ([ROOT / e] if not (ROOT / e).is_dir() else sorted((ROOT / e).rglob("*")))]
    return {str(p): p.read_bytes() for p in files if p.is_file()}


def tries(sessions):
    return sum(s.ended not in (WINDOW_FULL, QUOTA_USED, DID_NOT_START) for s in sessions)


def run_level(runner, task, handoff, limit):
    """Let one tool try, `limit` times at most."""
    """Return (record for the ledger, handoff for whoever comes next)."""
    original, started, sessions = snapshot(task), time.monotonic(), []
    failure = "not started"
    while failure and len(sessions) < runner.sessions and tries(sessions) < limit:
        used = sum(s.fresh() for s in sessions)
        left = runner.seconds if runner.level == 1 else runner.seconds - (time.monotonic() - started)
        since = time.time()
        before = changed_files(task)
        commits = {n: committed_version(n) for n in before}
        before_snap = snapshot(task)
        session = run_session(runner, build_prompt(task, runner, handoff), (left, runner.budget and runner.budget - used))
        sessions.append(session)
        strays = undo_strays((before, commits), task, since)
        if session.ended == QUOTA_USED:
            failure = "Quota used up."
        else:
            try:
                failure = "Interrupted." if session.ended == "interrupted" else check(task, original)
            except (KeyboardInterrupt, SystemExit):
                session.ended, failure = "interrupted", "Interrupted."
            if session.ended == "finished" and session.fresh() == 0 and snapshot(task) == before_snap:
                session.ended = DID_NOT_START
        if session.ended not in (QUOTA_USED, DID_NOT_START):
            handoff = write_handoff(task, session, failure)
        print(f"  Session {len(sessions)}: {session.ended}, {session.fresh():,} tokens in and out, checks {'failed' if failure else 'passed'}"
              + (f", undid {', '.join(strays)}" if strays else ""), flush=True)
        if session.ended in ("interrupted", QUOTA_USED, DID_NOT_START) or runner.level > 1 and session.ended.endswith("budget"):
            break

    totals = Counter()
    for session in sessions:
        totals.update(session.total())
    ended = sessions[-1].ended
    if not failure:
        stopped = "checks passed"
    elif ended in ("interrupted", QUOTA_USED, DID_NOT_START) or runner.level > 1 and ended.endswith("budget"):
        stopped = ended
    elif failure == NO_CHANGE and runner.level > 1:
        stopped = "nothing written"  # a denied permission or an outage: a bigger model would not help
    else:
        stopped = "checks failed"
    credits = [s.credits for s in sessions if s.credits is not None]
    return {"id": uuid.uuid4().hex, "at": usage.now(), "kind": "scripted", "tool": runner.tool,
            "model": sessions[-1].model or "unknown", "task": task.name, "role": task.role, "level": runner.level,
            **{k: totals[k] for k in ("tokens_in", "tokens_cached", "tokens_out")},
            "credits": round(sum(credits), 2) if credits else None,
            "seconds": round(time.monotonic() - started), "sessions": len(sessions), "tries": tries(sessions),
            "session_ids": [s.id for s in sessions if s.id],
            "passed": None if stopped in ("interrupted", QUOTA_USED, DID_NOT_START) else not failure, "stopped": stopped}, handoff


def after(runner, records, task):
    """Who gets the last try, or None when the same tool has to do it."""
    if runner.level == 1:
        return second_level(records, role=task.role)
    others = available_level2({runner.tool})
    return others[0] if runner.level == 2 and others else None


def climb(task, options, start):
    """Run the task until its checks pass or its tries are used up. Return the last record and handoff."""
    (level, why), handoff, records, left = start, "", usage.load(), TRIES
    kind = "canary" if options.canary else "scripted"
    if options.canary and options.tool and level == 2:
        runner = {"claude": SONNET, "copilot": COPILOT, "antigravity": ANTIGRAVITY}[options.tool]
    else:
        runner = {1: replace(GEMMA, window=options.window), 2: second_level(records, options.tool, task.role), 3: OPUS}[level]
    if not runner:
        return {"id": uuid.uuid4().hex, "at": usage.now(), "kind": kind, "tool": options.tool,
                "model": "unknown", "task": task.name, "role": task.role, "level": level,
                "tokens_in": 0, "tokens_cached": 0, "tokens_out": 0, "credits": None,
                "seconds": 0, "sessions": 0, "tries": 0, "session_ids": [],
                "passed": None, "stopped": QUOTA_USED, "routed": why, "escalated_to": None}, handoff
    skip = set()
    while True:
        skip.add(runner.tool)
        if options.budget and runner.level > 1:
            runner = replace(runner, budget=options.budget)
        print(f" {runner.tool} {runner.model}".rstrip(), flush=True)
        following = None if options.canary else after(runner, records, task)
        if following and following.tool in skip:
            following = None
        lane = lock_lane("gemma") if runner.level == 1 else None
        try:
            record, handoff = run_level(runner, task, handoff, min(SAME_TOOL, left) if following else left)
        finally:
            if lane:
                lane.close()
        stopped = record["stopped"]
        if stopped not in (QUOTA_USED, DID_NOT_START):
            left -= max(record["tries"], 1)
        record["kind"] = kind
        record["routed"] = why
        if stopped == QUOTA_USED:
            until = mark_off(runner.tool)
            if following and following.tool in off_tools():
                following = None
            taker = f"{following.tool} takes over." if following else "Claude Code takes over."
            print(f"{runner.tool} is off: its quota is used up. Next try after {until}. {taker}", flush=True)
        elif stopped == DID_NOT_START:
            taker = f"{following.tool} takes over." if following else "Claude Code takes over."
            print(f"{runner.tool} did not start. {taker}", flush=True)
        elif stopped != "checks failed" or left <= 0:
            following = None
        record["escalated_to"] = following and (following.tool if following.level == runner.level else f"level {following.level}")
        usage.save([record])
        if not following:
            return record, handoff
        why = f"{runner.tool} {stopped}" if stopped in (QUOTA_USED, DID_NOT_START) else f"{runner.tool} failed the checks"
        runner = following


def check_branches(task):
    """Check the repos of the task before claiming or running anything."""
    folders = sorted({repos.home(e)[0] for e in task.edit})
    targets = [(branches.label(f), repos.ROOT / f) for f in folders]
    fetched = branches.fetch_repos([path for _, path in targets])
    problems = []
    for name, path in targets:
        if fetched.get(path) is False:
            print(f"{name}: fetch failed; using what is known.", file=sys.stderr)
        problems.extend(branches.check_repo(name, path))
    if problems:
        print("Not started.\n" + "\n".join(problems), file=sys.stderr)
        sys.exit(2)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("task", type=Path)
    parser.add_argument("--level", type=int, choices=(1, 2, 3), help="start here instead of the cheapest level")
    parser.add_argument("--tool", choices=("antigravity", "copilot", "claude"), help="which tool to use at level 2")
    parser.add_argument("--window", type=int, default=ROTATE_AT, help="Gemma: start a new session at this size")
    parser.add_argument("--budget", type=int, help="levels 2 and 3: stop at this many fresh tokens")
    parser.add_argument("--check-only", action="store_true", help="only show where the task would go")
    parser.add_argument("--no-first-check", action="store_true", help="skip the check on the untouched files")
    parser.add_argument("--canary", action="store_true", help="skip branch checks, keep one tool, log kind as canary")
    options = parser.parse_args()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))

    task, records = load(options.task), usage.load()
    level, why = (options.level, "chosen by hand") if options.level else (2, "tool chosen by hand") if options.tool else route(task, records)
    if level == 1 and (problem := too_big_for_gemma(task)):
        sys.exit(f"Too big for Gemma: {problem}. Split it or use --level 2.")
    print(f"{task.name}: level {level}, {why}", flush=True)
    if options.check_only:
        return

    lanes = wait_for_lane(task)  # held until the end
    try:
        if not options.canary:
            check_branches(task)
        claim(task)
        try:
            if not options.no_first_check:
                first_check(task)
            record, handoff = climb(task, options, (level, why))
        finally:
            claims.release(owner_of(task))
    finally:
        for lane in lanes:
            lane.close()
    if record["passed"]:
        print("Checks passed. Review the diff before committing: checks can pass on weak work.")
        return

    note = WORK / f"{task.name}.handoff.md"
    note.parent.mkdir(exist_ok=True)
    note.write_text(f"# {task.name}: stopped, {record['stopped']}\n\n{task.text}\n{handoff}\n")
    sys.exit(f"Stopped: {record['stopped']}. Claude Code takes it over. Handoff note: {note.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
