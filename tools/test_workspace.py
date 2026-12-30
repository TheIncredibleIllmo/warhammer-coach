"""Tests for workspace isolation with temporary git repos and no network."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parent / "workspace.py"


def git(cwd, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.run(
        ["git", *args], cwd=cwd, env=env, text=True, capture_output=True, check=True
    ).stdout.strip()


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.parent = Path(temp.name).resolve()
        self.root = self.parent / "project"
        self.work = self.parent / "warhammer-coach-work"
        self.commits = {}
        self._init_repo(self.root, "hub")
        for part in ("API", "UI", "e2e", "extractor"):
            self._init_repo(self.root / part, part)
        self.env = {**os.environ, "COACH_ROOT": str(self.root)}

    def _init_repo(self, path, name):
        path.mkdir(parents=True, exist_ok=True)
        git(path, "init", "-b", "main")
        git(path, "config", "user.name", "Test")
        git(path, "config", "user.email", "test@example.com")
        if name == "hub":
            (path / ".gitignore").write_text("API/\nUI/\ne2e/\nextractor/\n.env*\n")
        else:
            (path / ".gitignore").write_text("node_modules/\ndata/\n.env*\n")
        (path / "file.txt").write_text(f"{name}-1\n")
        git(path, "add", ".")
        git(path, "commit", "-m", f"{name} first")
        first = git(path, "rev-parse", "HEAD")
        (path / "file.txt").write_text(f"{name}-2\n")
        git(path, "add", "file.txt")
        git(path, "commit", "-m", f"{name} second")
        second = git(path, "rev-parse", "HEAD")
        self.commits[name] = (first, second)

    def run_ws(self, *args, env=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            env=env or self.env, text=True, capture_output=True, timeout=15,
        )

    def test_add_creates_worktrees_and_prints_path(self):
        result = self.run_ws("add", "task-1")
        self.assertEqual(result.returncode, 0, result.stderr)
        dest = self.work / "task-1"
        self.assertEqual(Path(result.stdout.strip()), dest)
        for rel in ("", "API", "UI", "e2e", "extractor"):
            wt = dest / rel if rel else dest
            self.assertTrue((wt / ".git").is_file())
            self.assertEqual(git(wt, "branch", "--show-current"), "work/task-1")
            name = rel or "hub"
            self.assertEqual(git(wt, "rev-parse", "HEAD"), self.commits[name][1])

    def test_add_at_picks_commit_for_repo(self):
        first_hub = self.commits["hub"][0]
        first_api = self.commits["API"][0]
        result = self.run_ws("add", "old", "--at", f"hub={first_hub}", "--at", f"API={first_api}")
        self.assertEqual(result.returncode, 0, result.stderr)
        dest = self.work / "old"
        self.assertEqual(git(dest, "rev-parse", "HEAD"), first_hub)
        self.assertEqual(git(dest / "API", "rev-parse", "HEAD"), first_api)
        self.assertEqual(git(dest / "UI", "rev-parse", "HEAD"), self.commits["UI"][1])

    def test_add_leaves_uncommitted_changes_and_names_repo(self):
        (self.root / "UI" / "file.txt").write_text("dirty\n")
        result = self.run_ws("add", "dirty-test")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("UI", result.stderr)
        self.assertEqual((self.root / "UI" / "file.txt").read_text(), "dirty\n")
        self.assertEqual((self.work / "dirty-test" / "UI" / "file.txt").read_text(), "UI-2\n")

    def test_add_copies_node_modules_and_skips_missing(self):
        nm = self.root / "UI" / "node_modules" / "pkg"
        nm.mkdir(parents=True)
        (nm / "index.js").write_text("ok\n")
        result = self.run_ws("add", "mods")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.work / "mods" / "UI" / "node_modules" / "pkg" / "index.js").read_text(), "ok\n")
        self.assertIn("e2e/node_modules", result.stderr)

    def test_add_falls_back_when_cp_rc_fails(self):
        nm = self.root / "UI" / "node_modules" / "pkg"
        nm.mkdir(parents=True)
        (nm / "index.js").write_text("fallback\n")
        bin_dir = self.parent / "bin"
        bin_dir.mkdir()
        fake_cp = bin_dir / "cp"
        fake_cp.write_text("#!/bin/sh\nexit 1\n")
        fake_cp.chmod(0o755)
        env = {**self.env, "PATH": str(bin_dir) + os.pathsep + os.environ["PATH"]}
        result = self.run_ws("add", "cp-fallback", env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        copied = self.work / "cp-fallback" / "UI" / "node_modules" / "pkg" / "index.js"
        self.assertEqual(copied.read_text(), "fallback\n")

    def test_add_leaves_out_private_data_and_names_it(self):
        data = self.root / "extractor" / "data"
        data.mkdir()
        (data / "secret.txt").write_text("private\n")
        (self.root / ".env.local").write_text("KEY=1\n")
        (self.root / "API" / ".env").write_text("DB=1\n")
        result = self.run_ws("add", "priv")
        self.assertEqual(result.returncode, 0, result.stderr)
        dest = self.work / "priv"
        self.assertFalse((dest / "extractor" / "data").exists())
        self.assertFalse((dest / ".env.local").exists())
        self.assertFalse((dest / "API" / ".env").exists())
        self.assertIn("extractor/data", result.stderr)
        self.assertIn(".env.local", result.stderr)
        self.assertIn("API/.env", result.stderr)

    def test_add_rejects_bad_and_existing_names(self):
        for bad in ("bad/name", "bad_name", "bad.name", "bad name"):
            self.assertNotEqual(self.run_ws("add", bad).returncode, 0)
        self.assertEqual(self.run_ws("add", "dup").returncode, 0)
        self.assertNotEqual(self.run_ws("add", "dup").returncode, 0)

    def test_add_rolls_back_on_partial_failure(self):
        result = self.run_ws("add", "broken", "--at", "API=nonexistent")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.work / "broken").exists())
        self.assertEqual(git(self.root, "branch", "--list", "work/broken"), "")
        self.assertEqual(git(self.root / "API", "branch", "--list", "work/broken"), "")
        self.assertNotIn("broken", git(self.root, "worktree", "list"))

    def test_add_does_not_touch_project_branch_files_or_stash(self):
        (self.root / "temp.txt").write_text("stash me\n")
        git(self.root, "add", "temp.txt")
        git(self.root, "stash", "push", "-m", "keep")
        (self.root / "file.txt").write_text("working\n")
        result = self.run_ws("add", "safe")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(git(self.root, "branch", "--show-current"), "main")
        self.assertEqual((self.root / "file.txt").read_text(), "working\n")
        self.assertIn("keep", git(self.root, "stash", "list"))

    def test_list_shows_name_age_commits_and_uncommitted(self):
        self.assertEqual(self.run_ws("add", "item").returncode, 0)
        wt_ui = self.work / "item" / "UI"
        (wt_ui / "new.txt").write_text("1\n")
        git(wt_ui, "add", "new.txt")
        git(wt_ui, "commit", "-m", "extra")
        (self.work / "item" / "API" / "dirty.txt").write_text("x\n")
        result = self.run_ws("list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("item", result.stdout)
        self.assertIn("UI:1c/0u", result.stdout)
        self.assertIn("API:0c/1u", result.stdout)

    def test_remove_deletes_clean_workspace_and_branches(self):
        self.assertEqual(self.run_ws("add", "clean").returncode, 0)
        result = self.run_ws("remove", "clean")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.work / "clean").exists())
        for rel in ("", "API", "UI", "e2e", "extractor"):
            repo = self.root / rel if rel else self.root
            self.assertEqual(git(repo, "branch", "--list", "work/clean"), "")

    def test_remove_refuses_dirty_or_unmerged_and_has_no_force(self):
        self.assertEqual(self.run_ws("add", "keep").returncode, 0)
        wt_api = self.work / "keep" / "API"
        (wt_api / "dirty.txt").write_text("x\n")
        res = self.run_ws("remove", "keep")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("API", res.stderr)
        self.assertTrue((self.work / "keep").exists())
        self.assertNotEqual(self.run_ws("remove", "--force", "keep").returncode, 0)
        (wt_api / "dirty.txt").unlink()
        (wt_api / "new.txt").write_text("y\n")
        git(wt_api, "add", "new.txt")
        git(wt_api, "commit", "-m", "unmerged")
        res2 = self.run_ws("remove", "keep")
        self.assertNotEqual(res2.returncode, 0)
        self.assertIn("API", res2.stderr)
        self.assertTrue((self.work / "keep").exists())


if __name__ == "__main__":
    unittest.main()
