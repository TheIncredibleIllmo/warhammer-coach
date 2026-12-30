"""Tests for tools/branches.py using temporary git repos and a local bare origin."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "branches.py"


def git(cwd, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.run(
        ["git", *args], cwd=cwd, env=env, text=True, capture_output=True, check=True
    ).stdout.strip()


def try_git(cwd, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.run(
        ["git", *args], cwd=cwd, env=env, text=True, capture_output=True
    )


class BranchTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.parent = Path(temp.name).resolve()
        self.root = self.parent / "project"
        self.origins = self.parent / "origins"
        self.root.mkdir()
        self.origins.mkdir()
        self.origin_hub = self._init_repo(self.root, "hub")
        self.env = {**os.environ, "COACH_ROOT": str(self.root)}

    def _init_repo(self, path, name):
        path.mkdir(parents=True, exist_ok=True)
        origin = self.origins / f"{name}.git"
        git(self.origins, "init", "--bare", "-b", "main", str(origin))
        git(path, "init", "-b", "main")
        git(path, "config", "user.name", "Test")
        git(path, "config", "user.email", "test@example.com")
        (path / "file.txt").write_text(f"{name}-1\n")
        git(path, "add", "file.txt")
        git(path, "commit", "-m", f"{name} first")
        git(path, "remote", "add", "origin", str(origin))
        git(path, "push", "-u", "origin", "main")
        return origin

    def _push_remote_commit(self, origin, name, text):
        clone = self.parent / f"clone-{name}-{len(list(self.parent.iterdir()))}"
        git(self.parent, "clone", str(origin), str(clone))
        git(clone, "config", "user.name", "Other")
        git(clone, "config", "user.email", "other@example.com")
        (clone / "remote.txt").write_text(f"{text}\n")
        git(clone, "add", "remote.txt")
        git(clone, "commit", "-m", f"remote {text}")
        git(clone, "push", "origin", "main")
        return clone

    def run_br(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            env=self.env, text=True, capture_output=True, timeout=15,
        )

    def test_valid_branch_passes(self):
        git(self.root, "switch", "--no-track", "-c", "claude/good-1", "origin/main")
        result = self.run_br("check")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_detached_head_and_main_fail(self):
        result = self.run_br("check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("main", result.stdout)
        self.assertIn("switch --no-track -c", result.stdout)

        head = git(self.root, "rev-parse", "HEAD")
        git(self.root, "checkout", "--detach", head)
        result = self.run_br("check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("detached", result.stdout.lower())
        self.assertIn("switch --no-track -c", result.stdout)

    def test_bad_branch_name_fails(self):
        for bad in ("work/task", "claude/Bad", "claude/bad_name", "plain"):
            with self.subTest(bad):
                git(self.root, "switch", "--no-track", "-C", bad, "origin/main")
                result = self.run_br("check")
                self.assertEqual(result.returncode, 1)
                self.assertIn(bad, result.stdout)
                self.assertIn("branch -m", result.stdout)

    def test_missing_commits_from_origin_main_reports_count(self):
        git(self.root, "switch", "--no-track", "-c", "agy/old", "origin/main")
        clone = self._push_remote_commit(self.origin_hub, "hub", "two")
        (clone / "remote2.txt").write_text("three\n")
        git(clone, "add", "remote2.txt")
        git(clone, "commit", "-m", "remote three")
        git(clone, "push", "origin", "main")
        result = self.run_br("check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing 2 commit(s) from origin/main", result.stdout)
        self.assertIn("run git merge origin/main", result.stdout)

    def test_following_another_branch_fails(self):
        git(self.root, "switch", "-c", "copilot/track-main", "origin/main")
        result = self.run_br("check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("origin/main", result.stdout)
        self.assertIn("unset-upstream", result.stdout)

    def test_following_gone_branch_fails(self):
        git(self.root, "switch", "-c", "gemma/merged", "origin/main")
        git(self.root, "push", "-u", "origin", "gemma/merged")
        git(self.origin_hub, "branch", "-D", "gemma/merged")
        result = self.run_br("check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("gone", result.stdout.lower())
        self.assertIn("switch --no-track -c", result.stdout)

    def test_unfinished_merge_and_conflicts_fail(self):
        git(self.root, "switch", "--no-track", "-c", "claude/other", "origin/main")
        (self.root / "file.txt").write_text("branch-change\n")
        git(self.root, "add", "file.txt")
        git(self.root, "commit", "-m", "branch")
        git(self.root, "switch", "--no-track", "-c", "claude/target", "origin/main")
        (self.root / "file.txt").write_text("target-change\n")
        git(self.root, "add", "file.txt")
        git(self.root, "commit", "-m", "target")
        try_git(self.root, "merge", "claude/other")
        result = self.run_br("check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("merge", result.stdout.lower())
        self.assertIn("conflict", result.stdout.lower())
        self.assertIn("file.txt", result.stdout)
        self.assertIn("git merge --abort", result.stdout)

    def test_unfinished_rebase_cherry_pick_revert_and_bisect(self):
        cases = (
            ("rebase-merge", "rebase", "git rebase --abort"),
            ("rebase-apply", "rebase", "git rebase --abort"),
            ("CHERRY_PICK_HEAD", "cherry-pick", "git cherry-pick --abort"),
            ("REVERT_HEAD", "revert", "git revert --abort"),
            ("BISECT_LOG", "bisect", "git bisect reset"),
        )
        git(self.root, "switch", "--no-track", "-c", "claude/state", "origin/main")
        git_dir = Path(git(self.root, "rev-parse", "--git-dir"))
        if not git_dir.is_absolute():
            git_dir = self.root / git_dir
        for marker, kind, repair in cases:
            with self.subTest(marker):
                target = git_dir / marker
                if marker.startswith("rebase-"):
                    target.mkdir()
                else:
                    target.write_text("x\n")
                try:
                    result = self.run_br("check")
                    self.assertEqual(result.returncode, 1)
                    self.assertIn(kind, result.stdout.lower())
                    self.assertIn(repair, result.stdout)
                finally:
                    if target.is_dir():
                        target.rmdir()
                    else:
                        target.unlink()

    def test_damaged_objects_fail(self):
        git(self.root, "switch", "--no-track", "-c", "claude/damaged", "origin/main")
        (self.root / "extra.txt").write_text("boom\n")
        git(self.root, "add", "extra.txt")
        git(self.root, "commit", "-m", "extra")
        blob = git(self.root, "rev-parse", "HEAD:extra.txt")
        obj = self.root / ".git" / "objects" / blob[:2] / blob[2:]
        obj.chmod(0o644)
        obj.unlink()
        result = self.run_br("check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("object", result.stdout.lower())

    def test_fetch_failure_never_prints_remote_address(self):
        secret_url = "https://user:super-secret-token@127.0.0.1:1/repo.git"
        git(self.root, "remote", "set-url", "origin", secret_url)
        git(self.root, "switch", "--no-track", "-c", "claude/ok", "origin/main")
        result = self.run_br("check")
        out = result.stdout + result.stderr
        self.assertIn("fetch failed", out.lower())
        self.assertNotIn("super-secret-token", out)
        self.assertNotIn("127.0.0.1", out)
        self.assertEqual(result.returncode, 0, out)

    def test_check_specific_repo_only(self):
        api = self.root / "API"
        self._init_repo(api, "API")
        git(self.root, "switch", "--no-track", "-c", "claude/ok", "origin/main")
        # API is still on main
        self.assertEqual(self.run_br("check", "hub").returncode, 0)
        res = self.run_br("check", "API")
        self.assertEqual(res.returncode, 1)
        self.assertIn("API", res.stdout)

    def test_clean_lists_and_deletes_only_merged_unused_branches(self):
        git(self.root, "branch", "--no-track", "claude/merged", "origin/main")
        git(self.root, "branch", "--no-track", "claude/checked-out", "origin/main")
        wt = self.parent / "wt-checked-out"
        git(self.root, "worktree", "add", str(wt), "claude/checked-out")
        git(self.root, "switch", "--no-track", "-c", "claude/unmerged", "origin/main")
        (self.root / "mine.txt").write_text("mine\n")
        git(self.root, "add", "mine.txt")
        git(self.root, "commit", "-m", "mine")
        git(self.root, "switch", "main")

        dry = self.run_br("clean")
        self.assertEqual(dry.returncode, 0, dry.stdout + dry.stderr)
        self.assertIn("claude/merged", dry.stdout)
        self.assertIn("claude/unmerged", dry.stdout)
        self.assertIn("1", dry.stdout)
        self.assertIn("claude/checked-out", dry.stdout)
        self.assertTrue(git(self.root, "branch", "--list", "claude/merged"))

        real = self.run_br("clean", "--yes")
        self.assertEqual(real.returncode, 0, real.stdout + real.stderr)
        self.assertEqual(git(self.root, "branch", "--list", "claude/merged"), "")
        self.assertTrue(git(self.root, "branch", "--list", "claude/unmerged"))
        self.assertTrue(git(self.root, "branch", "--list", "claude/checked-out"))
        self.assertTrue(git(self.root, "branch", "--list", "main"))

    def test_clean_refuses_when_fetch_fails(self):
        git(self.root, "branch", "--no-track", "claude/merged", "origin/main")
        secret_url = "https://user:super-secret-token@127.0.0.1:1/repo.git"
        git(self.root, "remote", "set-url", "origin", secret_url)
        result = self.run_br("clean", "--yes")
        out = result.stdout + result.stderr
        self.assertEqual(result.returncode, 1)
        self.assertIn("fetch failed", out.lower())
        self.assertNotIn("super-secret-token", out)
        self.assertTrue(git(self.root, "branch", "--list", "claude/merged"))


if __name__ == "__main__":
    unittest.main()
