#!/usr/bin/env python3
"""One hook for every agent: agent_hook.py <claude|agy|cline|git> <pre|post|stop|commit>."""
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
API = ROOT / "API"
UI = ROOT / "UI"
sys.path.insert(0, str(ROOT / "tools"))

START = r"(?:^|[;&|(\n]\s*)(?:sudo\s+)?"
GIT = START + r"git(?:\s+-C\s+\S+)?\s+"
DENY = {
    GIT + r"push\b[^;&|\n]*\s(?:--force\S*|-f\b)": "force push",
    GIT + r"reset\s+--hard": "hard reset",
    GIT + r"clean\b[^;&|\n]*\s(?:-\w*f|--force\b)": "git clean",
    GIT + r"add\b[^;&|\n]*\s(?:-f|--force)\b": "force-adding ignored files",
    GIT + r"commit\b[^;&|\n]*--no-verify": "skipping the commit hook",
    START + r"rm\s+-\w*(?:r\w*f|f\w*r)": "recursive force delete",
    START + r"docker\s+(?:volume\s+(?:rm|prune)|system\s+prune|compose\s+down\b[^;&|\n]*\s-v)": "deleting Docker data",
    START + r"dotnet\s+ef\s+database\s+drop": "dropping the database",
}
PUSH = GIT + r"push\b"
COMMIT = GIT + r"commit\b"
SECRET = re.compile(r"(?:^|[/\s])(?:\.env(?!\.example)(?:\.\w+)*|appsettings\.(?:\w+\.)*\w*Local\.json)(?=$|\s)", re.IGNORECASE)
GENERATED = re.compile(r"Migrations/.*(?:\.Designer|ModelSnapshot)\.cs$")
DATA = re.compile(r"\.(?:txt|pdf|png|jpe?g|heic)$", re.IGNORECASE)


def tool_input(agent, event):
    """Return the tool call's arguments, whatever the agent calls them."""
    if agent == "claude":
        return event.get("tool_input") or {}
    if agent == "agy":
        return (event.get("toolCall") or {}).get("args") or {}
    call = event.get("tool_call") or event.get("tool_result") or {}
    return call.get("input") or {}


def as_list(value):
    if not value:
        return []
    return value if isinstance(value, list) else [value]


def commands(args):
    if not isinstance(args, dict):
        return []
    found = []
    for key in ("command", "CommandLine", "commands"):
        for item in as_list(args.get(key)):
            if isinstance(item, dict):
                item = " ".join([str(item.get("command", "")), *map(str, item.get("args") or [])])
            found.append(str(item))
    return found


def paths(args):
    if isinstance(args, str):
        args = {"input": args}
    found = []
    for key in ("file_path", "filePath", "path", "Path", "TargetFile", "AbsolutePath", "files", "paths"):
        for item in as_list(args.get(key)):
            found.append(str(item.get("path", "")) if isinstance(item, dict) else str(item))
    patch = str(args.get("input") or args.get("patch") or "")
    found += re.findall(r"^\*\*\* (?:Add|Update|Delete) File: (.+)$", patch, re.MULTILINE)
    return [p for p in found if p]


def judge(agent, args):
    """Return (deny|ask|None, reason). Claude leads, so only Claude commits without asking."""
    for command in commands(args):
        for pattern, why in DENY.items():
            if re.search(pattern, command):
                return "deny", f"Blocked: {why}. Ask the user to run it."
        if SECRET.search(command):
            return "deny", "Blocked: command touches a secrets file."
    for path in paths(args):
        if SECRET.search(path):
            return "deny", "Blocked: secrets file."
        if GENERATED.search(path):
            return "deny", "Blocked: generated migration file. Use dotnet ef."
    if any(re.search(PUSH, c) for c in commands(args)):
        return "ask", "The repo is public: a push needs the user's approval."
    if agent != "claude" and any(re.search(COMMIT, c) for c in commands(args)):
        return "ask", "Commits need the user's approval."
    return None, ""


def pre(agent, event):
    decision, reason = judge(agent, tool_input(agent, event))
    if not decision:
        return {}
    if agent == "claude":
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                       "permissionDecision": decision,
                                       "permissionDecisionReason": reason}}
    if agent == "agy":
        return {"decision": "deny" if decision == "deny" else "force_ask", "reason": reason}
    if decision == "deny":
        return {"cancel": True, "errorMessage": reason}
    return {"review": True}


def post(agent, event):
    """Format the C# and UI files that were just edited."""
    for name in paths(tool_input(agent, event)):
        file = (ROOT / name).resolve()
        if not file.is_file():
            continue
        if file.suffix == ".cs" and file.is_relative_to(API):
            quiet(["dotnet", "format", "whitespace", str(file.parent), "--folder", "--include", file.name], file.parent)
        elif file.suffix in (".ts", ".tsx", ".css") and file.is_relative_to(UI):
            quiet(["node_modules/.bin/biome", "check", "--write", str(file)], UI)
    return {}


def quiet(command, cwd):
    subprocess.run(command, cwd=cwd, capture_output=True, timeout=60)


def run_all(cwd, *commands):
    """Run commands in order. Return the first failing output, or an empty string."""
    for command in commands:
        result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=280)
        if result.returncode:
            from trim import failures_only  # here, so the guard works even if tools/ is broken

            return f"{' '.join(command)} failed:\n{failures_only(result.stdout + result.stderr)}"
    return ""


def verify(changed):
    """Check only what changed: back end, UI and tools, side by side."""
    jobs = []
    if re.search(r"API/.*\.(?:cs|csproj|props)$", changed, re.MULTILINE):
        jobs.append((API, ["dotnet", "build"], ["dotnet", "test", "--project", "tests/Api.UnitTests"]))
    # The API contract lives in API/openapi, so a new contract also re-checks the UI types.
    if re.search(r"(?:UI/.*\.(?:tsx?|css|json)|API/openapi/.*)$", changed, re.MULTILINE) and (UI / "node_modules").is_dir():
        jobs.append((UI, ["npm", "run", "-s", "check"], ["npm", "run", "-s", "test:unit"]))
    if re.search(r"(?:tools|\.agents/hooks)/.*\.py$", changed, re.MULTILINE):
        jobs.append((ROOT, ["python3", "-m", "unittest", "discover", "tools"]))
    with ThreadPoolExecutor() as pool:
        return "\n".join(filter(None, pool.map(lambda job: run_all(*job), jobs)))


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout


def stop(agent, event):
    """Keep the agent working while the code it changed does not build or pass."""
    if event.get("stop_hook_active") or event.get("continuationActive") or os.environ.get("COACH_SCRIPTED"):
        return {}  # run_task.py checks its own runs
    failure = verify(git("status", "--porcelain", "-uall"))
    if not failure:
        return {}
    return {"decision": "block" if agent == "claude" else "continue", "reason": failure}


def commit():
    staged = git("diff", "--cached", "--name-only", "--diff-filter=ACMR")
    leaked = [f for f in staged.splitlines() if DATA.search(f) or SECRET.search(f)]
    if leaked:
        sys.exit("Refusing to commit data or secret files:\n" + "\n".join(leaked))
    if failure := verify(staged):
        sys.exit(failure)


if __name__ == "__main__":
    agent, name = sys.argv[1], sys.argv[2]
    if name == "commit":
        commit()
    else:
        handler = {"pre": pre, "post": post, "stop": stop}[name]
        print(json.dumps(handler(agent, json.load(sys.stdin))))
