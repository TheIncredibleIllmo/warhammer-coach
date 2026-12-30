#!/usr/bin/env python3
"""Keep two agents from changing the same file at the same time.

    tools/claims.py                    who is editing what
    tools/claims.py release <file>     take a file back from a crashed agent (or: release all)
    tools/claims.py take <file> ...     claim files before you change them with a script

An agent claims a file by editing it. The hooks do that, see docs/orchestration.md. Nothing here reads
a conversation: a claim is a file name, an owner, a time and a checksum.
"""
import fcntl
import hashlib
import json
import os
import re
import sys
import time
from contextlib import contextmanager
from pathlib import Path

import repos

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".agents/hooks"))
import agent_hook

ROOT = Path(os.environ.get("COACH_ROOT") or Path(__file__).resolve().parents[1])
STORE = ROOT / ".gemma/claims.json"
RELEASED = ROOT / ".gemma/released.json"
STALE = 30 * 60  # seconds without a sign of life: the agent crashed or was closed
KEEP_RELEASED = 60 * 60  # seconds to remember released files

# Shell commands that can change a file they name, and git commands that can change any file.
WRITES = re.compile(r"(?<![=\-\d&])>(?!&|\s*/dev/null)|\b(?:sed\s+-\w*i|tee|mv|cp|rm|truncate|patch|git\s+(?:apply|rm|mv))\b"
                    r"|(?<!\.)\b(?:python3?|node|ruby|perl|bash|sh)\s+(?!-m\s+(?:unittest|pytest)\b)\S")
SWEEPS = re.compile(rf"\bgit\s+({agent_hook.GIT_OPTIONS})(?:stash(?!\s+(?:list|show))|(?:switch|checkout)(?!\s+(?:(?:-[\w]+|--[\w-]+)\s+)*-[bc]\b)|restore|reset|merge|rebase|pull)\b")


@contextmanager
def opened():
    """The live claims, locked while in use and saved afterwards."""
    STORE.parent.mkdir(exist_ok=True)
    with open(STORE.with_suffix(".lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            claims = json.loads(STORE.read_text())
        except (OSError, ValueError):
            claims = {}
        claims = {name: c for name, c in claims.items() if time.time() - c["at"] < STALE}
        yield claims
        fresh = STORE.with_suffix(".new")
        fresh.write_text(json.dumps(claims, indent=1))
        fresh.replace(STORE)


def inside(names):
    """Names relative to the repository. Files elsewhere are nobody's business."""
    full = [(ROOT / n).resolve() for n in names]
    return [str(f.relative_to(ROOT.resolve())) for f in full if f.is_relative_to(ROOT.resolve())]


def overlap(one, other):
    """The same file, or a folder and something in it."""
    a, b = Path(one), Path(other)
    return a == b or a in b.parents or b in a.parents


def mentions(command, name):
    """Does the command name this file, in full or from inside a folder?"""
    words = [w.removeprefix("./") for w in re.split(r"[\s'\"`;|&<>()=,:]+", command) if w]
    return any(name == w or name.endswith(f"/{w}") or f"/{name}/" in f"/{w}/" for w in words)


def checksum(name):
    file = ROOT / name
    return hashlib.sha256(file.read_bytes()).hexdigest() if file.is_file() else ""


def describe(name, claim):
    return f"{name} is being changed by {claim['owner']}, last seen {int((time.time() - claim['at']) / 60)} min ago"


def taken(claims, owner, names):
    return [describe(n, c) for n, c in claims.items() if c["owner"] != owner and any(overlap(n, name) for name in names)]


def refusal(found):
    return ("Collision: " + "; ".join(found) + ". Work on something else, or wait until it is done. "
            "If that agent crashed, ask the user to run: tools/claims.py release <file>")


def take(owner, names):
    """Claim files before changing them. Returns why not, or an empty string."""
    names = inside(names)
    with opened() as claims:
        if found := taken(claims, owner, names):
            return refusal(found)
        for claim in claims.values():
            if claim["owner"] == owner:
                claim["at"] = time.time()
        for name in names:
            claims[name] = {"owner": owner, "at": time.time(), "sum": None}  # unknown until the change is done
    return ""


def swept(command, cwd):
    """The repos whose files a git command in here can change at once. None when the text does not show it for sure."""
    places = []
    for match in SWEEPS.finditer(command):
        dirs = []
        for option in re.finditer(agent_hook.GIT_OPTION, match.group(1)):
            text = option.group(0)
            if text.startswith("-C"):
                dirs.append(text[2:].lstrip())
            elif not re.match(r"^(?:--no-pager$|--paginate$|-[pPvh]$)", text):
                return None
        if len(dirs) > 1:
            return None
        places.append(dirs[0] if dirs else ".")
    # A setting, in "-c" or in the environment, can name another work tree.
    if places and re.search(r"\b(?:cd|pushd)\b|\bGIT_\w+=", command) or any(not re.fullmatch(r"[\w./-]+", p) for p in places):
        return None
    found = set()
    for place in places:
        folder = (Path(cwd or ROOT) / place).resolve()
        if not folder.is_relative_to(ROOT.resolve()):
            return None
        found.add(repos.home(f"{folder.relative_to(ROOT.resolve()).as_posix()}/")[0])
    return found


def shell(owner, command, cwd=None):
    """The same for a shell command, as far as its text shows what it changes."""
    sweeps = swept(command, cwd)
    with opened() as claims:
        others = {n: c for n, c in claims.items() if c["owner"] != owner}
        named = {n: c for n, c in others.items() if mentions(command, n)}
        hit = {n: c for n, c in others.items() if sweeps is None or repos.home(n)[0] in sweeps}
        if WRITES.search(command):
            hit |= named
        if hit:
            return refusal([describe(n, c) for n, c in hit.items()])
        for claim in claims.values():
            if claim["owner"] == owner:
                claim.update(at=time.time(), sum=None)
    return ""


def crashed(owner):
    """The owner's files that somebody else changed since the owner's last change. Reported once."""
    with opened() as claims:
        mine = {n: c for n, c in claims.items() if c["owner"] == owner and c["sum"] is not None}
        changed = [n for n, c in mine.items() if checksum(n) != c["sum"]]
        for name in changed:
            claims[name]["sum"] = checksum(name)
    return changed


def settle(owner, names=()):
    """A change is done: remember how the owner left its files."""
    done = inside(names)
    with opened() as claims:
        for name, claim in claims.items():
            if claim["owner"] == owner and (claim["sum"] is None or name in done) and not (ROOT / name).is_dir():
                claim["sum"] = checksum(name)


def load_released():
    """Recently released files, forgetting entries older than one hour."""
    try:
        released = json.loads(RELEASED.read_text())
    except (OSError, ValueError):
        return {}
    if not isinstance(released, dict):
        return {}
    now = time.time()
    return {name: r for name, r in released.items()
            if isinstance(r, dict) and isinstance(r.get("owner"), str)
            and isinstance(r.get("at"), (int, float)) and not isinstance(r.get("at"), bool)
            and now - r["at"] < KEEP_RELEASED}


def save_released(released):
    fresh = RELEASED.with_suffix(".new")
    fresh.write_text(json.dumps(released, indent=1))
    fresh.replace(RELEASED)


def release(owner="", names=()):
    """Drop an owner's claims, only those on `names` when given. Without an owner: anybody's."""
    names = inside(names)
    with opened() as claims:
        released = load_released()
        now = time.time()
        for name in list(claims):
            if owner in ("", claims[name]["owner"]) and (not names or any(overlap(name, n) for n in names)):
                released[name] = {"owner": claims[name]["owner"], "at": now}
                del claims[name]
        save_released(released)


def held(owner, others=False):
    """The names this owner has claimed, or with `others` the ones everybody else has."""
    with opened() as claims:
        return [n for n, c in claims.items() if (c["owner"] != owner) == others]


def protected(owner, since=0):
    """The names other owners hold now or have released since `since`."""
    with opened() as claims:
        active = {n for n, c in claims.items() if c["owner"] != owner}
        recent = {n for n, r in load_released().items() if r["owner"] != owner and r["at"] >= since}
        return sorted(active | recent)


def main():
    if sys.argv[1:2] == ["take"] and len(sys.argv) > 2:
        session = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
        owner = os.environ.get("COACH_OWNER") or (f"claude:{session[-12:]}" if session else f"shell:{os.getppid()}")
        if problem := take(owner, sys.argv[2:]):
            sys.exit(problem)
    elif sys.argv[1:2] == ["release"] and len(sys.argv) == 3:
        release(names=() if sys.argv[2] == "all" else [sys.argv[2]])
    elif len(sys.argv) > 1:
        sys.exit(__doc__)
    with opened() as claims:
        print("\n".join(describe(n, c) for n, c in claims.items()) or "Nobody is changing anything.")


if __name__ == "__main__":
    main()
