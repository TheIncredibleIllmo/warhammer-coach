#!/usr/bin/env python3
"""Show what a closed session or crash left behind, without changing anything.

    tools/recover.py
"""
import io
import json
import sys
import time
from contextlib import redirect_stdout

import claims
import repos
import run_task
import run_tasks
import workspace


def load_claims():
    try:
        data = json.loads(claims.STORE.read_text())
    except (OSError, ValueError):
        return {}
    if not isinstance(data, dict):
        return {}
    now = time.time()
    return {
        name: claim
        for name, claim in data.items()
        if isinstance(claim, dict) and "owner" in claim and "at" in claim and now - claim["at"] < claims.STALE
    }


def claimed_files():
    return [claims.describe(name, claim) for name, claim in sorted(load_claims().items())]


def busy_repos():
    if not run_task.WORK.exists():
        return []
    all_repos = ("shared", *repos.folders()[1:])
    if not any((run_task.WORK / f"{name}.lane").exists() for name in all_repos):
        return []
    idle = set(run_tasks.free())
    return [name for name in all_repos if name not in idle]


def copies():
    output = io.StringIO()
    with redirect_stdout(output):
        workspace.list_workspaces()
    return [line for line in output.getvalue().splitlines() if line]


def handoffs():
    if not run_task.WORK.exists():
        return []
    notes = sorted(
        run_task.WORK.glob("*.handoff.md"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )[:5]
    return [f"{note.name} ({workspace.format_age(note.stat().st_mtime)})" for note in notes]


def uncommitted():
    grouped = {}
    for name in repos.changed():
        repo = repos.home(name)[0] or "shared"
        grouped.setdefault(repo, []).append(name)
    return [f"{repo}: {', '.join(files)}" for repo, files in sorted(grouped.items())]


def quota_off():
    return [f"{tool} (until {until})" for tool, until in sorted(run_task.off_tools().items())]


def section(title, lines):
    body = "\n".join(lines) if lines else "none"
    return f"{title}\n{body}"


def report():
    sections = [
        ("Claimed files", claimed_files()),
        ("Repos with a running task", busy_repos()),
        ("Workspace copies", copies()),
        ("Hand-over notes", handoffs()),
        ("Uncommitted files", uncommitted()),
        ("Agents without quota", quota_off()),
    ]
    return "\n\n".join(section(title, lines) for title, lines in sections) + "\n\nNothing was changed."


def main():
    print(report())
    sys.exit(0)


if __name__ == "__main__":
    main()
