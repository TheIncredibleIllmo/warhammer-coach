#!/usr/bin/env python3
"""Tests for tools/run_tasks.py --copies without creating worktrees or running agents."""
import io
import sys
import tempfile
import threading
import time
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_tasks


class FakeProcess:
    def __init__(self, code=0, output=("done\n",)):
        self.stdout = list(output)
        self.returncode = code

    def wait(self):
        return self.returncode


class RunTasksCopiesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def task_file(self, name):
        path = self.root / f"{name}.md"
        path.write_text("Edit: API/a.cs\n", encoding="utf-8")
        return path

    def test_two_tasks_for_one_repo_both_run(self):
        first, second = self.task_file("first"), self.task_file("second")
        add_calls, run_calls = [], []

        def fake_run(cmd, **_kwargs):
            add_calls.append(cmd)
            return SimpleNamespace(returncode=0, stdout=f"{self.root / cmd[3]}\n", stderr="")

        def fake_popen(cmd, **kwargs):
            run_calls.append((cmd, kwargs.get("cwd")))
            return FakeProcess()

        out = io.StringIO()
        with patch.object(run_tasks.repos, "git", return_value="claude/base\n"), \
             patch.object(run_tasks.subprocess, "run", side_effect=fake_run), \
             patch.object(run_tasks.subprocess, "Popen", side_effect=fake_popen), \
             redirect_stdout(out):
            failed = run_tasks.run_copies([first, second])

        self.assertFalse(failed)
        self.assertEqual(len(add_calls), 2)
        for cmd in add_calls:
            self.assertEqual(cmd[-2:], ["--from", "claude/base"])
        self.assertEqual({Path(cmd[2]) for cmd, _ in run_calls}, {first.resolve(), second.resolve()})
        for cmd, cwd in run_calls:
            self.assertEqual(cmd[1], cwd / "tools" / "run_task.py")
        text = out.getvalue()
        self.assertIn(f"first: passed ({self.root / 'first'})", text)
        self.assertIn(f"second: passed ({self.root / 'second'})", text)

    def test_one_copy_for_each_builder_at_once(self):
        files = [self.task_file(f"t{i}") for i in range(6)]
        lock = threading.Lock()
        active = 0
        peak = 0

        def fake_run(cmd, **_kwargs):
            return SimpleNamespace(returncode=0, stdout=f"{self.root / cmd[3]}\n", stderr="")

        def fake_popen(_cmd, **_kwargs):
            nonlocal active, peak
            with lock:
                active += 1
                peak = max(peak, active)
            time.sleep(0.05)
            with lock:
                active -= 1
            return FakeProcess()

        with patch.object(run_tasks.repos, "git", return_value="main\n"), \
             patch.object(run_tasks.subprocess, "run", side_effect=fake_run), \
             patch.object(run_tasks.subprocess, "Popen", side_effect=fake_popen), \
             redirect_stdout(io.StringIO()):
            failed = run_tasks.run_copies(files)

        self.assertFalse(failed)
        self.assertLessEqual(peak, 4)

    def test_failed_copy_does_not_stop_others(self):
        bad, good = self.task_file("bad"), self.task_file("good")
        ran = []

        def fake_run(cmd, **_kwargs):
            if cmd[3] == "bad":
                return SimpleNamespace(returncode=1, stdout="", stderr="fetch failed\n")
            return SimpleNamespace(returncode=0, stdout=f"{self.root / cmd[3]}\n", stderr="")

        def fake_popen(cmd, **_kwargs):
            ran.append(Path(cmd[2]).stem)
            return FakeProcess()

        out = io.StringIO()
        with patch.object(run_tasks.repos, "git", return_value="main\n"), \
             patch.object(run_tasks.subprocess, "run", side_effect=fake_run), \
             patch.object(run_tasks.subprocess, "Popen", side_effect=fake_popen), \
             redirect_stdout(out):
            failed = run_tasks.run_copies([bad, good])

        self.assertTrue(failed)
        self.assertEqual(ran, ["good"])
        text = out.getvalue()
        self.assertIn("bad: not started, fetch failed", text)
        self.assertIn(f"good: passed ({self.root / 'good'})", text)


if __name__ == "__main__":
    unittest.main()
