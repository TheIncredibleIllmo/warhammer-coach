#!/usr/bin/env python3
"""Give each task its own git worktree copy of the project."""
import argparse, os, shutil, subprocess, sys, time
import branches
import repos

WORK = repos.ROOT.parent / "warhammer-coach-work"


def label(folder):
    return branches.label(folder)


def check_name(name):
    if not branches.VALID_TOPIC.fullmatch(name):
        raise ValueError(f"Invalid workspace name: {name}")
    return WORK / name


def git(cwd, args, check=False):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    proc = subprocess.run(["git", *args], cwd=cwd, env=env, text=True, capture_output=True)
    if check and proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"git {' '.join(args)} failed")
    return proc.stdout


def status_lines(cwd):
    return git(cwd, ["status", "--porcelain", "-uall", "--no-renames"]).splitlines()


def worktree_branch(wt):
    return git(wt, ["branch", "--show-current"]).strip()


def unique_commits(cwd, branch):
    """Commits that would be lost with this branch, or with a checkout that is on no branch."""
    others = [r for r in git(cwd, ["for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes"]).splitlines() if r != f"refs/heads/{branch}"]
    return int(git(cwd, ["rev-list", "--count", branch or "HEAD", *(["--not", *others] if others else [])]).strip() or 0)


def format_age(mtime):
    sec = max(0, int(time.time() - mtime))
    return next((f"{sec // s}{u}" for u, s in (("d", 86400), ("h", 3600), ("m", 60)) if sec >= s), f"{sec}s")


def parse_at(values, folders):
    allowed = {label(f) for f in folders}
    picks = {}
    for item in values or ():
        repo, sep, commit = item.partition("=")
        if not sep or repo not in allowed or not commit:
            raise ValueError(f"Invalid --at value: {item}")
        picks[repo] = commit
    return picks


def validate_from(base):
    if not base:
        return
    if not base.startswith("claude/") or not branches.VALID_BRANCH.fullmatch(base):
        raise ValueError(f"Invalid --from branch: {base} (must be claude/<topic>)")


def start_point(folder, picks, base):
    name = label(folder)
    if name in picks:
        return picks[name]
    cwd = repos.ROOT / folder
    if base:
        for ref in (f"refs/heads/{base}", f"refs/remotes/origin/{base}"):
            if branches.has_ref(cwd, ref):
                missing = branches.missing_from_origin(cwd, ref)
                if missing > 0:
                    raise ValueError(f"{name}: {base} is missing {missing} commit(s) from origin/main")
                return base if ref.startswith("refs/heads/") else f"origin/{base}"
    return "origin/main" if branches.has_ref(cwd, "refs/remotes/origin/main") else "HEAD"


def copy_modules(dest, folders):
    for app in ("UI", "e2e"):
        if app not in folders:
            continue
        src, dst = repos.ROOT / app / "node_modules", dest / app / "node_modules"
        if not src.exists():
            print(f"{app}/node_modules: missing, skipped", file=sys.stderr)
            continue
        if subprocess.run(["cp", "-Rc", str(src), str(dst)], capture_output=True).returncode != 0:
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(src, dst, symlinks=True)


def warn_private(folders):
    if "extractor" in folders and (repos.ROOT / "extractor" / "data").exists():
        print("extractor/data: left out (private)", file=sys.stderr)
    for folder in folders:
        for entry in sorted((repos.ROOT / folder).glob(".env*")):
            if entry.is_file():
                print(f"{repos.full(folder, entry.name)}: left out (private)", file=sys.stderr)


def cleanup(created, dest):
    for folder, wt in reversed(created):
        branch = worktree_branch(wt) if wt.exists() else ""
        git(repos.ROOT / folder, ["worktree", "remove", "--force", str(wt)])
        if branch:
            git(repos.ROOT / folder, ["branch", "-D", branch])
    if dest.exists():
        shutil.rmtree(dest)


def add_workspace(args):
    dest = check_name(args.name)
    validate_from(args.base)
    if dest.exists():
        raise ValueError(f"Workspace already exists: {args.name}")
    folders, created = repos.folders(), []
    picks = parse_at(args.at, folders)
    fetched = branches.fetch_repos([repos.ROOT / f for f in folders])
    for folder in folders:
        if fetched.get(repos.ROOT / folder) is False:
            raise RuntimeError(f"{label(folder)}: fetch failed")
    starts = {folder: start_point(folder, picks, args.base) for folder in folders}
    for folder in folders:
        if status_lines(repos.ROOT / folder):
            print(f"{label(folder)}: uncommitted changes left in project folder", file=sys.stderr)
    branch = f"{args.agent}/{args.name}"
    try:
        for folder in folders:
            wt = dest / folder if folder else dest
            git(repos.ROOT / folder, ["worktree", "add", "--no-track", "-b", branch, str(wt), starts[folder]], check=True)
            created.append((folder, wt))
        copy_modules(dest, folders)
    except Exception:
        cleanup(created, dest)
        raise
    warn_private(folders)
    return dest


def list_workspaces():
    if not WORK.exists():
        return
    for ws in sorted(p for p in WORK.iterdir() if p.is_dir()):
        parts = []
        for f in ("", *repos.PARTS):
            wt = ws / f if f else ws
            if (wt / ".git").exists():
                branch = worktree_branch(wt)
                parts.append(f"{label(f)}:{unique_commits(wt, branch)}c/{len(status_lines(wt))}u")
        print(f"{ws.name} ({format_age(ws.stat().st_mtime)})  {'  '.join(parts)}")


def remove_workspace(name):
    dest = check_name(name)
    if not dest.exists():
        raise ValueError(f"Workspace not found: {name}")
    folders = [f for f in ("", *repos.PARTS) if ((dest / f if f else dest) / ".git").exists()]
    problems = []
    for folder in folders:
        wt = dest / folder if folder else dest
        branch = worktree_branch(wt)
        dirty = len(status_lines(wt))
        commits = unique_commits(wt, branch)
        if dirty or commits:
            problems.append(f"{label(folder)}: {dirty} uncommitted file(s), {commits} commit(s) on no other branch")
    if problems:
        raise RuntimeError("\n".join(problems))
    cleanup([(f, dest / f if f else dest) for f in folders], dest)


def handover_workspace(name, owner):
    dest = check_name(name)
    if not dest.exists():
        raise ValueError(f"Workspace not found: {name}")
    folders = [f for f in ("", *repos.PARTS) if ((dest / f if f else dest) / ".git").exists()]
    moves = []
    for folder in folders:
        wt = dest / folder if folder else dest
        branch = worktree_branch(wt)
        if not branch:
            raise RuntimeError(f"{label(folder)}: detached HEAD, cannot rename branch")
        topic = branch.split("/", 1)[1] if "/" in branch else name
        new_branch = f"{owner}/{topic}"
        if branch != new_branch and branches.has_ref(wt, f"refs/heads/{new_branch}"):
            raise RuntimeError(f"{label(folder)}: branch {new_branch} already exists")
        if branch != new_branch:
            moves.append((wt, branch, new_branch))
    for wt, old, new in moves:
        git(wt, ["branch", "-m", old, new], check=True)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="workspace.py")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_add = sub.add_parser("add")
    p_add.add_argument("name")
    p_add.add_argument("--agent", required=True, choices=branches.OWNERS)
    p_add.add_argument("--from", dest="base", default="")
    p_add.add_argument("--at", action="append", default=[])
    sub.add_parser("list")
    sub.add_parser("remove").add_argument("name")
    p_hand = sub.add_parser("handover")
    p_hand.add_argument("name")
    p_hand.add_argument("owner", choices=branches.OWNERS)
    args = parser.parse_args(argv)
    try:
        actions = {
            "add": lambda: print(add_workspace(args)),
            "list": list_workspaces,
            "remove": lambda: remove_workspace(args.name),
            "handover": lambda: handover_workspace(args.name, args.owner),
        }
        actions[args.cmd]()
    except (ValueError, RuntimeError) as exc:
        sys.exit(f"{exc}")


if __name__ == "__main__":
    main()
