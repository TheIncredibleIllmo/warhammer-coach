"""Tests for tools/usage.py drift: python3 -m unittest tools/test_drift.py"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_run_task import ToolTests


class DriftTests(ToolTests):
    def add_run(self, index, **changes):
        base = {
            "id": f"r{index}",
            "at": f"2026-12-29T00:{index:02d}:00+00:00",
            "kind": "scripted",
            "tool": "gemma",
            "model": "m",
            "task": "t",
            "level": 1,
            "tokens_in": 100,
            "tokens_cached": 0,
            "tokens_out": 0,
            "seconds": 5,
            "sessions": 1,
            "session_ids": [],
            "tries": 1,
            "passed": True,
            "stopped": "",
            "escalated_to": None,
        }
        base.update(changes)
        (self.repo / ".usage").mkdir(exist_ok=True)
        with (self.repo / ".usage/runs.jsonl").open("a") as file:
            file.write(json.dumps(base) + "\n")

    def test_empty_ledger_prints_message_and_exits_zero(self):
        result = self.run_tool("usage.py", "drift")
        self.assertEqual(0, result.returncode)
        self.assertEqual("No scripted runs yet.\n", result.stdout)

    def test_nine_judged_runs_are_too_few(self):
        for i in range(9):
            self.add_run(i, passed=False, tries=2)
        result = self.run_tool("usage.py", "drift")
        self.assertEqual(0, result.returncode)
        self.assertIn("| gemma | 9 | 0% | - | no pass yet | - | too few runs |", result.stdout)

    def test_exactly_sixty_percent_is_no_alarm(self):
        for i in range(10):
            self.add_run(i, passed=True, tries=1 if i < 6 else 2)
        result = self.run_tool("usage.py", "drift")
        self.assertEqual(0, result.returncode)
        self.assertIn("| gemma | 10 | 60% | - | 100 | - | ok |", result.stdout)

    def test_first_try_under_sixty_percent_alarms(self):
        for i in range(10):
            self.add_run(i, passed=True, tries=1 if i < 5 else 2)
        result = self.run_tool("usage.py", "drift")
        self.assertEqual(1, result.returncode)
        self.assertIn("| gemma | 10 | 50% | - | 100 | - | alarm: first try 50% |", result.stdout)

    def test_tokens_over_twice_before_alarms_only_with_ten_runs_before(self):
        for i in range(9):
            self.add_run(i, tokens_in=100)
        for i in range(9, 19):
            self.add_run(i, tokens_in=300)
        result = self.run_tool("usage.py", "drift")
        self.assertEqual(0, result.returncode)
        self.assertIn("| gemma | 19 | 100% | 100% | 300 | 100 | ok |", result.stdout)

        self.add_run(19, tokens_in=300)
        result = self.run_tool("usage.py", "drift")
        self.assertEqual(1, result.returncode)
        self.assertIn("| gemma | 20 | 100% | 100% | 300 | 120 | alarm: tokens x2.5 |", result.stdout)

    def test_both_alarms_at_once(self):
        for i in range(10):
            self.add_run(i, passed=True, tries=1, tokens_in=100)
        for i in range(10, 20):
            self.add_run(i, passed=True, tries=1 if i < 15 else 2, tokens_in=240)
        result = self.run_tool("usage.py", "drift")
        self.assertEqual(1, result.returncode)
        self.assertIn("alarm: first try 50%, tokens x2.4", result.stdout)

    def test_unjudged_runs_are_excluded_from_counts_but_wrong_checks_are_reported(self):
        self.add_run(0, passed=None, stopped="check was wrong", tokens_in=9999)
        for i in range(1, 21):
            self.add_run(i, passed=True, tries=1, tokens_in=100)
        self.add_run(21, passed=None, stopped="check was wrong", tokens_in=9999)
        self.add_run(22, passed=None, stopped="interrupted", tokens_in=9999)
        result = self.run_tool("usage.py", "drift")
        self.assertEqual(0, result.returncode)
        self.assertIn("| gemma | 20 | 100% | 100% | 100 | 100 | ok |", result.stdout)
        self.assertIn("1 in the last 20 scripted runs, 2 in all", result.stdout)

    def test_old_run_without_tries_uses_sessions(self):
        for i in range(10):
            run = {
                "id": f"old{i}",
                "at": f"2026-12-29T00:{i:02d}:00+00:00",
                "kind": "scripted",
                "tool": "copilot",
                "model": "m",
                "task": "t",
                "level": 2,
                "tokens_in": 100,
                "tokens_cached": 50,
                "tokens_out": 0,
                "seconds": 5,
                "sessions": 1 if i < 6 else 2,
                "session_ids": [],
                "passed": True,
                "stopped": "",
                "escalated_to": None,
            }
            (self.repo / ".usage").mkdir(exist_ok=True)
            with (self.repo / ".usage/runs.jsonl").open("a") as file:
                file.write(json.dumps(run) + "\n")
        result = self.run_tool("usage.py", "drift")
        self.assertEqual(0, result.returncode)
        self.assertIn("| copilot | 10 | 60% | - | 150 | - | ok |", result.stdout)

    def test_runs_are_ordered_by_at(self):
        for i in range(10):
            self.add_run(i, at=f"2026-12-30T00:{i:02d}:00+00:00", passed=True, tries=2, tokens_in=300)
        for i in range(10, 20):
            self.add_run(i, at=f"2026-12-29T00:{i:02d}:00+00:00", passed=True, tries=1, tokens_in=100)
        result = self.run_tool("usage.py", "drift")
        self.assertEqual(1, result.returncode)
        self.assertIn("| gemma | 20 | 0% | 100% | 300 | 100 | alarm: first try 0%, tokens x3.0 |", result.stdout)


if __name__ == "__main__":
    unittest.main()
