#!/usr/bin/env python3
"""Check and clean git branches across the shared repo and its clones.

    tools/branches.py check [<repo> ...]
    tools/branches.py clean [--yes] [<repo> ...]
"""
import argparse
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import repos

OWNERS = ("claude", "agy", "codex", "copilot", "gemma")
VALID_TOPIC = re.compile(r"[a-z0-9-]+")
VALID_BRANCH = re.compile(rf"({'|'.join(OWNERS)})/[a-z0-9-]+")
STATE_FILES = (
    ("MERGE_HEAD", "merge", "git merge --abort"),
    ("rebase-merge", "rebase", "git rebase --abort"),
    ("rebase-apply", "rebase", "git rebase --abort"),
    ("CHERRY_PICK_HEAD", "cherry-pick", "git cherry-pick --abort"),
    ("REVERT_HEAD", "revert", "git revert --abort"),
    ("BISECT_LOG", "bisect", "git bisect reset"),
)


def label(folder):
    return folder or "hub"


def run_git(cwd, args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.run(["git", *args], cwd=cwd, env=env, text=True, capture_output=True)


def has_origin(cwd):
    return "origin" in run_git(cwd, ["remote"]).stdout.splitlines()


def has_ref(cwd, ref):
    return run_git(cwd, ["rev-parse", "--verify", "--quiet", ref]).returncode == 0


def current_branch(cwd):
    proc = run_git(cwd, ["symbolic-ref", "--quiet", "--short", "HEAD"])
    return proc.stdout.strip() if proc.returncode == 0 else ""


def git_dir(cwd):
    raw = run_git(cwd, ["rev-parse", "--git-dir"]).stdout.strip()
    path = Path(raw)
    return path if path.is_absolute() else Path(cwd) / path


def fetch_one(path):
    if not has_origin(path):
        return None
    return run_git(path, ["fetch", "--prune", "origin"]).returncode == 0


def fetch_repos(paths):
    """Fetch origin in each repo side by side. Returns {path: True | False | None}."""
    if not paths:
        return {}
    with ThreadPoolExecutor(max_workers=len(paths)) as pool:
        results = list(pool.map(fetch_one, paths))
    return dict(zip(paths, results))


def missing_from_origin(cwd, ref):
    if not has_ref(cwd, "refs/remotes/origin/main"):
        return 0
    raw = run_git(cwd, ["rev-list", "--count", f"{ref}..origin/main"]).stdout.strip()
    return int(raw or 0)


def check_local_state(name, cwd, branch):
    problems = []
    gdir = git_dir(cwd)
    for marker, kind, repair in STATE_FILES:
        if (gdir / marker).exists():
            problems.append(f"{name}: unfinished {kind} — run {repair}")
    conflicts = run_git(cwd, ["diff", "--name-only", "--diff-filter=U"]).stdout.splitlines()
    if conflicts:
        problems.append(f"{name}: conflicts in {', '.join(conflicts)} — resolve and run git add <file>, or git merge --abort")
    target = branch or "HEAD"
    if has_ref(cwd, target) and run_git(cwd, ["rev-list", "--objects", "--quiet", target]).returncode != 0:
        problems.append(f"{name}: objects are missing or damaged — run git fsck --full")
    return problems


def check_origin_rules(name, cwd, branch):
    problems = []
    if not branch:
        problems.append(f"{name}: detached HEAD (no branch) — run git switch --no-track -c <owner>/<topic> origin/main")
    elif branch == "main":
        problems.append(f"{name}: on main itself — run git switch --no-track -c <owner>/<topic> origin/main")
    elif not VALID_BRANCH.fullmatch(branch):
        problems.append(f"{name}: branch {branch} breaks the naming rule — run git branch -m <owner>/<topic>")
    missing = missing_from_origin(cwd, "HEAD")
    if missing > 0:
        problems.append(f"{name}: missing {missing} commit(s) from origin/main — run git merge origin/main")
    if branch:
        problems.extend(check_upstream(name, cwd, branch))
    return problems


def check_upstream(name, cwd, branch):
    upstream = run_git(cwd, ["for-each-ref", "--format=%(upstream:short)", f"refs/heads/{branch}"]).stdout.strip()
    if not upstream:
        return []
    problems = []
    track = run_git(cwd, ["for-each-ref", "--format=%(upstream:track)", f"refs/heads/{branch}"]).stdout.strip()
    merge_ref = run_git(cwd, ["config", f"branch.{branch}.merge"]).stdout.strip()
    upstream_name = merge_ref.removeprefix("refs/heads/") if merge_ref else upstream.split("/", 1)[-1]
    if upstream_name != branch:
        problems.append(f"{name}: {branch} follows {upstream} — run git branch --unset-upstream {branch}")
    if "[gone]" in track:
        problems.append(f"{name}: {branch} follows {upstream}, which is gone — run git switch --no-track -c <owner>/<topic> origin/main")
    return problems


def check_repo(name, cwd):
    """Return a list of problem lines for one repo. Without origin, only check local state and damage."""
    branch = current_branch(cwd)
    problems = check_local_state(name, cwd, branch)
    if has_origin(cwd):
        problems.extend(check_origin_rules(name, cwd, branch))
    return problems


def resolve_repos(names):
    available = {label(f): repos.ROOT / f for f in repos.folders()}
    if not names:
        return list(available.items())
    selected = []
    for name in names:
        key = "hub" if name in ("", ".") else name
        if key not in available:
            raise ValueError(f"Unknown repo: {name}")
        selected.append((key, available[key]))
    return selected


def worktree_branches(cwd):
    lines = run_git(cwd, ["worktree", "list", "--porcelain"]).stdout.splitlines()
    return {line.removeprefix("branch refs/heads/") for line in lines if line.startswith("branch refs/heads/")}


def cmd_check(names):
    targets = resolve_repos(names)
    fetched = fetch_repos([path for _, path in targets])
    problems = []
    for name, path in targets:
        if fetched.get(path) is False:
            print(f"{name}: fetch failed; using what is known.")
        problems.extend(check_repo(name, path))
    for line in problems:
        print(line)
    return 1 if problems else 0


def clean_repo(name, path, yes):
    if not has_ref(path, "refs/remotes/origin/main"):
        print(f"{name}: origin/main not found; skipped.")
        return 1
    in_use = worktree_branches(path)
    branches = run_git(path, ["for-each-ref", "--format=%(refname:short)", "refs/heads"]).stdout.splitlines()
    failed = 0
    for branch in branches:
        if branch == "main":
            continue
        ahead = int(run_git(path, ["rev-list", "--count", f"origin/main..{branch}"]).stdout.strip() or 0)
        if ahead > 0:
            print(f"{name}: keep {branch} ({ahead} commit(s) of its own)")
        elif branch in in_use:
            print(f"{name}: keep {branch} (checked out in a worktree)")
        elif yes:
            if run_git(path, ["branch", "-d", branch]).returncode == 0:
                print(f"{name}: deleted {branch}")
            else:
                print(f"{name}: could not delete {branch}")
                failed = 1
        else:
            print(f"{name}: would delete {branch}")
    return failed


def cmd_clean(names, yes):
    targets = resolve_repos(names)
    fetched = fetch_repos([path for _, path in targets])
    failed = 0
    for name, path in targets:
        status = fetched.get(path)
        if status is None:
            print(f"{name}: no origin remote; skipped.")
        elif status is False:
            print(f"{name}: fetch failed; skipped.")
            failed = 1
        elif clean_repo(name, path, yes):
            failed = 1
    return failed


def main(argv=None):
    parser = argparse.ArgumentParser(prog="branches.py")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_check = sub.add_parser("check")
    p_check.add_argument("repos", nargs="*")
    p_clean = sub.add_parser("clean")
    p_clean.add_argument("--yes", action="store_true")
    p_clean.add_argument("repos", nargs="*")
    args = parser.parse_args(argv)
    try:
        if args.cmd == "check":
            sys.exit(cmd_check(args.repos))
        sys.exit(cmd_clean(args.repos, args.yes))
    except ValueError as exc:
        sys.exit(str(exc))


if __name__ == "__main__":
    main()
