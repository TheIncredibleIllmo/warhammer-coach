"""Tests for canaries.py and run_task.py --canary: python3 -m unittest discover tools"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
START = (
    "import json,os,sys,time\n"
    "from pathlib import Path\n"
    "c=Path(__file__+'.count');n=len(c.read_text())+1 if c.exists() else 1;c.write_text('x'*n)\n"
    "prompt=sys.argv[-1]\n"
)
DONE = "Path('a.py').write_text('done')\n"
WRONG = "Path('a.py').write_text('wrong %d' % n)\n"
GIT_ID = ["-c", "user.name=t", "-c", "user.email=t@example.com"]


def say(message):
    return f"print(json.dumps({message!r}), flush=True)\n"


def gemma_usage(size):
    return say({"type": "agent_event", "event": {"type": "usage", "inputTokens": size, "outputTokens": 10, "cacheReadTokens": 0}})


def agy_usage(size):
    return say({
        "event": "step_update",
        "conversation_id": "c1",
        "step_update": {"step_index": 1, "usage": {"input_tokens": size, "output_tokens": 5, "cache_read_tokens": 7}},
    })


def copilot_usage(size):
    model = {"usage": {"inputTokens": size + 7, "cacheReadTokens": 7, "cacheWriteTokens": size, "outputTokens": 5}}
    report = {"totalNanoAiu": 10**9, "modelMetrics": {"terra": model}}
    return say({"type": "session.start", "data": {"sessionId": "s1"}}) + (
        f"Path(sys.argv[sys.argv.index('--usage-output-file') + 1]).write_text(json.dumps({report!r}))\n"
    )


def commit_all(cwd, message="init"):
    subprocess.run(["git", "add", "-A"], cwd=cwd, check=True, capture_output=True)
    subprocess.run(["git", *GIT_ID, "commit", "-qm", message], cwd=cwd, check=True, capture_output=True)


def init_repo(path):
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=path, check=True, capture_output=True)


class CanaryTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name).resolve()
        self.repo = self.top / "warhammer-coach"
        self.work = self.top / "warhammer-coach-work"
        self.home = self.top / "home"
        self.home.mkdir()
        init_repo(self.repo)
        (self.repo / "a.py").write_text("start\n")
        (self.repo / "b.py").write_text("keep\n")
        (self.repo / ".gitignore").write_text(".gemma/\n.usage/\nAPI/\n")
        tools_copy = self.repo / "tools"
        tools_copy.mkdir()
        for src in TOOLS.glob("*.py"):
            if not src.name.startswith("test_"):
                shutil.copy2(src, tools_copy / src.name)
        hooks_copy = self.repo / ".agents" / "hooks"
        hooks_copy.mkdir(parents=True)
        shutil.copy2(TOOLS.parent / ".agents" / "hooks" / "agent_hook.py", hooks_copy / "agent_hook.py")
        (self.repo / "docs" / "canaries").mkdir(parents=True)
        commit_all(self.repo)
        self.env = {**os.environ, "COACH_ROOT": str(self.repo), "COACH_HOME": str(self.home)}
        for name in ("COACH_SCRIPTED", "COACH_OWNER", "CLAUDE_CODE_SESSION_ID"):
            self.env.pop(name, None)
        for tool in ("cline", "agy", "claude", "copilot"):
            self.fake(tool, "sys.exit('not expected')\n")

    def fake(self, tool, body):
        file = self.top / tool
        file.write_text(f"#!{sys.executable}\n{START}{body}")
        file.chmod(0o755)
        self.env[f"{tool.upper()}_BIN"] = str(file)

    def run_tool(self, script, *args):
        return subprocess.run([sys.executable, TOOLS / script, *args], capture_output=True, text=True, env=self.env)

    def add_canary(self, name, head="", body="Finish a.py\n"):
        path = self.repo / "docs" / "canaries" / f"{name}.md"
        path.write_text(f"---\nedit: a.py\nread: b.py\nverify: grep -q done a.py\n{head}---\n{body}")
        return path

    def ledger(self):
        file = self.repo / ".usage" / "runs.jsonl"
        return [json.loads(line) for line in file.read_text().splitlines()] if file.exists() else []

    def test_run_task_canary_skips_branch_check_keeps_tool_and_logs_canary_kind(self):
        origin = self.top / "origin.git"
        subprocess.run(["git", "init", "--bare", "-b", "main", str(origin)], check=True, capture_output=True)
        subprocess.run(["git", "remote", "add", "origin", str(origin)], cwd=self.repo, check=True)
        subprocess.run(["git", "push", "-u", "origin", "main"], cwd=self.repo, check=True, capture_output=True)
        task = self.add_canary("alpha")
        self.fake("copilot", WRONG + copilot_usage(100))

        result = self.run_tool("run_task.py", str(task), "--canary", "--tool", "copilot")

        self.assertEqual(1, result.returncode)
        [run] = self.ledger()
        self.assertEqual(("canary", "copilot", 3, None, False), (run["kind"], run["tool"], run["sessions"], run["escalated_to"], run["passed"]))

    def test_usage_report_ignores_canary_runs(self):
        self.add_canary("alpha")
        self.fake("cline", DONE + gemma_usage(100))
        self.run_tool("run_task.py", str(self.repo / "docs/canaries/alpha.md"), "--canary", "--level", "1")

        out = self.run_tool("usage.py", "report").stdout
        self.assertIn("No scripted runs yet.", out)
        self.assertNotIn("alpha", out)

    def test_canaries_run_passes_and_removes_copy(self):
        self.add_canary("alpha", head="level: 1\n")
        self.fake("cline", DONE + gemma_usage(1000))

        result = self.run_tool("canaries.py", "run", "--tool", "gemma")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertRegex(result.stdout, r"alpha: passed on try 1, 1,010 tokens, \d+s")
        self.assertEqual(["canary"], [r["kind"] for r in self.ledger()])
        self.assertFalse((self.work / "canary-alpha-gemma").exists())

    def test_gemma_default_runs_only_level_one(self):
        self.add_canary("easy", head="level: 1\n")
        self.add_canary("hard", head="level: 2\n")
        self.fake("cline", DONE + gemma_usage(100))
        (self.repo / "docs/canaries/README.md").write_text("# Not a canary\n")

        result = self.run_tool("canaries.py", "run", "--tool", "gemma")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("easy: passed", result.stdout)
        self.assertNotIn("hard:", result.stdout)
        self.assertEqual(["easy"], [r["task"] for r in self.ledger()])

    def test_canaries_run_uses_at_commits_and_setup_commit_without_hooks(self):
        api = self.repo / "API"
        init_repo(api)
        (api / "v.txt").write_text("old\n")
        commit_all(api, "old commit")
        old_commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=api, capture_output=True, text=True, check=True).stdout.strip()
        (api / "v.txt").write_text("new\n")
        commit_all(api, "new commit")
        self.add_canary(
            "pinned",
            head=(
                f"at: API={old_commit}\n"
                f"setup: {sys.executable} -c \"from pathlib import Path; Path('prep.txt').write_text('ready')\"\n"
            ),
        )
        self.fake(
            "agy",
            "assert Path('API/v.txt').read_text() == 'old\\n'\n"
            "assert Path('prep.txt').read_text() == 'ready'\n"
            "import subprocess\n"
            "assert subprocess.run(['git', 'log', '-1', '--format=%s:%an:%ae'], capture_output=True, text=True).stdout.strip() == 'Canary setup:canary:canary@localhost'\n"
            "assert subprocess.run(['git', 'branch', '--show-current'], capture_output=True, text=True).stdout.strip().startswith('agy/')\n"
            + DONE + agy_usage(200),
        )

        result = self.run_tool("canaries.py", "run", "--tool", "antigravity", "pinned")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("pinned: passed on try 1, 212 tokens,", result.stdout)
        self.assertFalse((self.work / "canary-pinned-antigravity").exists())

    def test_the_shared_repo_is_the_one_that_runs_the_canary(self):
        """The newest main on GitHub may not have the canary, or the tool, that is being tried."""
        origin = self.top / "origin.git"
        subprocess.run(["git", "clone", "-q", "--bare", str(self.repo), str(origin)], check=True)
        subprocess.run(["git", "remote", "add", "origin", str(origin)], cwd=self.repo, check=True)
        for name in ("one", "two"):
            self.add_canary(name, head="setup: test -f new.txt\n")
        (self.repo / "new.txt").write_text("not on GitHub yet\n")
        commit_all(self.repo)
        self.fake("agy", DONE + agy_usage(100))

        result = self.run_tool("canaries.py", "run", "--tool", "antigravity")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(["one", "two"], [line.split(":")[0] for line in result.stdout.splitlines()])

    def test_failing_setup_reports_could_not_start_and_writes_nothing_to_ledger(self):
        self.add_canary("broken", head="setup: printf 'boom first\\nsecond line\\n' >&2; exit 3\n")

        result = self.run_tool("canaries.py", "run", "--tool", "copilot", "broken")

        self.assertEqual(1, result.returncode)
        self.assertIn("broken: could not start", result.stdout)
        self.assertIn("boom first", result.stdout)
        self.assertNotIn("second line", result.stdout)
        self.assertEqual([], self.ledger())
        self.assertFalse((self.work / "canary-broken-copilot").exists())

    def test_failing_canary_prints_stopped_and_exits_one(self):
        self.add_canary("alpha")
        self.fake("copilot", WRONG + copilot_usage(100))

        result = self.run_tool("canaries.py", "run", "--tool", "copilot", "alpha")

        self.assertEqual(1, result.returncode)
        self.assertIn("alpha: failed (checks failed)", result.stdout)
        self.assertFalse((self.work / "canary-alpha-copilot").exists())

    def test_report_empty_and_with_records(self):
        empty = self.run_tool("canaries.py", "report")
        self.assertEqual(0, empty.returncode)
        self.assertEqual("No canary runs yet.", empty.stdout.strip())

        records = [
            {"id": "1", "at": "2026-12-01T00:00:00+00:00", "kind": "canary", "tool": "antigravity", "model": "m",
             "task": "alpha", "level": 2, "tokens_in": 100, "tokens_cached": 50, "tokens_out": 20, "seconds": 10,
             "sessions": 1, "tries": 1, "passed": True, "stopped": "checks passed"},
            {"id": "2", "at": "2026-12-02T00:00:00+00:00", "kind": "canary", "tool": "antigravity", "model": "m",
             "task": "alpha", "level": 2, "tokens_in": 200, "tokens_cached": 100, "tokens_out": 30, "seconds": 12,
             "sessions": 2, "tries": 2, "passed": False, "stopped": "checks failed"},
            {"id": "3", "at": "2026-12-03T00:00:00+00:00", "kind": "scripted", "tool": "antigravity", "model": "m",
             "task": "ignored", "level": 2, "tokens_in": 999, "tokens_cached": 0, "tokens_out": 0, "seconds": 1,
             "sessions": 1, "tries": 1, "passed": True, "stopped": "checks passed"},
        ]
        (self.repo / ".usage").mkdir(exist_ok=True)
        (self.repo / ".usage" / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records))

        report = self.run_tool("canaries.py", "report").stdout
        self.assertIn("| Canary | Tool | Runs | Passed | First try | Tokens, first run | Tokens, newest run |", report)
        self.assertIn("| alpha | antigravity | 2 | 1 | 1 | 170 | 330 |", report)
        self.assertNotIn("ignored", report)


if __name__ == "__main__":
    unittest.main()
