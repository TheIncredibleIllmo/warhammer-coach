"""Tests with scripted stand-ins for the three tools: python3 -m unittest discover tools"""
import fcntl
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import tomllib
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

# Inside a commit hook git names the real repository in GIT_DIR. A test that runs git would change that one.
for name in [n for n in os.environ if n.startswith("GIT_")]:
    del os.environ[name]

TOOLS = Path(__file__).resolve().parent
TASK = "---\nedit: a.py\nread: b.py\nverify: grep -q done a.py\n---\nFinish a.py SECRET-PROMPT\n"
# Each stand-in counts its own runs, so it can behave differently in a later session.
START = "import json,os,sys,time\nfrom pathlib import Path\nc=Path(__file__+'.count');n=len(c.read_text())+1 if c.exists() else 1;c.write_text('x'*n)\nprompt=sys.argv[-1]\n"
DONE = "Path('a.py').write_text('done')\n"
WRONG = "Path('a.py').write_text('wrong %d' % n)\n"


def say(message):
    return f"print(json.dumps({message!r}), flush=True)\n"


def gemma_usage(size):
    return say({"type": "agent_event", "event": {"type": "usage", "inputTokens": size, "outputTokens": 10, "cacheReadTokens": 0}})


def agy_usage(size):
    return say({"event": "step_update", "conversation_id": "c1",
                "step_update": {"step_index": 1, "usage": {"input_tokens": size, "output_tokens": 5, "cache_read_tokens": 7}}})


def codex_usage(size):
    """Codex reports tokens when a turn ends, and counts the cached ones as input."""
    used = {"input_tokens": size + 7, "cached_input_tokens": 7, "output_tokens": 5, "reasoning_output_tokens": 0}
    return say({"type": "thread.started", "thread_id": "s1"}) + say({"type": "turn.completed", "usage": used})


class ToolTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name).resolve()
        self.repo, self.home = self.top / "repo", self.top / "home"
        self.repo.mkdir()
        self.home.mkdir()
        files = {"a.py": "start\n", "b.py": "keep\n", "c.py": "mine\n", ".gitignore": ".gemma/\n.usage/\n"}
        for name, text in files.items():
            (self.repo / name).write_text(text)
        for command in (["init", "-q"], ["add", "-A"],
                        ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "x"]):
            subprocess.run(["git", *command], cwd=self.repo, check=True)
        self.env = {**os.environ, "COACH_ROOT": str(self.repo), "COACH_HOME": str(self.home)}
        for name in ("COACH_SCRIPTED", "COACH_OWNER", "CLAUDE_CODE_SESSION_ID"):
            self.env.pop(name, None)
        for tool in ("cline", "agy", "claude", "codex"):
            self.fake(tool, "sys.exit('not expected')\n")

    def fake(self, tool, body):
        file = self.top / tool
        file.write_text(f"#!{sys.executable}\n{START}{body}")
        file.chmod(0o755)
        self.env[f"{tool.upper()}_BIN"] = str(file)

    def run_tool(self, script, *args, stdin=None):
        return subprocess.run([sys.executable, TOOLS / script, *args], capture_output=True, text=True, env=self.env, input=stdin)

    def run_task(self, *args, task=TASK):
        (self.top / "task.md").write_text(task)
        return self.run_tool("run_task.py", str(self.top / "task.md"), *args)

    def ledger(self):
        file = self.repo / ".usage/runs.jsonl"
        return [json.loads(line) for line in file.read_text().splitlines()] if file.exists() else []

    def write_runs(self, count, passed, **changes):
        base = {"at": "2026-12-29T00:00:00+00:00", "kind": "scripted", "tool": "gemma", "model": "m", "task": "t", "level": 1, "tokens_in": 100,
                "tokens_cached": 0, "tokens_out": 10, "seconds": 5, "sessions": 1, "session_ids": [], "passed": passed, "stopped": "", "escalated_to": None}
        (self.repo / ".usage").mkdir(exist_ok=True)
        with (self.repo / ".usage/runs.jsonl").open("a") as file:
            file.writelines(json.dumps({**base, "id": f"{changes}{n}", **changes}) + "\n" for n in range(count))


class RunTests(ToolTests):
    def test_a_small_task_goes_to_gemma_and_is_logged_without_its_text(self):
        self.fake("cline", DONE + gemma_usage(6000) + gemma_usage(7000))
        result = self.run_task()
        [run] = self.ledger()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(("gemma", 1, 13000, 0, 20, True), tuple(run[k] for k in ("tool", "level", "tokens_in", "tokens_cached", "tokens_out", "passed")))
        self.assertNotIn("SECRET-PROMPT", json.dumps(run))

    def qwen_answers(self):
        """A stand-in for Ollama on the gaming PC."""
        class Answer(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.end_headers()

            def log_message(self, *_):
                pass

        server = HTTPServer(("127.0.0.1", 0), Answer)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.name_qwen(f"http://127.0.0.1:{server.server_port}")
        return server

    def name_qwen(self, url):
        (self.repo / ".gemma").mkdir(exist_ok=True)
        (self.repo / ".gemma/local.json").write_text(json.dumps({"qwen": {"url": url}}))

    def test_qwen_works_with_the_address_of_the_other_computer(self):
        server = self.qwen_answers()
        self.fake("cline", "Path('.gemma/args').write_text(' '.join(sys.argv[1:-1]))\n" + DONE + gemma_usage(100))
        result = self.run_task("--tool", "qwen")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual([("qwen", 1)], [(r["tool"], r["level"]) for r in self.ledger()])
        ollama = json.loads((self.repo / ".gemma/cline-qwen/settings/providers.json").read_text())["providers"]["ollama"]
        self.assertRegex(ollama["updatedAt"], r"^[\d-]+T[\d:]+\.\d{3}Z$")
        settings = ollama["settings"]
        self.assertEqual((f"http://127.0.0.1:{server.server_port}", "qwen3.5:9b"), (settings["baseUrl"], settings["model"]))
        self.assertIn(".gemma/cline-qwen -m qwen3.5:9b", (self.repo / ".gemma/args").read_text())

    def test_a_small_task_goes_to_the_local_model_that_is_free(self):
        self.qwen_answers()
        self.fake("cline", DONE + gemma_usage(100))
        with open(self.repo / ".gemma/gemma.lane", "w") as lane:
            fcntl.flock(lane, fcntl.LOCK_EX)
            self.assertEqual(0, self.run_task().returncode)
        self.assertEqual(["qwen"], [r["tool"] for r in self.ledger()])

    def test_without_an_answer_from_the_pc_gemma_does_it(self):
        self.name_qwen("http://127.0.0.1:9")
        self.fake("cline", DONE + gemma_usage(100))
        self.assertEqual(0, self.run_task().returncode)
        self.assertEqual(["gemma"], [r["tool"] for r in self.ledger()])
        self.assertIn("Qwen does not answer", self.run_task("--tool", "qwen").stderr)

    def test_a_local_model_that_repeats_itself_is_stopped_and_starts_again(self):
        self.fake("cline", "if n==1:\n    for _ in range(6000):\n        print('{\"type\": \"agent_event\", \"event\": {\"type\": \"content_start\"}}', flush=True)\n    time.sleep(30)\n"
                  + DONE + gemma_usage(100))
        began = time.monotonic()
        result = self.run_task("--tool", "gemma")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("Session 1: repeating itself", result.stdout)
        self.assertLess(time.monotonic() - began, 20)

    def test_level_two_goes_to_whoever_is_idle(self):
        self.fake("agy", DONE + agy_usage(100))
        self.fake("codex", DONE + codex_usage(100))
        (self.repo / ".gemma").mkdir(exist_ok=True)
        with open(self.repo / ".gemma/antigravity.lane", "w") as lane:
            fcntl.flock(lane, fcntl.LOCK_SH)
            self.assertEqual(0, self.run_task("--level", "2").returncode)
        self.assertEqual(["codex"], [r["tool"] for r in self.ledger()])

    def test_results_are_kept_for_the_next_session(self):
        (self.repo / "CONTINUE.md").write_text("# Continue here\n\n## Goal\nMine.\n")
        self.fake("cline", DONE + gemma_usage(100))
        for name in [f"t{n}" for n in range(9)] + ["t8"]:
            (self.repo / "a.py").write_text("start\n")
            (self.repo / f"{name}.md").write_text(TASK)
            subprocess.run([sys.executable, TOOLS / "run_task.py", f"{name}.md"], cwd=self.repo, env=self.env, capture_output=True, check=True)
        text = (self.repo / "CONTINUE.md").read_text()
        self.assertIn("## Goal\nMine.", text)
        lines = [x for x in text.splitlines() if x.startswith("- ")]
        self.assertEqual([f"t{n}" for n in range(8, 0, -1)], [x.split()[3].rstrip(":") for x in lines])
        self.assertIn("passed, not reviewed (gemma)", lines[0])
        self.assertEqual(1, text.count("<!-- /tasks -->"))

    def test_only_a_task_that_writes_a_test_gets_the_lessons_about_tests(self):
        (self.repo / "MEMORY.md").write_text("# Lessons\n\n## Writing tests\n- Set the seed.\n\n## Tools\n- Not this.\n")
        self.fake("cline", "Path('.gemma/prompt.txt').write_text(prompt)\n" + DONE + "Path('test_a.py').write_text('done')\n" + gemma_usage(100))
        self.assertEqual(0, self.run_task().returncode)
        self.assertNotIn("Set the seed", (self.repo / ".gemma/prompt.txt").read_text())
        (self.repo / "test.md").write_text(TASK.replace("a.py", "test_a.py"))
        (self.repo / "test_a.py").unlink(missing_ok=True)
        subprocess.run([sys.executable, TOOLS / "run_task.py", "test.md"], cwd=self.repo, env=self.env, capture_output=True)
        prompt = (self.repo / ".gemma/prompt.txt").read_text()
        self.assertIn("- Set the seed.", prompt)
        self.assertNotIn("Not this", prompt)

    def test_a_full_window_starts_a_new_session_with_the_progress(self):
        self.fake("cline", "if n==1:\n    Path('a.py').write_text('half')\n    " + gemma_usage(25000) + "    time.sleep(30)\n"
                           "assert '+half' in prompt\n" + DONE)
        result = self.run_task()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(2, self.ledger()[0]["sessions"])

    def test_a_new_file_is_handed_over_too(self):
        self.fake("cline", "if n==1:\n    Path('n.py').write_text('half')\nelse:\n    assert 'half' in prompt\n    Path('n.py').write_text('done')\n")
        result = self.run_task(task=TASK.replace("a.py", "n.py"))
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_failed_checks_move_up_one_level_and_say_why(self):
        self.fake("cline", WRONG)
        self.fake("agy", "assert 'checks failed' in prompt\nassert os.environ['COACH_SCRIPTED']\n" + DONE + agy_usage(900))
        result = self.run_task()
        gemma, agy = self.ledger()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual((2, False, "level 2", "checks failed"), tuple(gemma[k] for k in ("sessions", "passed", "escalated_to", "stopped")))
        self.assertEqual((900, 7, 5, True, "gemma failed the checks"), tuple(agy[k] for k in ("tokens_in", "tokens_cached", "tokens_out", "passed", "routed")))

    def test_the_budget_stops_the_run_with_a_handoff_and_no_escalation(self):
        self.fake("agy", WRONG + agy_usage(5000) + "time.sleep(30)\n" + DONE)
        result = self.run_task("--level", "2", "--budget", "4000")
        [run] = self.ledger()
        self.assertEqual((1, "token budget", None), (result.returncode, run["stopped"], run["escalated_to"]))
        self.assertIn("token budget", (self.repo / ".gemma/task.handoff.md").read_text())

    def test_a_run_that_writes_nothing_stops_instead_of_moving_up(self):
        self.fake("agy", agy_usage(10))
        result = self.run_task("--level", "2")
        [run] = self.ledger()
        self.assertEqual((1, "nothing written", None), (result.returncode, run["stopped"], run["escalated_to"]))

    def test_an_interrupted_run_is_logged_but_not_judged(self):
        self.fake("claude", say({"type": "assistant", "session_id": "s", "message": {"id": "m", "usage": {"output_tokens": 9}}})
                  + "os.kill(os.getppid(), 15)\ntime.sleep(30)\n")
        self.run_task("--level", "3")
        [run] = self.ledger()
        self.assertEqual(("interrupted", None, 9), (run["stopped"], run["passed"], run["tokens_out"]))
        self.assertIn("not judged", self.run_tool("usage.py", "report").stdout)

    def test_after_three_tries_claude_code_takes_over(self):
        self.fake("codex", WRONG)
        self.fake("agy", WRONG)
        result = self.run_task("--tool", "codex")
        self.assertEqual([("codex", 2, "antigravity"), ("antigravity", 1, None)],
                         [(r["tool"], r["sessions"], r["escalated_to"]) for r in self.ledger()])
        self.assertIn("Claude Code takes it over", result.stderr)

    def test_the_last_level_gives_up(self):
        self.fake("claude", WRONG)
        result = self.run_task("--level", "3")
        self.assertEqual((1, None), (result.returncode, self.ledger()[0]["escalated_to"]))

    def test_other_files_are_put_back(self):
        (self.repo / "c.py").write_text("my unsaved work\n")
        self.fake("cline", "for f in ('b.py','c.py','new.py'): Path(f).write_text('broken')\n" + DONE)
        result = self.run_task()
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("keep\n", (self.repo / "b.py").read_text())
        self.assertEqual("my unsaved work\n", (self.repo / "c.py").read_text())
        self.assertEqual("broken", (self.repo / ".gemma/strays/b.py").read_text())

    def test_a_new_file_is_named_but_never_removed(self):
        self.fake("cline", "Path('notes.md').write_text('the owner put this here')\n" + DONE)
        result = self.run_task()
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("the owner put this here", (self.repo / "notes.md").read_text())
        self.assertIn("left in place: notes.md", result.stdout)
        self.assertNotIn("undid", result.stdout)

    def test_an_existing_file_committed_during_the_session_is_left_alone(self):
        (self.repo / "b.py").write_text("my unsaved work")
        self.fake("cline", "import subprocess\nPath('b.py').write_text('newer work')\n"
                           "subprocess.run(['git', 'add', 'b.py'], check=True)\n"
                           "subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@example.com', 'commit', '-qm', 'other'], check=True)\n" + DONE)
        result = self.run_task()

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual("newer work", (self.repo / "b.py").read_text())
        self.assertNotIn("undid", result.stdout)

    def test_a_new_file_committed_during_the_session_is_left_alone(self):
        (self.repo / "new.py").write_text("my unsaved work")
        self.fake("cline", "import subprocess\nPath('new.py').write_text('newer work')\n"
                           "subprocess.run(['git', 'add', 'new.py'], check=True)\n"
                           "subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@example.com', 'commit', '-qm', 'other'], check=True)\n" + DONE)
        result = self.run_task()

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual("newer work", (self.repo / "new.py").read_text())
        self.assertNotIn("undid", result.stdout)

    def test_unsaved_work_discarded_without_a_commit_is_put_back(self):
        (self.repo / "b.py").write_text("my unsaved work")
        self.fake("cline", "import subprocess\nsubprocess.run(['git', 'checkout', '--', 'b.py'], check=True)\n" + DONE)
        result = self.run_task()

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual("my unsaved work", (self.repo / "b.py").read_text())

    def test_a_renamed_file_gets_its_old_name_back(self):
        self.fake("cline", "import subprocess\nsubprocess.run(['git', 'mv', 'b.py', 'moved.py'])\n" + gemma_usage(100) + DONE)
        result = self.run_task()

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual("keep\n", (self.repo / "b.py").read_text())
        self.assertFalse((self.repo / "moved.py").exists())

    def test_renaming_a_file_with_unsaved_work_leaves_nothing_staged(self):
        (self.repo / "b.py").write_text("my unsaved work")
        self.fake("cline", "import subprocess\nsubprocess.run(['git', 'mv', 'b.py', 'moved.py'])\n" + gemma_usage(100) + DONE)
        self.run_task()

        staged = subprocess.run(["git", "diff", "--cached", "--name-only"], cwd=self.repo, capture_output=True, text=True).stdout
        self.assertEqual("", staged)
        self.assertEqual("my unsaved work", (self.repo / "b.py").read_text())
        self.assertFalse((self.repo / "moved.py").exists())

    def test_broken_notes_about_finished_work_stop_nothing(self):
        file = self.repo / ".gemma/released.json"
        file.parent.mkdir(exist_ok=True)
        for broken in ('{"b.py": {}}', '{"b.py": {"owner": "x", "at": "soon"}}', '{"b.py": 1}', "[]", "{"):
            with self.subTest(broken):
                (self.repo / "a.py").write_text("start\n")
                file.write_text(broken)
                self.fake("cline", gemma_usage(100) + DONE)
                result = self.run_task()
                self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_stopping_a_session_also_stops_what_it_started(self):
        # Cline is a small wrapper: the real program is its child, and it holds the output open.
        self.fake("cline", "import subprocess\n" + DONE +
                  "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])\n"
                  "Path('.gemma/child').write_text(str(child.pid))\n" + gemma_usage(25_000) + "child.wait()\n")
        started = time.monotonic()
        result = self.run_task()

        self.assertLess(time.monotonic() - started, 15)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        with self.assertRaises(ProcessLookupError):
            os.kill(int((self.repo / ".gemma/child").read_text()), 0)

    def test_other_files_are_put_back_in_every_repo(self):
        part = self.repo / "API"
        part.mkdir()
        for name in ("a.py", "b.py"):
            (part / name).write_text("start\n")
        for command in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "x"]):
            subprocess.run(["git", *command], cwd=part, check=True)
        self.fake("cline", "Path('API/a.py').write_text('done')\nPath('API/b.py').write_text('broken')\n" + gemma_usage(100))
        result = self.run_task(task=TASK.replace("a.py", "API/a.py"))

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(("done", "start\n"), ((part / "a.py").read_text(), (part / "b.py").read_text()))

    def claims(self):
        file = self.repo / ".gemma/claims.json"
        return json.loads(file.read_text()) if file.exists() else {}

    def claim(self, name, owner):
        file = self.repo / ".gemma/claims.json"
        file.parent.mkdir(exist_ok=True)
        file.write_text(json.dumps({name: {"owner": owner, "at": time.time(), "sum": None}}))

    def test_a_task_does_not_start_on_files_in_use(self):
        self.claim("a.py", "antigravity:other")
        result = self.run_task()

        self.assertIn("a.py is being changed by antigravity:other", result.stderr)
        self.assertEqual("start\n", (self.repo / "a.py").read_text())
        self.assertEqual([], self.ledger())

    def test_the_session_that_starts_a_task_hands_its_files_over(self):
        self.claim("a.py", "claude:me")
        self.env["CLAUDE_CODE_SESSION_ID"] = "me"
        self.fake("cline", gemma_usage(100) + DONE)

        self.assertEqual(0, self.run_task().returncode)

    def test_a_task_holds_its_files_only_while_it_runs(self):
        self.fake("cline", "Path('seen.json').write_text(Path('.gemma/claims.json').read_text())\n"
                           "assert os.environ['COACH_OWNER'].startswith('task:task:')\n" + gemma_usage(100) + DONE)
        self.run_task()

        self.assertIn('"a.py"', (self.repo / "seen.json").read_text())
        self.assertEqual({}, self.claims())

    def test_another_agents_work_is_never_undone(self):
        other = {"c.py": {"owner": "antigravity:other", "at": time.time(), "sum": None}}
        self.fake("cline", f"s=Path('.gemma/claims.json');s.write_text(json.dumps({{**json.loads(s.read_text()), **{other!r}}}))\n"
                           "Path('c.py').write_text('theirs')\nPath('b.py').write_text('stray')\n" + gemma_usage(100) + DONE)
        self.run_task()

        self.assertEqual("theirs", (self.repo / "c.py").read_text())
        self.assertEqual("keep\n", (self.repo / "b.py").read_text())

    def test_work_another_agent_finished_during_the_run_is_not_undone(self):
        tools = str(Path(__file__).resolve().parent)
        self.fake("cline", f"import sys\nsys.path.insert(0, {tools!r})\nimport claims\n"
                           "claims.take('antigravity:other', ['c.py', 'new.py'])\n"
                           "for f in ('c.py', 'new.py'): Path(f).write_text('theirs')\n"
                           "claims.release('antigravity:other')\nPath('b.py').write_text('stray')\n" + gemma_usage(100) + DONE)
        self.run_task()

        self.assertEqual(("theirs", "theirs"), ((self.repo / "c.py").read_text(), (self.repo / "new.py").read_text()))
        self.assertEqual("keep\n", (self.repo / "b.py").read_text())

    def test_tasks_in_one_repo_wait_and_in_two_repos_run_side_by_side(self):
        subprocess.run(["git", "init", "-q", str(self.repo / "UI")], check=True)
        lanes = self.repo / ".gemma"
        lanes.mkdir(exist_ok=True)
        with open(lanes / "UI.lane", "w") as busy:
            fcntl.flock(busy, fcntl.LOCK_EX)
            self.fake("cline", gemma_usage(100) + DONE)
            self.assertEqual(0, self.run_task().returncode)  # the shared repo does not wait for UI
            self.fake("cline", gemma_usage(100) + "Path('UI/a.py').write_text('done')\n")

            (self.top / "ui.md").write_text(TASK.replace("a.py", "UI/a.py"))
            waiting = subprocess.Popen([sys.executable, TOOLS / "run_task.py", str(self.top / "ui.md")],
                                       stdout=subprocess.PIPE, text=True, env=self.env)
            self.assertEqual("Free: shared\n", self.run_tool("run_tasks.py").stdout)
            self.assertIn("level 1", waiting.stdout.readline())
            self.assertIn("Waiting: another task is at work in UI", waiting.stdout.readline())
        waiting.communicate(timeout=30)
        self.assertEqual(2, len(self.ledger()))

    def test_only_one_gemma_runs_at_a_time_and_frees_its_lane_before_escalating(self):
        lanes = self.repo / ".gemma"
        lanes.mkdir(exist_ok=True)
        with open(lanes / "gemma.lane", "w") as busy:
            fcntl.flock(busy, fcntl.LOCK_EX)
            self.fake("codex", DONE + codex_usage(100))
            self.assertEqual(0, self.run_task("--level", "2", "--tool", "codex").returncode)  # level 2 does not wait for Gemma

            (self.repo / "a.py").write_text("start\n")
            self.fake("cline", WRONG)
            self.fake("agy", "import fcntl\nwith open('.gemma/gemma.lane', 'a') as f:\n    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)\n" + DONE + agy_usage(100))
            waiting = subprocess.Popen([sys.executable, TOOLS / "run_task.py", str(self.top / "task.md")],
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=self.env)
            self.assertEqual("Free: shared\n", self.run_tool("run_tasks.py").stdout)
            output = [waiting.stdout.readline() for _ in range(4)]
            self.assertIn("Waiting: another task is at work in Gemma.", "".join(output))
        out, err = waiting.communicate(timeout=30)
        self.assertEqual(0, waiting.returncode, out + err)
        self.assertEqual(["codex", "gemma", "antigravity"], [r["tool"] for r in self.ledger()])

    def test_a_failed_task_only_stops_the_lane_of_its_own_repo(self):
        subprocess.run(["git", "init", "-q", str(self.repo / "UI")], check=True)
        self.fake("cline", gemma_usage(100) + "name = 'UI/a.py' if 'UI/a.py' in prompt else 'a.py'\nPath(name).write_text('done' if name[0] == 'U' else 'wrong %d' % n)\n")
        self.fake("agy", "Path('a.py').write_text('still wrong')\n")
        files = []
        for name, edit in (("one", "a.py"), ("two", "b.py"), ("ui", "UI/a.py")):
            files.append(self.top / f"{name}.md")
            files[-1].write_text(TASK.replace("a.py", edit))
        result = self.run_tool("run_tasks.py", *map(str, files))

        self.assertEqual(1, result.returncode)
        self.assertIn("one: failed\ntwo: not started, one failed\nui: passed", result.stdout)

    def test_lanes_keep_task_order_when_a_task_joins_two_repos(self):
        for repo in ("API", "UI"):
            subprocess.run(["git", "init", "-q", str(self.repo / repo)], check=True)
        tasks = {
            "api1": "API/a.py",
            "api2": "API/b.py",
            "ui1": "UI/a.py",
            "ui2": "UI/b.py",
            "both": "API/c.py, UI/c.py",
            "shared": "a.py",
        }
        paths = {}
        for name, edit in tasks.items():
            path = self.top / f"{name}.md"
            path.write_text(TASK.replace("a.py", edit))
            paths[name] = path
        script = (
            f"import json, sys; from pathlib import Path; sys.path.insert(0, {str(TOOLS)!r}); import run_tasks; "
            "print(json.dumps([[p.stem for p in lane] for lane in run_tasks.lanes([Path(a) for a in sys.argv[1:]])]))"
        )
        cases = (
            (["api1", "ui1", "api2", "both"], [["api1", "ui1", "api2", "both"]]),
            (["ui1", "api1", "ui2", "both"], [["ui1", "api1", "ui2", "both"]]),
            (["api1", "shared", "ui1", "api2", "both"], [["shared"], ["api1", "ui1", "api2", "both"]]),
        )
        for order, expected in cases:
            with self.subTest(order):
                result = subprocess.run([sys.executable, "-c", script, *(str(paths[name]) for name in order)],
                                        capture_output=True, text=True, env=self.env, check=True)
                self.assertEqual(sorted(expected), sorted(json.loads(result.stdout)))

    def test_a_change_in_another_repo_is_not_undone(self):
        subprocess.run(["git", "init", "-q", str(self.repo / "UI")], check=True)
        self.fake("cline", "Path('UI/new.ts').write_text('theirs')\nPath('b.py').write_text('stray')\n" + gemma_usage(100) + DONE)
        self.run_task()

        self.assertEqual("theirs", (self.repo / "UI/new.ts").read_text())
        self.assertEqual("keep\n", (self.repo / "b.py").read_text())

    def test_work_finished_before_the_run_does_not_protect_a_stray(self):
        file = self.repo / ".gemma/released.json"
        file.parent.mkdir(exist_ok=True)
        file.write_text(json.dumps({"c.py": {"owner": "antigravity:other", "at": time.time() - 60}}))
        before = (self.repo / "c.py").read_text()
        self.fake("cline", "Path('c.py').write_text('stray')\n" + gemma_usage(100) + DONE)
        self.run_task()

        self.assertEqual(before, (self.repo / "c.py").read_text())

    def test_codex_works_from_the_same_task_and_is_logged(self):
        self.fake("codex", "assert 'SECRET-PROMPT' in prompt and os.environ['COACH_SCRIPTED']\n" + DONE + codex_usage(900))
        result = self.run_task("--tool", "codex")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        run = self.ledger()[0]
        self.assertEqual(("codex", "gpt-6.2-sol", 2, 900, 7, 5, ["s1"], True),
                         tuple(run[k] for k in ("tool", "model", "level", "tokens_in", "tokens_cached", "tokens_out", "session_ids", "passed")))

    def test_codex_runs_sandboxed_with_our_guard_and_without_personal_settings(self):
        self.fake("codex", "Path('argv.json').write_text(json.dumps(sys.argv[1:]))\n" + DONE + codex_usage(1))
        self.run_task("--tool", "codex")
        argv = json.loads((self.repo / "argv.json").read_text())

        self.assertEqual("exec", argv[0])
        self.assertIn("SECRET-PROMPT", argv[-1])
        self.assertNotIn("-p", argv)  # for Codex that names a profile
        for flag in ("--json", "--ignore-user-config", "--dangerously-bypass-hook-trust"):
            self.assertIn(flag, argv)
        self.assertNotIn("--trust", argv)
        off = {argv[i + 1] for i, a in enumerate(argv) if a == "--disable"}
        # Without this the account's connectors stay, and our guard does not watch them.
        self.assertLessEqual({"apps", "plugins", "browser_use", "computer_use"}, off)
        self.assertIn("--no-subagents", argv)  # one task, one agent, one token count
        self.assertEqual("disabled", argv[argv.index("--web-search") + 1])
        self.assertNotIn("instead of shell commands", argv[-1])  # Codex reads files only through its shell
        self.assertIn("apply_patch", argv[-1])
        self.assertNotIn("--dangerously-bypass-approvals-and-sandbox", argv)
        self.assertEqual("workspace-write", argv[argv.index("--sandbox") + 1])
        self.assertEqual("gpt-6.2-sol", argv[argv.index("--model") + 1])
        settings = tomllib.loads("\n".join(argv[i + 1] for i, a in enumerate(argv) if a == "-c"))
        self.assertEqual("medium", settings["model_reasoning_effort"])
        for event, kind in (("PreToolUse", "pre"), ("PostToolUse", "post")):
            command = settings["hooks"][event][0]["hooks"][0]["command"]
            self.assertIn(str(self.repo / ".agents/hooks/agent_hook.py"), command)
            self.assertTrue(command.endswith(f" codex {kind}"), command)

    def test_a_warning_from_codex_is_not_a_used_up_quota(self):
        warning = {"type": "item.completed", "item": {"type": "error", "message": "usage limit", "severity": "warning"}}
        self.fake("codex", say(warning) + DONE + codex_usage(1))
        result = self.run_task("--tool", "codex")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertFalse((self.repo / ".gemma/off.json").exists())

    def test_codex_tokens_of_every_turn_are_added_and_a_broken_count_is_left_out(self):
        turn = lambda used: say({"type": "turn.completed", "usage": used})
        self.fake("codex", DONE + codex_usage(10) + codex_usage(20) + turn(None) + turn({"input_tokens": "9"}))
        result = self.run_task("--tool", "codex")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        run = self.ledger()[-1]
        self.assertEqual((30, 14, 10), (run["tokens_in"], run["tokens_cached"], run["tokens_out"]))

    def test_codex_quota_used_up_turns_it_off_and_hands_over_with_all_tries(self):
        error = {"type": "turn.failed", "error": {"message": "You've hit your usage limit. SECRET-QUOTA-MSG"}}
        self.fake("codex", say(error) + "sys.exit(1)\n")
        self.fake("agy", f"if n < 3:\n    {WRONG}else:\n    {DONE}" + agy_usage(100))
        result = self.run_task("--tool", "codex")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        codex, agy = self.ledger()
        self.assertEqual(("codex", "quota used up", None, 0, "antigravity"),
                         (codex["tool"], codex["stopped"], codex["passed"], codex["tries"], codex["escalated_to"]))
        self.assertEqual(("antigravity", 3, True), (agy["tool"], agy["sessions"], agy["passed"]))
        self.assertIn("codex is off: its quota is used up. Next try after ", result.stdout)
        self.assertIn("antigravity takes over.", result.stdout)
        off_file = self.repo / ".gemma/off.json"
        off_data = json.loads(off_file.read_text())
        self.assertEqual(["codex"], list(off_data.keys()))
        self.assertNotIn("SECRET-QUOTA-MSG", result.stdout + result.stderr + json.dumps(self.ledger()) + off_file.read_text())

    def test_a_tool_that_is_off_is_skipped_even_when_asked_for_and_retried_after_24_hours(self):
        from datetime import datetime, timedelta, timezone
        off_file = self.repo / ".gemma/off.json"
        off_file.parent.mkdir(exist_ok=True)
        future = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(timespec="seconds")
        off_file.write_text(json.dumps({"codex": future}))
        self.fake("agy", DONE + agy_usage(100))
        result = self.run_task("--tool", "codex")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(["antigravity"], [r["tool"] for r in self.ledger()])
        self.assertIn("codex is off: its quota is used up. Next try after ", result.stdout)
        self.assertIn("antigravity takes over.", result.stdout)

        past = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat(timespec="seconds")
        off_file.write_text(json.dumps({"codex": past}))
        (self.repo / "a.py").write_text("start\n")
        self.fake("codex", DONE + codex_usage(100))
        result = self.run_task("--tool", "codex")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual("codex", self.ledger()[-1]["tool"])

    def test_a_tool_that_is_off_without_another_tool_stops_for_claude_code(self):
        from datetime import datetime, timedelta, timezone
        off_file = self.repo / ".gemma/off.json"
        off_file.parent.mkdir(exist_ok=True)
        future = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(timespec="seconds")
        off_file.write_text(json.dumps({"codex": future, "antigravity": future}))
        result = self.run_task("--tool", "codex")

        self.assertEqual(1, result.returncode)
        self.assertIn("codex is off: its quota is used up. Next try after ", result.stdout)
        self.assertIn("Claude Code takes over.", result.stdout)
        self.assertIn("Claude Code takes it over", result.stderr)

    def test_no_sonnet_when_quota_is_used_up(self):
        from datetime import datetime, timedelta, timezone
        off_file = self.repo / ".gemma/off.json"
        off_file.parent.mkdir(exist_ok=True)
        future = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(timespec="seconds")
        off_file.write_text(json.dumps({"codex": future, "antigravity": future}))
        result = self.run_task("--level", "2")

        self.assertEqual(1, result.returncode)
        self.assertIn("Claude Code takes over.", result.stdout)
        self.assertEqual([], self.ledger())
        self.assertFalse((self.top / "claude.count").exists())

    def test_sonnet_runs_when_neither_level_two_tool_is_installed(self):
        self.env["AGY_BIN"] = str(self.top / "no-agy")
        self.env["CODEX_BIN"] = str(self.top / "no-codex")
        self.fake("claude", DONE + say({"type": "assistant", "session_id": "s", "message": {"id": "m", "usage": {"output_tokens": 5}}}))
        result = self.run_task("--level", "2")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        [run] = self.ledger()
        self.assertEqual(("claude", "sonnet", 2, True), (run["tool"], run["model"], run["level"], run["passed"]))

    def test_a_broken_off_file_stops_nothing(self):
        off_file = self.repo / ".gemma/off.json"
        off_file.parent.mkdir(exist_ok=True)
        for broken in ("{", "[]", '{"codex": 123}', '{"codex": "soon"}', '{"codex": {}}'):
            with self.subTest(broken):
                (self.repo / "a.py").write_text("start\n")
                off_file.write_text(broken)
                self.fake("codex", DONE + codex_usage(100))
                result = self.run_task("--tool", "codex")
                self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_a_session_that_did_not_start_hands_over_with_all_tries(self):
        self.fake("codex", "")
        self.fake("agy", f"if n < 3:\n    {WRONG}else:\n    {DONE}" + agy_usage(100))
        result = self.run_task("--tool", "codex")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        codex, agy = self.ledger()
        self.assertEqual(("codex", "did not start", None, 0, 1, "antigravity"),
                         (codex["tool"], codex["stopped"], codex["passed"], codex["tries"], codex["sessions"], codex["escalated_to"]))
        self.assertEqual(("antigravity", 3, True), (agy["tool"], agy["sessions"], agy["passed"]))
        self.assertIn("codex did not start. antigravity takes over.", result.stdout)

    def test_quota_used_up_does_not_count_against_the_tool_in_the_ledger(self):
        error = {"type": "error", "message": "You've hit your usage limit."}
        self.fake("codex", say(error) + "sys.exit(1)\n")
        self.fake("agy", DONE + agy_usage(100))
        self.run_task("--tool", "codex")

        report = self.run_tool("usage.py", "report").stdout
        self.assertIn("| codex |", report)
        self.assertIn("not judged", report)

    def test_level_two_first_tries_the_tool_it_knows_least_about(self):
        self.write_runs(1, True, tool="antigravity", level=2)
        self.fake("codex", DONE + codex_usage(900))
        self.run_task("--level", "2")

        self.assertEqual("codex", self.ledger()[-1]["tool"])

    def test_level_two_learns_who_is_best_for_each_role(self):
        for role, cheap in (("tester", "codex"), ("implementer", "antigravity")):
            self.role(role)
            for tool in ("codex", "antigravity"):
                self.write_runs(10, True, tool=tool, level=2, role=role, tokens_in=100 if tool == cheap else 500)
        for role, tool, body in (("tester", "codex", codex_usage(9)), ("implementer", "antigravity", agy_usage(9))):
            (self.repo / "a.py").write_text("start\n")
            self.fake("codex" if tool == "codex" else "agy", f"Path('a.py').write_text('done {role}')\n" + body)
            self.run_task("--level", "2", task=TASK.replace("edit:", f"role: {role}\nedit:", 1))

            self.assertEqual((role, tool), (self.ledger()[-1]["role"], self.ledger()[-1]["tool"]))

    def test_headers_can_be_read_by_every_tool(self):
        """A colon and a space inside a value breaks YAML, and then Copilot leaves the whole skill out."""
        files = [*(TOOLS.parent / ".agents/skills").glob("*/SKILL.md"), *(TOOLS.parent / ".agents/roles").glob("*.md")]
        self.assertGreater(len(files), 10)
        for file in files:
            for line in file.read_text().split("---\n")[1].splitlines():
                value = line.partition(": ")[2]
                self.assertTrue(value.startswith('"') or ": " not in value, f"{file.name}: {line}")

    def role(self, name, head="", body="You test."):
        file = self.repo / f".agents/roles/{name}.md"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(f"---\nname: {name}\ndescription: x\nmodel: sonnet\n{head}---\n{body}\n")

    def test_a_role_leads_the_prompt_and_is_logged(self):
        self.role("tester", body="You are the tester.\n\n- Break it.")
        self.fake("cline", "Path('.gemma/prompt.txt').write_text(' '.join(sys.argv[1:]))\nPath('a.py').write_text('done')\n" + gemma_usage(100) + DONE)
        result = self.run_task(task=TASK.replace("edit:", "role: tester\nedit:", 1))

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        prompt = (self.repo / ".gemma/prompt.txt").read_text()
        self.assertIn("You are the tester.\n\n- Break it.\n", prompt)
        self.assertNotIn("description: x", prompt)
        self.assertEqual("tester", self.ledger()[0]["role"])

    def test_a_role_can_set_the_level_and_the_task_can_override_it(self):
        self.role("implementer", head="level: 2\n")
        task = TASK.replace("edit:", "role: implementer\nedit:", 1)

        self.assertIn("level 2, set by the role implementer", self.run_task("--check-only", task=task).stdout)
        self.assertIn("level 1, set in the task", self.run_task("--check-only", task=task.replace("edit:", "level: 1\nedit:", 1)).stdout)

    def test_an_unknown_role_and_one_that_only_reads_do_not_start(self):
        self.role("tester")
        self.role("reviewer", head="tools: Read, Grep, Glob, Bash\n")

        unknown = self.run_task("--check-only", task=TASK.replace("edit:", "role: painter\nedit:", 1))
        self.assertIn("There is no role painter. Known: reviewer, tester", unknown.stderr)
        self.assertNotEqual(0, unknown.returncode)
        reads = self.run_task("--check-only", task=TASK.replace("edit:", "role: reviewer\nedit:", 1))
        self.assertIn("reviewer may not edit files", reads.stderr)

    def test_the_report_compares_tools_with_and_without_a_cache(self):
        self.write_runs(2, True)
        file = self.repo / ".usage/runs.jsonl"
        first, second = [json.loads(line) for line in file.read_text().splitlines()]
        first.update(tokens_cached=390, seconds=4)
        second.update(passed=None, stopped="check was wrong", tokens_in=5000, seconds=1)
        file.write_text("".join(json.dumps(line) + "\n" for line in (first, second)))

        out = self.run_tool("usage.py", "report").stdout
        self.assertIn("| Tokens per passed task | With cached | In | Cached | Out | Out per second |", out)
        self.assertIn("| gemma | m | 2 | 100% | 110 | 500 | 5,100 | 390 | 20 | 4.0 |", out)

    def test_the_report_shows_who_is_good_at_what(self):
        self.write_runs(2, True)
        file = self.repo / ".usage/runs.jsonl"
        lines = [json.loads(line) for line in file.read_text().splitlines()]
        lines[0]["role"] = "tester"
        file.write_text("".join(json.dumps(line) + "\n" for line in lines))

        out = self.run_tool("usage.py", "report").stdout
        self.assertIn("## Roles", out)
        self.assertIn("| tester | gemma | 1 | 100% | 110 | 5s |", out)
        self.assertIn("| none | gemma | 1 | 100% | 110 | 5s |", out)

    def test_routing_by_size(self):
        self.assertIn("level 1", self.run_task("--check-only").stdout)
        self.assertIn("level 2, edits more than one file", self.run_task("--check-only", task=TASK.replace("edit: a.py", "edit: a.py, b.py")).stdout)
        self.assertIn("level 3, set in the task", self.run_task("--check-only", task=TASK.replace("read:", "level: 3\nread:")).stdout)
        (self.repo / "b.py").write_text("x" * 50_000)
        self.assertIn("level 2, needs about", self.run_task("--check-only").stdout)

    def test_routing_learns_only_from_enough_runs(self):
        for runs, level in ((9, "level 1"), (10, "level 2, gemma passes only 0%")):
            self.write_runs(runs, passed=False)
            self.assertIn(level, self.run_task("--check-only").stdout)

    def test_a_check_that_passes_before_work_does_not_start(self):
        (self.repo / "a.py").write_text("done\n")
        result = self.run_task()

        self.assertEqual(2, result.returncode)
        self.assertIn("Not started. The check passes before any work is done, so it proves nothing.", result.stderr)
        self.assertEqual([], self.ledger())
        self.assertFalse((self.top / "cline.count").exists())

    def test_a_check_that_cannot_run_does_not_start(self):
        script = self.repo / "noexec.sh"
        script.write_text("#!/bin/sh\necho hi\n")
        script.chmod(0o644)
        for verify, needle in (
            ("nonexistent-check-cmd-xyz", "nonexistent-check-cmd-xyz"),
            ("./noexec.sh", "noexec.sh"),
            ("if then", "syntax error"),
        ):
            with self.subTest(verify):
                result = self.run_task(task=TASK.replace("grep -q done a.py", verify))
                self.assertEqual(2, result.returncode)
                self.assertIn("Not started.", result.stderr)
                self.assertIn(needle, result.stderr.lower())
        self.assertEqual([], self.ledger())

    def test_a_failing_first_check_prints_its_first_line_and_starts(self):
        self.fake("cline", DONE + gemma_usage(100))
        long_line = "fail-" + "x" * 200
        verify = f"grep -q done a.py || {{ printf '%s\\nsecond line\\n' {long_line}; exit 1; }}"
        result = self.run_task(task=TASK.replace("grep -q done a.py", verify))

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        prefix = "The check fails now, as it should: "
        lines = [line for line in result.stdout.splitlines() if line.startswith(prefix)]
        self.assertEqual(1, len(lines))
        shown = lines[0][len(prefix):]
        self.assertEqual(160, len(shown))
        self.assertNotIn("second line", shown)
        self.assertEqual(1, len(self.ledger()))

    def test_no_first_check_skips_the_check_on_untouched_files(self):
        (self.repo / "a.py").write_text("done\n")
        self.fake("cline", "Path('a.py').write_text('done again')\n" + gemma_usage(100))
        result = self.run_task("--no-first-check")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertNotIn("The check fails now", result.stdout)
        self.assertEqual(1, len(self.ledger()))

    def test_a_bad_branch_with_origin_stops_before_starting(self):
        origin = self.top / "origin.git"
        subprocess.run(["git", "init", "--bare", "-b", "main", str(origin)], check=True, capture_output=True)
        subprocess.run(["git", "branch", "-M", "main"], cwd=self.repo, check=True)
        subprocess.run(["git", "remote", "add", "origin", str(origin)], cwd=self.repo, check=True)
        subprocess.run(["git", "push", "-u", "origin", "main"], cwd=self.repo, check=True, capture_output=True)

        result = self.run_task()

        self.assertEqual(2, result.returncode)
        self.assertIn("Not started.", result.stderr)
        self.assertIn("main", result.stderr)
        self.assertEqual([], self.ledger())
        self.assertFalse((self.top / "cline.count").exists())

    def test_unfinished_work_without_origin_stops_before_starting(self):
        (self.repo / ".git" / "CHERRY_PICK_HEAD").write_text("abc\n")
        result = self.run_task()

        self.assertEqual(2, result.returncode)
        self.assertIn("Not started.", result.stderr)
        self.assertIn("cherry-pick", result.stderr.lower())
        self.assertEqual([], self.ledger())
        self.assertFalse((self.top / "cline.count").exists())

    def test_a_changed_test_file_that_fails_in_its_third_run_fails_with_reason(self):
        counter = self.top / "runs.count"
        verify = (
            f"{sys.executable} -c \"from pathlib import Path; import sys; "
            f"sys.exit('missing') if Path('test_a.py').read_text() != 'done' else None; "
            f"c = Path({str(counter)!r}); n = len(c.read_text()) + 1 if c.exists() else 1; c.write_text('x' * n); "
            f"sys.exit('dice rolled 1') if n == 3 else None\""
        )
        task = TASK.replace("a.py", "test_a.py").replace("grep -q done test_a.py", verify)
        self.fake(
            "cline",
            f"if n == 2:\n"
            f"    assert 'Passed at first, then failed in run 3 of 5: the test depends on chance or on time.' in prompt\n"
            f"    assert 'dice rolled 1' in prompt\n"
            f"    assert len(Path({str(counter)!r}).read_text()) == 3\n"
            f"Path('test_a.py').write_text('done')\n" + gemma_usage(100),
        )
        result = self.run_task(task=task)

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(2, self.ledger()[0]["sessions"])
        self.assertEqual(8, len(counter.read_text()))
        self.assertIn("The new tests passed 5 times.", result.stdout)

    def test_a_task_without_a_test_file_runs_verify_once(self):
        counter = self.top / "runs.count"
        verify = (
            f"{sys.executable} -c \"from pathlib import Path; import sys; "
            f"sys.exit('missing') if Path('a.py').read_text() != 'done' else None; "
            f"c = Path({str(counter)!r}); c.write_text((c.read_text() if c.exists() else '') + 'x')\""
        )
        self.fake("cline", DONE + gemma_usage(100))
        result = self.run_task(task=TASK.replace("grep -q done a.py", verify))

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual("x", counter.read_text())
        self.assertNotIn("The new tests passed 5 times.", result.stdout)

    def test_repeat_runs_instead_of_verify_when_a_test_file_changes(self):
        counter = self.top / "runs.count"
        verify = (
            f"{sys.executable} -c \"from pathlib import Path; import sys; "
            f"sys.exit('missing') if Path('test_a.py').read_text() != 'done' else None; "
            f"c = Path({str(counter)!r}); c.write_text((c.read_text() if c.exists() else '') + 'v')\""
        )
        repeat = (
            f"{sys.executable} -c \"from pathlib import Path; "
            f"c = Path({str(counter)!r}); c.write_text((c.read_text() if c.exists() else '') + 'r')\""
        )
        task = TASK.replace("a.py", "test_a.py").replace(
            "grep -q done test_a.py", f"{verify}\nrepeat: {repeat}"
        )
        self.fake("cline", "Path('test_a.py').write_text('done')\n" + gemma_usage(100))
        result = self.run_task(task=task)

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual("vrrrr", counter.read_text())
        self.assertIn("The new tests passed 5 times.", result.stdout)

    def test_a_copy_shares_the_ledger_the_quota_list_and_the_gemma_lane(self):
        copy = self.top / "copy"
        subprocess.run(["git", "worktree", "add", "-q", "-b", "agy/copy", str(copy)], cwd=self.repo, check=True,
                       env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")})  # a commit hook sets them
        self.env["COACH_ROOT"] = str(copy)
        self.fake("cline", "import fcntl\ntry:\n    fcntl.flock(open(%r, 'w'), fcntl.LOCK_EX | fcntl.LOCK_NB)\n    sys.exit('the lane is free')\n"
                           "except BlockingIOError:\n    pass\n" % str(self.repo / ".gemma/gemma.lane") + DONE + gemma_usage(100))
        result = self.run_task()

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertEqual(["gemma"], [r["tool"] for r in self.ledger()])
        self.assertFalse((copy / ".usage").exists())
        self.assertEqual("start\n", (self.repo / "a.py").read_text())
        self.fake("codex", codex_usage(0))
        off = {"codex": "2099-01-01T00:00:00+00:00"}
        (self.repo / ".gemma/off.json").write_text(json.dumps(off))
        (copy / "a.py").write_text("start\n")
        self.assertIn("quota", (r := self.run_task("--tool", "codex")).stdout + r.stderr)

    def test_which_files_hold_tests(self):
        code = "import run_task, sys; print([run_task.is_test_file(p) for p in sys.argv[1:]])"
        for expected, names in ((True, ("tools/test_a.py", "a.test.ts", "a.test.tsx", "UI/src/A.stories.tsx", "a.spec.ts", "ATests.cs")),
                                (False, ("a.py", "A.tsx", "contest.py", "Tests.md"))):
            out = subprocess.run([sys.executable, "-c", code, *names], cwd=TOOLS, capture_output=True, text=True, env=self.env)
            self.assertEqual(f"{[expected] * len(names)}\n", out.stdout, out.stderr)

    def test_an_empty_repeat_stops_before_starting(self):
        task = TASK.replace("verify: grep -q done a.py", "verify: grep -q done a.py\nrepeat:")
        result = self.run_task(task=task)

        self.assertNotEqual(0, result.returncode)
        self.assertIn("repeat", result.stderr.lower())
        self.assertEqual([], self.ledger())
        self.assertFalse((self.top / "cline.count").exists())


class UsageTests(ToolTests):
    def claude_session(self, name, output=50):
        folder = self.home / ".claude/projects" / re.sub(r"[^A-Za-z0-9]", "-", str(self.repo))
        folder.mkdir(parents=True, exist_ok=True)
        def line(out):
            return json.dumps({"timestamp": f"2026-12-29T10:00:{out:02}Z", "message": {
                "id": "m1", "model": "opus", "content": "SECRET-PROMPT",
                "usage": {"input_tokens": 1, "cache_creation_input_tokens": 9, "cache_read_input_tokens": 100, "output_tokens": out}}})
        file = folder / f"{name}.jsonl"
        file.write_text(line(2) + "\n" + line(output) + "\n{half a line")
        return file

    def test_a_session_is_counted_once_per_message(self):
        file = self.claude_session("s1")
        event = json.dumps({"session_id": "s1", "transcript_path": str(file)})
        self.assertEqual("{}", self.run_tool("usage.py", "session", "claude", stdin=event).stdout.strip())
        self.run_tool("usage.py", "session", "claude", stdin=event)
        [run] = self.ledger()
        self.assertEqual((10, 100, 50, 48, None), tuple(run[k] for k in ("tokens_in", "tokens_cached", "tokens_out", "seconds", "passed")))
        self.assertNotIn("SECRET-PROMPT", json.dumps(run))

    def test_the_report_finds_sessions_whose_hook_never_ran(self):
        self.claude_session("crashed")
        self.assertIn("| claude | opus | 1 | 10 | 100 | 50 |", self.run_tool("usage.py", "report").stdout)

    def test_scripted_runs_are_not_counted_twice(self):
        self.claude_session("s2")
        self.fake("claude", DONE + say({"type": "assistant", "session_id": "s2", "message": {"id": "m1", "usage": {"output_tokens": 1}}}))
        self.run_task("--level", "3")
        report = self.run_tool("usage.py", "report").stdout
        [run] = self.ledger()
        self.assertEqual(("scripted", "opus", 50), (run["kind"], run["model"], run["tokens_out"]))
        self.assertIn("None logged yet", report)

    def test_a_rejected_run_counts_as_failed(self):
        self.write_runs(1, passed=True)
        self.assertIn("| gemma | m | 1 | 100% | 110 |", self.run_tool("usage.py", "report").stdout)
        self.run_tool("usage.py", "reject", "t")
        self.assertIn("| gemma | m | 1 | 0% | no pass yet |", self.run_tool("usage.py", "report").stdout)

    def test_a_wrong_check_does_not_count_against_the_model(self):
        self.write_runs(10, passed=False)
        self.run_tool("usage.py", "void", "t")
        self.assertIn("| gemma | m | 10 | not judged |", self.run_tool("usage.py", "report").stdout)
        self.assertIn("level 1", self.run_task("--check-only").stdout)


class TrimTests(unittest.TestCase):
    def test_only_failures_survive(self):
        sys.path.insert(0, str(TOOLS))
        from trim import failures_only
        text = "\n".join(["ok line"] * 500 + ["\x1b[31mFAIL a.test.ts\x1b[0m", "wanted 4, got 5", "  at x (node_modules/y.js)", "0 errors"] + ["ok line"] * 500)
        self.assertEqual("FAIL a.test.ts\nwanted 4, got 5", failures_only(text))
        self.assertEqual("plain", failures_only("plain"))


if __name__ == "__main__":
    unittest.main()
