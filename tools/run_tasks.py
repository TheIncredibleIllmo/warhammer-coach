#!/usr/bin/env python3
"""Run several tasks, side by side where they cannot disturb each other.

    tools/run_tasks.py docs/tasks/<one>.md docs/tasks/<two>.md ...
    tools/run_tasks.py --copies docs/tasks/<one>.md docs/tasks/<two>.md ...
    tools/run_tasks.py                                               which repos are free right now

Tasks for the same repo run one after the other, in the order given. Different repos run at the same time.
When a task fails its three tries, the tasks after it in the same repo are not started: they may build on it.
"""
import fcntl
import subprocess
import sys
import threading
from pathlib import Path

import repos
import run_task

SAY = threading.Lock()
COPIES = threading.Semaphore(4)  # Antigravity, Codex, Gemma and Qwen
MAKING = threading.Lock()  # two new copies at once would run git on the same repos


def say(name, line):
    with SAY:
        print(f"[{name}] {line}", flush=True)


def lanes(files):
    """The tasks of each repo, in order. A task that touches two repos joins the lane of both."""
    found = []
    for index, file in enumerate(files):
        touched = {repos.home(e)[0] or "shared" for e in run_task.load(file).edit}
        joined = [lane for lane in found if lane[0] & touched]
        found = [lane for lane in found if lane not in joined]
        merged = sorted([entry for lane in joined for entry in lane[1]] + [(index, file)])
        found.append((touched.union(*(lane[0] for lane in joined)), merged))
    return [[file for _, file in lane] for _, lane in found]


def free():
    """The repos where nobody runs a task."""
    names = []
    for name in ("shared", *repos.folders()[1:]):
        try:
            with open(run_task.WORK / f"{name}.lane", "a") as lane:
                fcntl.flock(lane, fcntl.LOCK_EX | fcntl.LOCK_NB)
            names.append(name)
        except BlockingIOError:
            continue
    return names


def run_lane(files, results):
    for number, file in enumerate(files):
        process = subprocess.Popen([sys.executable, Path(__file__).with_name("run_task.py"), file],
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in process.stdout:
            say(file.stem, line.rstrip())
        results[file] = "passed" if process.wait() == 0 else "failed"
        if process.returncode:
            results.update({f: f"not started, {file.stem} failed" for f in files[number + 1:]})
            return


def base_branch():
    branch = repos.git("", "branch", "--show-current").strip()
    return branch if branch.startswith("claude/") else ""


def make_copy(file, base):
    cmd = [sys.executable, Path(__file__).with_name("workspace.py"), "add", file.stem, "--agent", "claude"]
    if base:
        cmd += ["--from", base]
    with MAKING:
        proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        return None, (proc.stderr or proc.stdout).strip() or f"exit {proc.returncode}"
    return Path(proc.stdout.strip()), ""


def run_copy(file, base, results):
    with COPIES:
        copy, error = make_copy(file, base)
        if not copy:
            say(file.stem, f"not started: {error}")
            results[file] = (f"not started, {error}", None)
            return
        cmd = [sys.executable, copy / "tools" / "run_task.py", str(file.resolve())]
        process = subprocess.Popen(cmd, cwd=copy, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in process.stdout:
            say(file.stem, line.rstrip())
        results[file] = ("passed" if process.wait() == 0 else "failed", copy)


def run_copies(files):
    base, results = base_branch(), {}
    threads = [threading.Thread(target=run_copy, args=(f, base, results)) for f in files]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    lines = []
    for file in files:
        status, copy = results.get(file, ("failed", None))
        lines.append(f"{file.stem}: {status} ({copy})" if copy else f"{file.stem}: {status}")
    print("\n" + "\n".join(lines))
    return any(status != "passed" for status, _ in results.values()) or len(results) < len(files)


def main():
    args = sys.argv[1:]
    copies = args[:1] == ["--copies"]
    files = [Path(a) for a in (args[1:] if copies else args)]
    if not files and not copies:
        run_task.WORK.mkdir(exist_ok=True)
        print("Free: " + (", ".join(free()) or "none, everybody is at work"))
        return
    if not files or any(not f.is_file() for f in files):
        sys.exit(__doc__)
    if copies:
        sys.exit(run_copies(files))
    results = {}
    threads = [threading.Thread(target=run_lane, args=(lane, results)) for lane in lanes(files)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    print("\n" + "\n".join(f"{f.stem}: {results.get(f, 'failed')}" for f in files))
    sys.exit(any(r != "passed" for r in results.values()) or len(results) < len(files))


if __name__ == "__main__":
    main()
