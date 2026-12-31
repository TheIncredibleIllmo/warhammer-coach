#!/usr/bin/env python3
"""Run frozen canary tasks and report their results from the ledger.

    tools/canaries.py run --tool <gemma|qwen|antigravity|codex|claude> [<name> ...]
    tools/canaries.py report
"""
import argparse
import os
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import repos
import run_task
import usage
import workspace

CANARIES = repos.ROOT / "docs" / "canaries"
OWNER = {"antigravity": "agy", "claude": "claude", "codex": "codex", "gemma": "gemma", "qwen": "gemma"}
COMMIT_ID = ["-c", "user.name=canary", "-c", "user.email=canary@localhost"]


def total_tokens(record):
    return record.get("tokens_in", 0) + record.get("tokens_cached", 0) + record.get("tokens_out", 0)


def first_line(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return lines[0] if lines else "unknown error"


def find_canaries(names, tool):
    if names:
        paths = [CANARIES / f"{name.removesuffix('.md')}.md" for name in names]
        missing = [p.stem for p in paths if not p.is_file()]
        if missing:
            raise ValueError(f"Canary not found: {', '.join(missing)}")
        return paths
    paths = sorted(p for p in CANARIES.glob("*.md") if p.stem != "README")
    if tool in ("gemma", "qwen"):
        return [p for p in paths if run_task.read_header(p)[0].get("level") == "1"]
    return paths


def prepare_copy(fields, tool, name):
    at_list = [item.strip() for item in fields.get("at", "").split(",") if item.strip()]
    if not any(item.startswith("hub=") for item in at_list):
        at_list.append("hub=HEAD")  # the tools, rules and canaries as they are here, not as they are on GitHub
    return workspace.add_workspace(SimpleNamespace(name=name, agent=OWNER[tool], base="", at=at_list))


def run_setup(dest, setup):
    proc = subprocess.run(setup, shell=True, cwd=dest, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(first_line(proc.stderr or proc.stdout or f"setup exited {proc.returncode}"))
    for folder in repos.folders():
        wt = dest / folder if folder else dest
        if (wt / ".git").exists() and workspace.status_lines(wt):
            workspace.git(wt, ["add", "-A"], check=True)
            workspace.git(wt, [*COMMIT_ID, "commit", "--no-verify", "-qm", "Canary setup"], check=True)


def remove_copy(name):
    if not name.startswith("canary-"):
        raise ValueError(f"Refusing to remove non-canary workspace: {name}")
    dest = workspace.WORK / name
    if not dest.exists():
        return
    created = [(f, dest / f if f else dest) for f in repos.folders() if ((dest / f if f else dest) / ".git").exists()]
    workspace.cleanup(created, dest)


def format_result(name, record):
    if record.get("passed"):
        return f"{name}: passed on try {record['tries']}, {total_tokens(record):,} tokens, {record['seconds']}s"
    return f"{name}: failed ({record['stopped']})"


def execute_canary(canary, dest, tool):
    before_ids = {r["id"] for r in usage.load()}
    flag = ["--level", "1", "--tool", tool] if tool in ("gemma", "qwen") else ["--tool", tool]
    cmd = [sys.executable, str(dest / "tools" / "run_task.py"), str(canary.resolve()), "--canary", *flag]
    env = {**os.environ, "COACH_ROOT": str(dest)}
    proc = subprocess.run(cmd, cwd=dest, env=env, capture_output=True, text=True)
    fresh = [
        r for r in usage.load()
        if r["id"] not in before_ids and r.get("kind") == "canary"
        and r.get("task") == canary.stem and r.get("tool") == tool
    ]
    if fresh:
        record = fresh[-1]
        return bool(record.get("passed")), format_result(canary.stem, record)
    return False, f"{canary.stem}: failed ({first_line(proc.stderr or proc.stdout)})"


def run_canary(canary, tool):
    name = canary.stem
    copy_name = f"canary-{name}-{tool}"
    made = False
    try:
        try:
            fields, _ = run_task.read_header(canary)
            dest = prepare_copy(fields, tool, copy_name)
            made = True
            if fields.get("setup"):
                run_setup(dest, fields["setup"])
        except (Exception, SystemExit) as exc:  # a broken header ends with sys.exit
            return False, f"{name}: could not start ({first_line(str(exc))})"
        return execute_canary(canary, dest, tool)
    finally:
        if made:
            remove_copy(copy_name)


def cmd_run(tool, names):
    paths = find_canaries(names, tool)
    if not paths:
        return 0
    workers = 1 if tool in ("gemma", "qwen") else 2
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(lambda p: run_canary(p, tool), paths))
    for _, line in results:
        print(line, flush=True)
    return 0 if all(ok for ok, _ in results) else 1


def build_report(records):
    runs = [r for r in records if r.get("kind") == "canary"]
    if not runs:
        return "No canary runs yet."
    groups = defaultdict(list)
    for record in runs:
        groups[(record["task"], record["tool"])].append(record)
    rows = []
    for (task, tool), group in sorted(groups.items()):
        ordered = sorted(group, key=lambda r: r.get("at", ""))
        passed = sum(bool(r.get("passed")) for r in ordered)
        first_try = sum(bool(r.get("passed")) and r.get("tries") == 1 for r in ordered)
        rows.append((
            task, tool, len(ordered), passed, first_try,
            f"{total_tokens(ordered[0]):,}", f"{total_tokens(ordered[-1]):,}",
        ))
    head = ["Canary", "Tool", "Runs", "Passed", "First try", "Tokens, first run", "Tokens, newest run"]
    return usage.table(head, rows)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="canaries.py")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_run = sub.add_parser("run")
    p_run.add_argument("--tool", required=True, choices=tuple(OWNER))
    p_run.add_argument("names", nargs="*")
    sub.add_parser("report")
    args = parser.parse_args(argv)
    try:
        if args.cmd == "run":
            sys.exit(cmd_run(args.tool, args.names))
        print(build_report(usage.load()))
    except ValueError as exc:
        sys.exit(str(exc))


if __name__ == "__main__":
    main()
