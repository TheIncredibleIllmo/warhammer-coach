"""Give each task its own git worktree copy of the project."""
import argparse, os, re, shutil, subprocess, sys, time
import repos

WORK = repos.ROOT.parent / "warhammer-coach-work"
VALID_NAME = re.compile(r"[A-Za-z0-9-]+")


def label(folder):
    return folder or "hub"


def check_name(name):
    if not VALID_NAME.fullmatch(name):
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


def unique_commits(cwd, branch):
    others = [r for r in git(cwd, ["for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes"]).splitlines() if r != f"refs/heads/{branch}"]
    return int(git(cwd, ["rev-list", "--count", branch, *(["--not", *others] if others else [])]).strip() or 0)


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
        git(repos.ROOT / folder, ["worktree", "remove", "--force", str(wt)])
        git(repos.ROOT / folder, ["branch", "-D", f"work/{dest.name}"])
    if dest.exists():
        shutil.rmtree(dest)


def add_workspace(name, at_values):
    dest = check_name(name)
    if dest.exists():
        raise ValueError(f"Workspace already exists: {name}")
    folders, created = repos.folders(), []
    picks = parse_at(at_values, folders)
    for folder in folders:
        if status_lines(repos.ROOT / folder):
            print(f"{label(folder)}: uncommitted changes left in project folder", file=sys.stderr)
    try:
        for folder in folders:
            wt = dest / folder if folder else dest
            git(repos.ROOT / folder, ["worktree", "add", "-b", f"work/{name}", str(wt), picks.get(label(folder), "HEAD")], check=True)
            created.append((folder, wt))
        copy_modules(dest, folders)
    except Exception:
        cleanup(created, dest)
        raise
    warn_private(folders)
    print(dest)


def list_workspaces():
    if not WORK.exists():
        return
    for ws in sorted(p for p in WORK.iterdir() if p.is_dir()):
        parts = [
            f"{label(f)}:{unique_commits(ws / f if f else ws, f'work/{ws.name}')}c/{len(status_lines(ws / f if f else ws))}u"
            for f in ("", *repos.PARTS) if ((ws / f if f else ws) / ".git").exists()
        ]
        print(f"{ws.name} ({format_age(ws.stat().st_mtime)})  {'  '.join(parts)}")


def remove_workspace(name):
    dest = check_name(name)
    if not dest.exists():
        raise ValueError(f"Workspace not found: {name}")
    folders = [f for f in ("", *repos.PARTS) if ((dest / f if f else dest) / ".git").exists()]
    problems = []
    for folder in folders:
        dirty = len(status_lines(dest / folder if folder else dest))
        commits = unique_commits(repos.ROOT / folder, f"work/{name}")
        if dirty or commits:
            problems.append(f"{label(folder)}: {dirty} uncommitted file(s), {commits} commit(s) on no other branch")
    if problems:
        raise RuntimeError("\n".join(problems))
    cleanup([(f, dest / f if f else dest) for f in folders], dest)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="workspace.py")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_add = sub.add_parser("add")
    p_add.add_argument("name")
    p_add.add_argument("--at", action="append", default=[])
    sub.add_parser("list")
    sub.add_parser("remove").add_argument("name")
    args = parser.parse_args(argv)
    try:
        {"add": lambda: add_workspace(args.name, args.at), "list": list_workspaces, "remove": lambda: remove_workspace(args.name)}[args.cmd]()
    except (ValueError, RuntimeError) as exc:
        sys.exit(f"{exc}")


if __name__ == "__main__":
    main()
