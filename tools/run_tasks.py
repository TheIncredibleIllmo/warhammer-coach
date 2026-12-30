#!/usr/bin/env python3
"""Run several tasks, side by side where they cannot disturb each other.

    tools/run_tasks.py docs/tasks/<one>.md docs/tasks/<two>.md ...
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


def main():
    files = [Path(a) for a in sys.argv[1:]]
    if not files:
        run_task.WORK.mkdir(exist_ok=True)
        print("Free: " + (", ".join(free()) or "none, everybody is at work"))
        return
    if any(not f.is_file() for f in files):
        sys.exit(__doc__)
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
