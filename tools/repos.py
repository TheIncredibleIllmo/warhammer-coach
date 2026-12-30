"""This repo and the four cloned inside it. File names always start at the shared root: API/src/Api/Program.cs."""
import os
import subprocess
from pathlib import Path

ROOT = Path(os.environ.get("COACH_ROOT") or Path(__file__).resolve().parents[1]).resolve()


def main_root():
    """The owner's project folder, also when ROOT is a copy made by workspace.py. Its .git is then a file that points there."""
    link = ROOT / ".git"
    return Path(link.read_text().removeprefix("gitdir:").strip()).parents[2] if link.is_file() else ROOT


MAIN = main_root()  # the ledger, the quota list and Gemma's lane are shared by every copy
PARTS = ("API", "UI", "e2e", "extractor")


def folders():
    """The shared repo is "", then every part that is cloned."""
    return ["", *(p for p in PARTS if (ROOT / p / ".git").exists())]


def home(name):
    """Which repo a file belongs to, and its name in there."""
    part, _, rest = name.partition("/")
    return (part, rest) if part in folders()[1:] else ("", name)


def git(folder, *args, text=True):
    # A git hook sets GIT_DIR and GIT_INDEX_FILE for its own repo. They must not leak into the others.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.run(["git", *args], cwd=ROOT / folder, capture_output=True, text=text, env=env).stdout


def full(folder, name):
    return f"{folder}/{name}" if folder else name


def changed():
    """Every file that differs from the last commit of its repo. A renamed file counts twice: gone, and new."""
    return [full(f, line[3:].strip('"'))
            for f in folders() for line in git(f, "status", "--porcelain", "-uall", "--no-renames").splitlines()]


def _by_repo(names):
    found = {}
    for name in names:
        folder, rest = home(name)
        found.setdefault(folder, []).append(rest or ".")
    return found.items()


def tracked(names):
    return [full(f, line) for f, own in _by_repo(names) for line in git(f, "ls-files", "--", *own).splitlines()]


def unstage(name):
    folder, rest = home(name)
    git(folder, "reset", "-q", "--", rest)


def in_last_commit(name):
    folder, rest = home(name)
    return bool(git(folder, "ls-tree", "--name-only", "HEAD", "--", rest))


def diff(names):
    return "".join(git(f, "diff", "HEAD", "--", *own) for f, own in _by_repo(names))


def committed(name):
    folder, rest = home(name)
    return git(folder, "show", f"HEAD:{rest}", text=False)
