"""Tests the runner with a scripted stand-in for Cline: python3 -m unittest discover tools"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RUNNER = Path(__file__).with_name("gemma.py")
TASK = "---\nedit: a.py\nread: b.py\nverify: grep -q done a.py\n---\nFinish a.py\n"
USAGE = """print('{"type":"agent_event","event":{"type":"usage","inputTokens":%d,"outputTokens":0}}', flush=True)\n"""
RESULT = """print('{"type":"run_result","finishReason":"completed"}')\n"""
# Counts its own runs, so a script can behave differently in a later session.
COUNT = "import os,sys,time\nfrom pathlib import Path\nc=Path(os.environ['COUNT']);n=len(c.read_text())+1;c.write_text('x'*n)\n"


class RunnerTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name).resolve()
        self.repo = self.top / "repo"
        self.repo.mkdir()
        for name, text in {"a.py": "start\n", "b.py": "keep\n", "c.py": "mine\n", ".gitignore": ".gemma/\n"}.items():
            (self.repo / name).write_text(text)
        for command in (["init", "-q"], ["add", "-A"],
                        ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "x"]):
            subprocess.run(["git", *command], cwd=self.repo, check=True)
        self.count = self.top / "count"
        self.count.write_text("")

    def run_task(self, body, task=TASK):
        cline = self.top / "cline"
        cline.write_text(f"#!{sys.executable}\n{COUNT}{body}")
        cline.chmod(0o755)
        file = self.top / "task.md"
        file.write_text(task)
        env = {**os.environ, "COACH_ROOT": str(self.repo), "CLINE_BIN": str(cline), "COUNT": str(self.count)}
        return subprocess.run([sys.executable, RUNNER, file], capture_output=True, text=True, env=env)

    def sessions(self):
        return len(self.count.read_text())

    def test_success_takes_one_session(self):
        result = self.run_task("Path('a.py').write_text('done')\n" + USAGE % 6000 + RESULT)
        self.assertEqual((0, 1), (result.returncode, self.sessions()), result.stderr)

    def test_a_full_window_starts_a_new_session_with_the_progress(self):
        body = ("if n==1:\n    Path('a.py').write_text('half')\n    " + USAGE % 25000 + "    time.sleep(30)\n"
                "assert '+half' in sys.argv[-1]\nPath('a.py').write_text('done')\n" + RESULT)
        result = self.run_task(body)
        self.assertEqual((0, 2), (result.returncode, self.sessions()), result.stdout + result.stderr)
        self.assertIn("window nearly full, peak 25000", result.stdout)

    def test_other_files_are_put_back(self):
        (self.repo / "c.py").write_text("my unsaved work\n")
        body = ("Path('b.py').write_text('broken')\nPath('c.py').write_text('broken')\nPath('new.py').write_text('x')\n"
                "Path('a.py').write_text('done')\n" + RESULT)
        result = self.run_task(body)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("keep\n", (self.repo / "b.py").read_text())
        self.assertEqual("my unsaved work\n", (self.repo / "c.py").read_text())
        self.assertFalse((self.repo / "new.py").exists())
        self.assertEqual("x", (self.repo / ".gemma/strays/new.py").read_text())

    def test_it_gives_up_after_three_sessions_and_leaves_a_handoff(self):
        result = self.run_task("Path('a.py').write_text('wrong %d' % n)\n" + RESULT)
        self.assertEqual((1, 3), (result.returncode, self.sessions()))
        self.assertIn("Finish a.py", (self.repo / ".gemma/task.handoff.md").read_text())

    def test_a_big_task_never_starts(self):
        (self.repo / "b.py").write_text("x" * 50_000)
        result = self.run_task(RESULT)
        self.assertEqual((1, 0), (result.returncode, self.sessions()))
        self.assertIn("Too big", result.stderr)


if __name__ == "__main__":
    unittest.main()
