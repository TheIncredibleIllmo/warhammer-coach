"""Tests for tools/recover.py using temporary folders via COACH_ROOT."""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "recover.py"


def git(cwd, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.run(
        ["git", *args], cwd=cwd, env=env, text=True, capture_output=True, check=True
    ).stdout.strip()


class RecoverTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.parent = Path(temp.name).resolve()
        self.root = self.parent / "project"
        self.root.mkdir()
        git(self.root, "init", "-b", "main")
        git(self.root, "config", "user.name", "Test")
        git(self.root, "config", "user.email", "test@example.com")
        (self.root / ".gitignore").write_text(".gemma/\n")
        (self.root / "README.md").write_text("hi\n")
        git(self.root, "add", ".")
        git(self.root, "commit", "-m", "initial")
        self.env = {**os.environ, "COACH_ROOT": str(self.root)}

    def run_recover(self):
        return subprocess.run(
            [sys.executable, str(SCRIPT)],
            env=self.env,
            text=True,
            capture_output=True,
            timeout=15,
        )

    def test_everything_empty(self):
        result = self.run_recover()
        self.assertEqual(result.returncode, 0, result.stderr)
        out = result.stdout
        for heading in (
            "Claimed files",
            "Repos with a running task",
            "Workspace copies",
            "Hand-over notes",
            "Uncommitted files",
            "Agents without quota",
        ):
            self.assertIn(f"{heading}\nnone", out)
        self.assertEqual(out.splitlines()[-1], "Nothing was changed.")
        self.assertFalse((self.root / ".gemma").exists())

    def test_shows_claim_handoff_and_quota_off(self):
        gemma = self.root / ".gemma"
        gemma.mkdir()
        claims_file = gemma / "claims.json"
        claims_file.write_text(json.dumps({
            "tools/example.py": {"owner": "claude:abc123", "at": time.time() - 120, "sum": None},
        }))
        handoff = gemma / "fix-bug.handoff.md"
        handoff.write_text("# fix-bug: stopped\n")
        until = (datetime.now(timezone.utc) + timedelta(hours=2)).replace(microsecond=0)
        off_file = gemma / "off.json"
        off_file.write_text(json.dumps({"copilot": until.isoformat(timespec="seconds")}))

        before_files = sorted(p.name for p in gemma.iterdir())
        result = self.run_recover()
        after_files = sorted(p.name for p in gemma.iterdir())

        self.assertEqual(result.returncode, 0, result.stderr)
        out = result.stdout
        self.assertIn("tools/example.py is being changed by claude:abc123, last seen 2 min ago", out)
        self.assertIn("fix-bug.handoff.md (", out)
        self.assertIn(f"copilot (until {until.strftime('%Y-%m-%d %H:%M UTC')})", out)
        self.assertIn("Repos with a running task\nnone", out)
        self.assertIn("Workspace copies\nnone", out)
        self.assertIn("Uncommitted files\nnone", out)
        self.assertEqual(out.splitlines()[-1], "Nothing was changed.")
        self.assertEqual(before_files, after_files)


if __name__ == "__main__":
    unittest.main()
