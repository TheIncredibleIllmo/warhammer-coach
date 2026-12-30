#!/usr/bin/env python3
"""One hook for every agent: agent_hook.py <claude|agy|cline|git> <pre|post|stop|commit>."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
API = ROOT / "API"

START = r"(?:^|[;&|(\n]\s*)(?:sudo\s+)?"
GIT = START + r"git(?:\s+-C\s+\S+)?\s+"
DENY = {
    GIT + r"push\b[^;&|\n]*\s(?:--force\S*|-f\b)": "force push",
    GIT + r"reset\s+--hard": "hard reset",
    GIT + r"clean\s+-\w*f": "git clean",
    GIT + r"add\b[^;&|\n]*\s(?:-f|--force)\b": "force-adding ignored files",
    GIT + r"commit\b[^;&|\n]*--no-verify": "skipping the commit hook",
    START + r"rm\s+-\w*(?:r\w*f|f\w*r)": "recursive force delete",
    START + r"docker\s+(?:volume\s+(?:rm|prune)|system\s+prune|compose\s+down\b[^;&|\n]*\s-v)": "deleting Docker data",
    START + r"dotnet\s+ef\s+database\s+drop": "dropping the database",
}
PUSH = GIT + r"push\b"
COMMIT = GIT + r"commit\b"
SECRET = re.compile(r"(?:^|[/\s])(?:\.env(?!\.example)(?:\.\w+)?|appsettings\.\w*Local\.json)(?=$|\s)")
GENERATED = re.compile(r"Migrations/.*(?:\.Designer|ModelSnapshot)\.cs$")
DATA = re.compile(r"\.(?:txt|pdf|png|jpe?g|heic)$|(?:^|/)\.env$", re.IGNORECASE)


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
    """Format the C# files that were just edited."""
    for name in paths(tool_input(agent, event)):
        file = (ROOT / name).resolve()
        if file.suffix == ".cs" and file.is_file() and file.is_relative_to(API):
            subprocess.run(["dotnet", "format", "whitespace", str(file.parent), "--folder", "--include", file.name],
                           cwd=file.parent, capture_output=True, timeout=60)
    return {}


def build_and_test():
    """Return the failing output, or an empty string."""
    for command in (["dotnet", "build"], ["dotnet", "test", "--project", "tests/Api.UnitTests"]):
        result = subprocess.run(command, cwd=API, capture_output=True, text=True, timeout=280)
        if result.returncode:
            return f"{' '.join(command)} failed:\n{(result.stdout + result.stderr)[-3000:]}"
    return ""


def code_changed(*git_args):
    out = subprocess.run(["git", *git_args], cwd=ROOT, capture_output=True, text=True).stdout
    return bool(re.search(r"API/.*\.(?:cs|csproj|props)$", out, re.MULTILINE))


def stop(agent, event):
    """Keep the agent working while the code it changed does not build or pass."""
    again = event.get("stop_hook_active") or event.get("continuationActive")
    if again or not any(API.glob("*.sln*")) or not code_changed("status", "--porcelain", "-uall"):
        return {}
    failure = build_and_test()
    if not failure:
        return {}
    return {"decision": "block" if agent == "claude" else "continue", "reason": failure}


def commit():
    staged = subprocess.run(["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"],
                            cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    leaked = [f for f in staged if DATA.search(f)]
    if leaked:
        sys.exit("Refusing to commit data or secret files:\n" + "\n".join(leaked))
    if any(API.glob("*.sln*")) and code_changed("diff", "--cached", "--name-only"):
        if failure := build_and_test():
            sys.exit(failure)


if __name__ == "__main__":
    agent, name = sys.argv[1], sys.argv[2]
    if name == "commit":
        commit()
    else:
        handler = {"pre": pre, "post": post, "stop": stop}[name]
        print(json.dumps(handler(agent, json.load(sys.stdin))))
