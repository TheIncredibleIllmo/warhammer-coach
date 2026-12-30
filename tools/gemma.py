#!/usr/bin/env python3
"""Run one small task with Cline and a local model that only has a 32K window.

    tools/gemma.py docs/tasks/<name>.md

The model never gets to fill its window: this script stops the session early, carries the
progress into a fresh one, checks the result itself and gives up after three sessions.
See docs/cline-playbook.md.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(os.environ.get("COACH_ROOT", Path(__file__).resolve().parents[1]))
WORK = ROOT / ".gemma"
CLINE = os.environ.get("CLINE_BIN", "cline")
MODEL = os.environ.get("WH_MODEL", "gemma4:12b")

ROTATE_AT = 24_000       # start a new session here, leaving 8K for the last answer
MAX_TASK_TOKENS = 10_000  # task text plus the files it reads and edits
MAX_READ_FILES = 3
MAX_SESSIONS = 3
SESSION_SECONDS = 300


@dataclass
class Task:
    edit: str
    read: list[str]
    verify: str
    text: str


def load(path):
    _, head, text = path.read_text().split("---\n", 2)
    fields = dict(line.split(":", 1) for line in head.splitlines() if line.strip())
    read = [f.strip() for f in fields.get("read", "").split(",") if f.strip()]
    return Task(fields["edit"].strip(), read, fields["verify"].strip(), text.strip())


def tokens(text):
    """A cautious estimate: code runs at about 3.5 characters per token."""
    return int(len(text) / 3.5)


def content(name):
    file = ROOT / name
    return file.read_text() if file.is_file() else ""


def preflight(task):
    size = tokens(task.text + "".join(content(f) for f in [task.edit, *task.read]))
    if "," in task.edit or not task.edit:
        sys.exit("Too big: a task edits exactly one file. Split it.")
    if len(task.read) > MAX_READ_FILES:
        sys.exit(f"Too big: at most {MAX_READ_FILES} files to read. Split it.")
    if size > MAX_TASK_TOKENS:
        sys.exit(f"Too big: about {size} tokens, the limit is {MAX_TASK_TOKENS}. Split it or give it to Antigravity.")
    return size


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout


def changed_files():
    """Every file that differs from HEAD, with its content (None when deleted)."""
    names = [line[3:].split(" -> ")[-1].strip('"') for line in git("status", "--porcelain", "-uall").splitlines()]
    return {n: (ROOT / n).read_bytes() if (ROOT / n).is_file() else None
            for n in names if not n.startswith(WORK.name)}


def undo_strays(before, task):
    """Put back every file the model touched outside the one it may edit. Copies go to .gemma/strays."""
    after = changed_files()
    strays = [n for n in {**before, **after} if n != task.edit and before.get(n, b"\0clean") != after.get(n, b"\0clean")]
    for name in strays:
        file = ROOT / name
        if after.get(name) is not None:  # never lose anything: it may be someone else's edit
            kept = WORK / "strays" / name
            kept.parent.mkdir(parents=True, exist_ok=True)
            kept.write_bytes(after[name])
        original = before.get(name)
        if name not in before and git("ls-files", "--", name):
            original = subprocess.run(["git", "show", f"HEAD:{name}"], cwd=ROOT, capture_output=True).stdout
        if original is None:
            file.unlink(missing_ok=True)
        else:
            file.write_bytes(original)
    return strays


def build_prompt(task, handoff):
    files = ", ".join(task.read) or "nothing else"
    return "\n".join(filter(None, [
        task.text,
        f"\nEdit only {task.edit}. Read only that file and: {files}. Do not run builds or tests; that is done for you.",
        "Stop as soon as the file is saved.",
        handoff,
    ]))


def run_session(prompt, rotate_at):
    """Return (why it ended, highest token count seen)."""
    command = [CLINE, "--act", "--auto-approve", "true", "--json", "--data-dir", str(WORK / "cline"),
               "-P", "ollama", "-m", MODEL, "-t", str(SESSION_SECONDS), prompt]
    process = subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                               env={**os.environ, "CLINE_TRUST_WORKSPACE": "1"})
    peak, reason = 0, "ended without a result"
    for line in process.stdout:
        try:
            message = json.loads(line)
        except ValueError:
            continue
        event = message.get("event") or {}
        if event.get("type") == "usage":
            peak = max(peak, event.get("inputTokens", 0) + event.get("outputTokens", 0))
            if peak >= rotate_at:
                process.terminate()
                reason = "window nearly full"
                break
        if message.get("type") == "run_result":
            reason = message.get("finishReason", reason)
    process.wait()
    return reason, peak


def write_handoff(task, reason, failure):
    """All the next session needs to know. Short on purpose."""
    diff = git("diff", "HEAD", "--", task.edit)[-4000:]
    return "\n".join(filter(None, [
        f"\nA previous session worked on this and stopped: {reason}.",
        f"Its changes are already saved in {task.edit}:\n{diff}" if diff else "",
        f"The check failed. Fix this:\n{failure[-2000:]}" if failure else "",
    ]))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("task", type=Path)
    parser.add_argument("--rotate-at", type=int, default=ROTATE_AT)
    parser.add_argument("--check-only", action="store_true", help="only check that the task is small enough")
    options = parser.parse_args()

    task = load(options.task)
    print(f"Task needs about {preflight(task)} tokens of files and text")
    if options.check_only:
        return

    original, handoff = content(task.edit), ""
    for session in range(1, MAX_SESSIONS + 1):
        before, started = changed_files(), time.monotonic()
        reason, peak = run_session(build_prompt(task, handoff), options.rotate_at)
        strays = undo_strays(before, task)
        print(f"Session {session}: {reason}, peak {peak} tokens, {time.monotonic() - started:.0f}s"
              + (f", undid {', '.join(strays)}" if strays else ""))

        failure = f"{task.edit} was not changed."
        if content(task.edit) != original:
            check = subprocess.run(task.verify, shell=True, cwd=ROOT, capture_output=True, text=True)
            failure = check.stdout + check.stderr if check.returncode else ""
            if not failure and not check.returncode:
                print(f"Done: {task.edit} passes `{task.verify}`. Review the diff before committing.")
                return
        handoff = write_handoff(task, reason, failure)

    note = WORK / f"{options.task.stem}.handoff.md"
    note.parent.mkdir(exist_ok=True)
    note.write_text(f"# {options.task.stem}: needs a bigger model\n\n{task.text}\n{handoff}\n")
    sys.exit(f"Not solved in {MAX_SESSIONS} sessions. Give Antigravity {options.task} and {note.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
