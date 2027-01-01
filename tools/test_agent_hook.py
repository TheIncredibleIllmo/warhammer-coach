"""The hook, run for real in a throwaway repository: python3 -m unittest discover tools"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

# Inside a commit hook git names the real repository in GIT_DIR. A test that runs git would change that one.
for name in [n for n in os.environ if n.startswith("GIT_")]:
    del os.environ[name]

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ("army-notes.json", "notes/army-notes.es.json", ".env", "API/.env.local", ".env.production.local", "appsettings.Local.json",
           "API/src/Api/appsettings.Development.Local.json", "data/rules.txt", "photo.JPG",
           "docs/.notes.md.swp", ".SKILL.md.swo")
PUBLIC = (".env.example", "appsettings.Development.json", "README.md", "src/environment.ts")


class HookTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.repo = Path(folder.name).resolve()
        for name in (".agents/hooks/agent_hook.py", "tools/claims.py", "tools/repos.py", "tools/trim.py", "tools/wording.py"):
            (self.repo / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / name, self.repo / name)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("COACH_", "CLAUDE_"))}
        for command in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "x"]):
            subprocess.run(["git", *command], cwd=self.repo, check=True)

    def hook(self, *args, event=None, env=None):
        return subprocess.run([sys.executable, self.repo / ".agents/hooks/agent_hook.py", *args], cwd=self.repo,
                              input=json.dumps(event or {}), capture_output=True, text=True, env={**self.env, **(env or {})})

    def ask(self, event, name="pre", env=None):
        """Send a Claude event. Returns the reason it was refused, or an empty string."""
        result = self.hook("claude", name, event=event, env=env)
        self.assertEqual(0, result.returncode, result.stderr)
        answer = json.loads(result.stdout).get("hookSpecificOutput", {})
        return answer.get("permissionDecisionReason", "") if answer.get("permissionDecision") == "deny" else ""

    def write(self, name, text="x"):
        file = self.repo / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text)


class CommitTests(HookTests):
    def commit_check(self, name, env=None, text="x"):
        self.write(name, text)
        subprocess.run(["git", "add", "-f", "--", name], cwd=self.repo, check=True)
        result = self.hook("git", "commit", env=env)
        subprocess.run(["git", "rm", "-qf", "--cached", "--", name], cwd=self.repo, check=True)
        return result

    def test_hard_words_for_the_player_are_refused(self):
        name = "UI/src/i18n/en.ts"
        self.assertIn('say "dice"', self.commit_check(name, text="a: 'Roll one die.'").stderr)
        self.assertEqual(0, self.commit_check(name, text="a: 'Roll 1 dice.'").returncode)

    def test_private_files_are_refused(self):
        for name in PRIVATE:
            with self.subTest(name):
                result = self.commit_check(name)
                self.assertNotEqual(0, result.returncode)
                self.assertIn(name, result.stderr)

    def test_ordinary_files_pass(self):
        for name in PUBLIC:
            with self.subTest(name):
                self.assertEqual(0, self.commit_check(name).returncode)

    def test_a_repo_inside_this_one_is_guarded_too(self):
        part = self.repo / "API"
        self.write("API/data/rules.txt")
        self.write("API/army-notes.es.json")
        for command in (["init", "-q"], ["add", "-f", "data/rules.txt", "army-notes.es.json"]):
            subprocess.run(["git", *command], cwd=part, check=True)
        result = subprocess.run([sys.executable, self.repo / ".agents/hooks/agent_hook.py", "git", "commit"], cwd=part,
                                capture_output=True, text=True, env=self.env)

        self.assertIn("API/data/rules.txt", result.stderr)
        self.assertIn("API/army-notes.es.json", result.stderr)

    def test_the_checks_of_a_commit_in_a_copy_never_reach_the_real_repo(self):
        """Once, tests in the hook made commits in the real repository and turned it into a bare one."""
        self.write("tools/test_inner.py", "import os, subprocess, unittest\nclass Inner(unittest.TestCase):\n    def test_it(self):\n"
                   "        self.assertEqual([], [n for n in os.environ if n.startswith('GIT_')])\n")
        self.write(".githooks/pre-commit", f"#!/bin/sh\nexec {sys.executable} \"$PWD/.agents/hooks/agent_hook.py\" git commit\n")
        (self.repo / ".githooks/pre-commit").chmod(0o755)
        me = ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "core.hooksPath=.githooks"]
        copy = self.repo.parent / f"{self.repo.name}-copy"
        self.addCleanup(shutil.rmtree, copy, ignore_errors=True)
        for command in (["add", "-A"], [*me[:4], "commit", "-qm", "inner"], ["worktree", "add", "-q", str(copy)]):
            subprocess.run(["git", *command], cwd=self.repo, check=True)
        (copy / "tools/new.py").write_text("x = 1\n")
        subprocess.run(["git", "add", "-A"], cwd=copy, check=True)
        result = subprocess.run(["git", *me, "commit", "-qm", "new"], cwd=copy, capture_output=True, text=True, env=self.env)

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_a_file_another_agent_is_changing_is_refused(self):
        self.assertEqual("", self.ask({"session_id": "one", "tool_name": "Edit", "tool_input": {"file_path": "notes.md"}}))

        self.assertIn("notes.md is being changed by claude:one", self.commit_check("notes.md").stderr)
        self.assertEqual(0, self.commit_check("notes.md", env={"CLAUDE_CODE_SESSION_ID": "one"}).returncode)
        self.assertEqual(0, self.commit_check("other.md").returncode)

class CodexTests(HookTests):
    """The events are shaped as Codex 0.180 really sends them: a patch arrives in `command`."""

    def codex(self, tool, command, session="s1", env=None):
        event = {"session_id": session, "tool_name": tool, "tool_input": {"command": command}}
        result = self.hook("codex", "pre", event=event, env=env)
        self.assertEqual(0, result.returncode, result.stderr)
        return json.loads(result.stdout).get("hookSpecificOutput", {})

    def test_a_patch_claims_its_files(self):
        self.write("a.md")
        self.assertEqual({}, self.codex("apply_patch", "*** Begin Patch\n*** Update File: a.md\n+x\n*** End Patch"))

        self.assertIn("a.md is being changed by codex:s1", self.ask({"session_id": "two", "tool_name": "Edit", "tool_input": {"file_path": "a.md"}}))

    def test_a_patch_is_refused_on_a_file_somebody_holds(self):
        self.write("a.md")
        self.assertEqual("", self.ask({"session_id": "two", "tool_name": "Edit", "tool_input": {"file_path": "a.md"}}))

        for patch in ("*** Update File: a.md", "*** Delete File: a.md", "*** Update File: b.md\n*** Move to: a.md"):
            with self.subTest(patch):
                self.assertEqual("deny", self.codex("apply_patch", patch).get("permissionDecision"))

    def test_words_in_a_patch_are_not_a_command(self):
        self.assertEqual({}, self.codex("apply_patch", "*** Add File: a.md\n+Never run\nrm -rf /\ngit push --force"))

    def test_a_patch_may_not_touch_a_secrets_file(self):
        self.assertEqual("deny", self.codex("apply_patch", "*** Add File: .env\n+x").get("permissionDecision"))

    def test_what_others_are_asked_about_is_refused_because_codex_cannot_ask(self):
        for command in ("git push", "git commit -m x"):
            with self.subTest(command):
                self.assertEqual("deny", self.codex("Bash", command).get("permissionDecision"))


class GuardTests(HookTests):
    def decision(self, command):
        return self.ask({"tool_name": "Bash", "tool_input": {"command": command}})

    def test_every_way_to_force_a_clean_is_blocked(self):
        for flags in ("-f", "-fd", "-fdx", "-xdf", "-d -f", "-d --force", "--force"):
            with self.subTest(flags):
                self.assertIn("git clean", self.decision(f"git clean {flags}"))

    def test_the_commit_hook_cannot_be_skipped(self):
        for command in ("git commit --no-verify -m x", 'git commit -qm "Title\n\nMore text" --no-verify', "git -C UI commit -m 'a\nb' --no-verify", "git commit -nm x"):
            with self.subTest(command):
                self.assertIn("commit hook", self.decision(command))
        for command in ('git commit -m "Refuse --no-verify"', "git commit -qF - <<'EOF'\nRefuse --no-verify\nEOF", "git commit --amend --no-edit"):
            with self.subTest(command):
                self.assertNotIn("commit hook", self.decision(command))

    def test_a_dry_run_is_allowed(self):
        for flags in ("-n", "-nd", "--dry-run"):
            with self.subTest(flags):
                self.assertEqual("", self.decision(f"git clean {flags}"))

    def test_global_options_do_not_bypass_the_guard(self):
        options = "--no-pager -c name=value --git-dir=x"
        for command, why in (
            (f"git {options} commit --no-verify -m x", "commit hook"),
            (f"git {options} reset --hard", "hard reset"),
            (f"git {options} push --force", "force push"),
            ("git -CUI reset --hard", "hard reset"),
            ("git -cname=value reset --hard", "hard reset"),
        ):
            with self.subTest(command):
                self.assertIn(why, self.decision(command))
        self.assertEqual("", self.decision(f"git {options} status"))
        self.assertEqual("", self.decision("git -CUI status"))

    def test_the_guard_works_without_the_claims_tool(self):
        (self.repo / "tools/claims.py").unlink()

        self.assertIn("hard reset", self.decision("git reset --hard"))


class OutsideTests(HookTests):
    """A task agent works in one folder. A copy of the project is such a folder: the real one is outside it."""

    TASK = {"COACH_OWNER": "task:t:1"}

    def write_call(self, path, env=None):
        return self.ask({"session_id": "s", "tool_name": "Write", "tool_input": {"file_path": path}}, env=env)

    def test_a_task_may_not_write_outside_its_project(self):
        outside = self.repo.parent / "elsewhere.py"
        for path in (str(outside), "../elsewhere.py"):
            with self.subTest(path):
                self.assertIn("Outside the project", self.write_call(path, self.TASK))

    def test_clines_editor_is_stopped_too(self):
        event = {"taskId": "y", "tool_call": {"name": "editor", "input": {"path": str(self.repo.parent / "elsewhere.py")}}}

        self.assertTrue(json.loads(self.hook("cline", "pre", event=event, env=self.TASK).stdout)["cancel"])

    def test_a_task_may_still_read_outside(self):
        event = {"session_id": "s", "tool_name": "Read", "tool_input": {"file_path": str(self.repo.parent / "elsewhere.py")}}

        self.assertEqual("", self.ask(event, env=self.TASK))

    def test_a_session_with_the_owner_may_write_outside(self):
        self.assertEqual("", self.write_call(str(self.repo.parent / "elsewhere.py")))


class CollisionTests(HookTests):
    """Two Claude sessions, "one" and "two", in the same folder."""

    def edit(self, session, name, text=None):
        """A whole edit: ask, write, report. Returns the refusal, if any."""
        event = {"session_id": session, "tool_name": "Edit", "tool_input": {"file_path": str(self.repo / name)}}
        if refused := self.ask(event):
            return refused
        self.write(name, text or f"by {session}")
        self.ask(event, "post")
        return ""

    def shell(self, session, command, run=False):
        event = {"session_id": session, "tool_name": "Bash", "tool_input": {"command": command}}
        if refused := self.ask(event):
            return refused
        if run:
            subprocess.run(command, shell=True, cwd=self.repo, check=True)
        self.ask(event, "post")
        return ""

    def test_the_second_agent_is_refused_until_the_first_is_done(self):
        self.assertEqual("", self.edit("one", "a.md"))
        self.assertEqual("", self.edit("one", "a.md"))
        self.assertIn("a.md is being changed by claude:one", self.edit("two", "a.md"))
        self.assertEqual("by one", (self.repo / "a.md").read_text())
        self.assertEqual("", self.edit("two", "b.md"))

        self.ask({"session_id": "one"}, "stop")

        self.assertEqual("", self.edit("two", "a.md"))

    def test_every_tool_sees_the_same_claims(self):
        self.edit("one", "a.md")
        agy = self.hook("agy", "pre", event={"conversationId": "x", "toolCall": {"name": "edit_file", "args": {"Path": "a.md"}}})
        cline = self.hook("cline", "pre", event={"taskId": "y", "tool_call": {"name": "editor", "input": {"path": "a.md"}}})

        self.assertEqual("deny", json.loads(agy.stdout)["decision"])
        self.assertTrue(json.loads(cline.stdout)["cancel"])

    def test_reading_claims_nothing_and_is_never_refused(self):
        self.write("a.md")
        read = {"tool_name": "Read", "tool_input": {"file_path": "a.md"}}
        self.assertEqual("", self.ask({**read, "session_id": "one"}))
        self.assertEqual("", self.edit("two", "a.md"))
        self.assertEqual("", self.ask({**read, "session_id": "one"}))

    def test_only_one_of_many_wins_a_race(self):
        event = {"tool_name": "Edit", "tool_input": {"file_path": "a.md"}}
        with ThreadPoolExecutor(12) as pool:
            answers = list(pool.map(lambda n: self.ask({**event, "session_id": f"agent-{n}"}), range(12)))

        self.assertEqual(1, answers.count(""))

    def test_a_crashed_agent_loses_its_claim(self):
        self.edit("one", "a.md")
        store = self.repo / ".gemma/claims.json"
        claims = json.loads(store.read_text())
        claims["a.md"]["at"] -= 31 * 60
        store.write_text(json.dumps(claims))

        self.assertEqual("", self.edit("two", "a.md"))

    def test_the_owner_can_free_a_file_by_hand(self):
        self.edit("one", "a.md")
        subprocess.run([sys.executable, self.repo / "tools/claims.py", "release", "a.md"], env=self.env, check=True, capture_output=True)

        self.assertEqual("", self.edit("two", "a.md"))

    def test_two_callers_without_a_session_cannot_take_the_same_file(self):
        take = [sys.executable, "-c", "import subprocess, sys; sys.exit(subprocess.call(sys.argv[1:]))",
                sys.executable, str(self.repo / "tools/claims.py"), "take", "a.md"]
        first = subprocess.run(take, env=self.env, capture_output=True, text=True)
        second = subprocess.run(take, env=self.env, capture_output=True, text=True)

        self.assertEqual(0, first.returncode, first.stderr)
        self.assertNotEqual(0, second.returncode)
        self.assertIn("shell:", second.stderr)

    def test_a_change_behind_the_agents_back_is_reported_once(self):
        self.edit("one", "a.md")
        self.write("a.md", "by somebody in an editor")

        self.assertIn("a.md changed since your last edit", self.edit("one", "a.md"))
        self.assertEqual("by somebody in an editor", (self.repo / "a.md").read_text())
        self.assertEqual("", self.edit("one", "a.md"))

    def test_an_agents_own_shell_change_is_no_collision(self):
        self.edit("one", "a.md")

        self.assertEqual("", self.shell("one", "echo more >> a.md", run=True))
        self.assertEqual("", self.edit("one", "a.md"))

    def test_shell_commands_that_change_a_claimed_file_are_refused(self):
        self.edit("one", "docs/a.md")
        for command in ("sed -i '' s/a/b/ docs/a.md", "cd docs && echo x > a.md", "rm ./docs/a.md", f"cp b.md {self.repo}/docs/a.md",
                        "python3 tools/rewrite.py docs/a.md", "python3 -m black docs/a.md", "python3 -c 'x' docs/a.md", "node fix.mjs docs/a.md", "node --test docs/a.md", "bash fix.sh docs/a.md",
                        "git stash", "git --no-pager -c name=value --git-dir=x stash", "git checkout main", "git checkout -- docs/b.md", "git checkout -- -b", "git pull"):
            with self.subTest(command):
                self.assertIn("docs/a.md is being changed", self.shell("two", command))
        for command in ("cat docs/a.md", "python3 -m unittest docs/a.md", "cat fix.sh docs/a.md", "grep x docs/a.md 2>&1", "echo x > docs/b.md", "git stash list", "git --no-pager -c name=value --git-dir=x status", "git switch -c new", "git switch -q -c new", "git checkout -q -b new", "git status"):
            with self.subTest(command):
                self.assertEqual("", self.shell("two", command))

    def test_a_git_command_only_disturbs_the_repo_it_works_in(self):
        for part in ("API", "UI"):
            subprocess.run(["git", "init", "-q", str(self.repo / part)], check=True)
        self.edit("one", "API/src/a.cs")
        in_ui = {"session_id": "two", "tool_name": "Bash", "cwd": str(self.repo / "UI")}

        for command in ("git -C UI stash", "git -CUI stash", "git --no-pager -C UI stash", "git checkout main", "git -C UI switch main && git -C UI pull"):
            with self.subTest(command):
                self.assertEqual("", self.shell("two", command))
        self.assertEqual("", self.ask({**in_ui, "tool_input": {"command": "git stash"}}))
        for command in ("git -C API stash", "git -CAPI stash", "git --no-pager -C API stash", "git -c core.worktree=../API stash", "GIT_WORK_TREE=API git stash", "git -C UI -C API stash",
                        "git --git-dir=x -C UI stash", "git --work-tree=x -C UI stash", "git -x -C UI stash",
                        "git -C UI pull; git -C API pull", "cd API && git stash",
                        'git -C "$PART" stash', "git -C [AU]I stash", "git -C ?I stash", "git -C {API,UI} stash", "git -C ../elsewhere reset"):
            with self.subTest(command):
                self.assertIn("API/src/a.cs is being changed", self.shell("two", command))
        self.assertIn("is being changed", self.ask({**in_ui, "tool_input": {"command": "git -C ../API stash"}}))

    def test_a_scripted_task_stays_inside_its_files(self):
        self.write(".gemma/claims.json", json.dumps({"src": {"owner": "task:t:1", "at": 4e9, "sum": None}}))
        task = {"COACH_OWNER": "task:t:1"}
        event = {"session_id": "any", "tool_name": "Edit"}

        self.assertEqual("", self.ask({**event, "tool_input": {"file_path": "src/a.ts"}}, env=task))
        self.assertIn("Outside this task", self.ask({**event, "tool_input": {"file_path": "docs/a.md"}}, env=task))
        self.assertIn("src is being changed by task:t:1", self.ask({**event, "tool_input": {"file_path": "src/b.ts"}}))

    def test_a_path_is_read_from_the_folder_the_agent_works_in(self):
        inside = {"tool_name": "Edit", "tool_input": {"file_path": "src/a.cs"}, "cwd": str(self.repo / "API")}
        self.write("API/src/a.cs")

        self.assertEqual("", self.ask({**inside, "session_id": "one"}))
        self.assertIn("API/src/a.cs is being changed by claude:one", self.edit("two", "API/src/a.cs"))
        self.assertEqual("", self.edit("two", "src/a.cs"))

    def test_a_path_from_a_folder_elsewhere_is_read_from_the_shared_root(self):
        event = {"tool_name": "Edit", "tool_input": {"file_path": "a.md"}, "cwd": "/elsewhere"}

        self.assertEqual("", self.ask({**event, "session_id": "one"}))
        self.assertIn("a.md is being changed by claude:one", self.edit("two", "a.md"))

    def test_files_outside_the_repository_are_not_claimed(self):
        event = {"tool_name": "Write", "tool_input": {"file_path": "/elsewhere/a.md"}}

        self.assertEqual("", self.ask({**event, "session_id": "one"}))
        self.assertEqual("", self.ask({**event, "session_id": "two"}))


if __name__ == "__main__":
    unittest.main()
