#!/usr/bin/env python3
"""One hook for every agent: agent_hook.py <claude|codex|agy|cline|git> <pre|post|stop|commit>.
"""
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
E2E = ROOT / "e2e"
sys.path.insert(0, str(ROOT / "tools"))

START = r"(?:^|[;&|(\n]\s*)(?:sudo\s+)?"
VALUE = r"""(?:"[^"]*"|'[^']*'|[^\s;&|]+)"""
GIT_OPTION = (rf"(?:-[Cc]\s*{VALUE}|--(?:git-dir|work-tree|namespace|config-env|attr-source)(?:={VALUE}|\s+{VALUE})"
              rf"|--[\w-]+(?:={VALUE})?|-[a-zA-Z])")
GIT_OPTIONS = rf"(?:{GIT_OPTION}\s+)*"
GIT = START + r"git\s+" + GIT_OPTIONS
DENY = {
    GIT + r"push\b[^;&|\n]*\s(?:--force\S*|-f\b)": "force push",
    GIT + r"reset\s+--hard": "hard reset",
    GIT + r"clean\b[^;&|\n]*\s(?:-\w*f|--force\b)": "git clean",
    GIT + r"add\b[^;&|\n]*\s(?:-f|--force)\b": "force-adding ignored files",
    # A quoted message may have many lines, and what it says is not a flag.
    GIT + r"commit\b(?:\"[^\"]*\"|'[^']*'|[^;&|\n\"'])*\s(?:--no-verify|-[a-zA-Z]*n[a-zA-Z]*)\b": "skipping the commit hook",
    START + r"rm\s+-\w*(?:r\w*f|f\w*r)": "recursive force delete",
    START + r"docker\s+(?:volume\s+(?:rm|prune)|system\s+prune|compose\s+down\b[^;&|\n]*\s-v)": "deleting Docker data",
    START + r"dotnet\s+ef\s+database\s+drop": "dropping the database",
}
CLAUDE_FORMAT = ("claude", "codex")
PUSH = GIT + r"push\b"
COMMIT = GIT + r"commit\b"
SECRET = re.compile(r"(?:^|[/\s])(?:\.env(?!\.example)(?:\.\w+)*|appsettings\.(?:\w+\.)*\w*Local\.json)(?=$|\s)", re.IGNORECASE)
GENERATED = re.compile(r"Migrations/.*(?:\.Designer|ModelSnapshot)\.cs$")
READS = re.compile(r"read|view|list|search|fetch|grep|glob", re.IGNORECASE)
DATA = re.compile(r"\.(?:txt|pdf|png|jpe?g|heic|sw[a-p])$|(?:^|/)army-notes[^/]*\.json$", re.IGNORECASE)


def tool_input(agent, event):
    """Return the tool call's arguments, whatever the agent calls them."""
    if agent in CLAUDE_FORMAT:
        args = event.get("tool_input") or {}
        # Codex sends a patch as `command`. It is file text, not a shell command.
        if agent == "codex" and event.get("tool_name") == "apply_patch":
            return {"patch": args.get("command", "")}
        return args
    if agent == "agy":
        return (event.get("toolCall") or {}).get("args") or {}
    call = event.get("tool_call") or event.get("tool_result") or {}
    return call.get("input") or {}


def tool_name(event):
    call = event.get("toolCall") or event.get("tool_call") or event.get("tool_result") or {}
    return str(event.get("tool_name") or call.get("name") or "")


def owner_of(agent, event):
    """Who is asking. A task run by run_task.py is one owner, whichever tool works on it."""
    session = event.get("session_id") or event.get("conversationId") or event.get("taskId") or ""
    return os.environ.get("COACH_OWNER") or f"{agent}:{str(session)[-12:]}"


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
    found += re.findall(r"^\*\*\* (?:(?:Add|Update|Delete) File|Move to): (.+)$", patch, re.MULTILINE)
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


def event_paths(agent, event):
    """Paths in the tool call, resolved from event['cwd'] when it is inside ROOT."""
    cwd = event.get("cwd")
    base = Path(cwd).resolve() if cwd and Path(cwd).is_absolute() else ROOT
    if not base.is_relative_to(ROOT):
        base = ROOT
    return [str((base / p).resolve()) for p in paths(tool_input(agent, event))]


def collision(agent, event):
    """Claim what this call will change. Return why it must not run, or an empty string."""
    import claims  # here, so the guard above works even if tools/ is broken

    args, owner = tool_input(agent, event), owner_of(agent, event)
    files = [] if commands(args) or READS.search(tool_name(event)) else event_paths(agent, event)
    if not files and not commands(args):
        return ""
    if os.environ.get("COACH_OWNER") and files:
        if away := [f for f in files if not Path(f).is_relative_to(ROOT)]:
            return f"Outside the project: {', '.join(away)}. Write only inside {ROOT}."
        mine = claims.held(owner)
        outside = [f for f in claims.inside(files) if not any(claims.overlap(f, m) for m in mine)]
        if mine and outside:
            return f"Outside this task: {', '.join(outside)}. Change only {', '.join(mine)}."
    if changed := claims.crashed(owner):
        return (f"Collision: {', '.join(changed)} changed since your last edit, and not by you. "
                "Read it again, keep the other change, then repeat this step.")
    return claims.take(owner, files) if files else next(filter(None, (claims.shell(owner, c, event.get("cwd")) for c in commands(args))), "")


def pre(agent, event):
    decision, reason = judge(agent, tool_input(agent, event))
    if agent == "codex" and decision == "ask":  # Codex runs the command anyway when a hook asks
        decision, reason = "deny", f"Blocked: {reason} Leave it to the user or Claude Code."
    if decision != "deny" and (crash := collision(agent, event)):
        decision, reason = "deny", crash
    if not decision:
        return {}
    if agent in CLAUDE_FORMAT:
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
    files = event_paths(agent, event)
    for name in files:
        file = Path(name)
        if not file.is_file():
            continue
        if file.suffix == ".cs" and file.is_relative_to(API):
            quiet(["dotnet", "format", "whitespace", str(file.parent), "--folder", "--include", file.name], file.parent)
        elif file.suffix in (".ts", ".tsx", ".css"):
            for app in (UI, E2E):
                if file.is_relative_to(app) and (app / "node_modules").is_dir():
                    quiet(["node_modules/.bin/biome", "check", "--write", str(file)], app)
    import claims

    claims.settle(owner_of(agent, event), files)
    return {}


def quiet(command, cwd):
    subprocess.run(command, cwd=cwd, capture_output=True, timeout=60)


def run_all(cwd, *commands):
    """Run commands in order. Return the first failing output, or an empty string."""
    # In a commit hook GIT_DIR names the repo being committed. A test that runs git would change that one.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    for command in commands:
        result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=280, env=env)
        if result.returncode:
            from trim import failures_only  # here, so the guard works even if tools/ is broken

            return f"{' '.join(command)} failed:\n{failures_only(result.stdout + result.stderr)}"
    return ""


def verify(changed):
    """Check only what changed, in whichever repo, side by side."""
    jobs = []
    if re.search(r"API/.*\.(?:cs|csproj|props)$", changed, re.MULTILINE):
        jobs.append((API, ["dotnet", "build"], ["dotnet", "test", "--project", "tests/Api.UnitTests"]))
    # The API contract lives in API/openapi, so a new contract also re-checks the UI types.
    if re.search(r"(?:UI/.*\.(?:tsx?|css|json)|API/openapi/.*)$", changed, re.MULTILINE) and (UI / "node_modules").is_dir():
        jobs.append((UI, ["npm", "run", "-s", "check"], ["npm", "run", "-s", "api:check"], ["npm", "run", "-s", "test:unit"]))
    if re.search(r"e2e/.*\.(?:ts|json)$", changed, re.MULTILINE) and (E2E / "node_modules").is_dir():
        jobs.append((E2E, ["npm", "run", "-s", "check"]))
    if re.search(r"extractor/.*\.py$", changed, re.MULTILINE):
        jobs.append((ROOT / "extractor", ["python3", "-m", "unittest", "discover", "tests"]))
    if re.search(r"(?:tools|\.agents/hooks)/.*\.py$", changed, re.MULTILINE):
        jobs += [(ROOT / "tools", ["python3", "-m", "unittest", test.stem]) for test in sorted((ROOT / "tools").glob("test_*.py"))]
    texts = [f for f in re.findall(r"^(?:API/src/.*\.cs|UI/src/i18n/e[ns]\.ts)$", changed, re.MULTILINE) if (ROOT / f).is_file()]
    if texts:
        jobs.append((ROOT, [sys.executable, "tools/wording.py", *texts]))
    with ThreadPoolExecutor() as pool:
        return "\n".join(filter(None, pool.map(lambda job: run_all(*job), jobs)))


def stop(agent, event):
    """Keep the agent working while the code it changed does not build or pass. Then free its files."""
    if os.environ.get("COACH_SCRIPTED"):
        return {}  # run_task.py checks its own runs
    import claims
    import repos

    owner = owner_of(agent, event)
    again = event.get("stop_hook_active") or event.get("continuationActive")
    failure = "" if again else verify("\n".join(repos.changed()))
    if not failure:
        claims.release(owner)
        return {}
    if others := claims.held(owner, others=True):
        failure += f"\nAnother agent is changing {', '.join(others)} right now. Leave failures there alone."
    return {"decision": "block" if agent in CLAUDE_FORMAT else "continue", "reason": failure}


def commit():
    """Runs in the repo that is being committed: the shared one, or one of the four inside it."""
    folder = Path.cwd().resolve().relative_to(ROOT)
    listed = subprocess.run(["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"], capture_output=True, text=True).stdout
    staged = [str(folder / name) for name in listed.splitlines()]
    leaked = [f for f in staged if DATA.search(f) or SECRET.search(f)]
    if leaked:
        sys.exit("Refusing to commit data or secret files:\n" + "\n".join(leaked))
    import claims

    session = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    owner = os.environ.get("COACH_OWNER") or f"claude:{session[-12:]}"
    with claims.opened() as live:
        if found := claims.taken(live, owner, staged):
            sys.exit(claims.refusal(found))
    if failure := verify("\n".join(staged)):
        sys.exit(failure)


if __name__ == "__main__":
    agent, name = sys.argv[1], sys.argv[2]
    if name == "commit":
        commit()
    else:
        handler = {"pre": pre, "post": post, "stop": stop}[name]
        print(json.dumps(handler(agent, json.load(sys.stdin))))
