"""Tests for the pull request report with a stand-in for gh."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


TOOLS = Path(__file__).resolve().parent
FAKE_GH = """\
import json, os, sys
from pathlib import Path
folder = Path.cwd().name
with open(os.environ["GH_LOG"], "a") as log:
    log.write(folder + " " + " ".join(sys.argv[1:3]) + "\\n")
data = json.loads(Path(os.environ["GH_DATA"]).read_text())[folder]
if data.get("error"):
    print(data.get("error_text", "authentication or network error"), file=sys.stderr)
    if data.get("error_stdout"):
        print(data["error_stdout"])
    sys.exit(1)
if data.get("expected_owner") and "owner=" + data["expected_owner"] not in sys.argv:
    sys.exit(1)
if "name=" + data["name"] not in sys.argv:
    sys.exit(1)
print("a harmless gh hint", file=sys.stderr)
print(json.dumps(data["response"]))
"""
FAKE_GIT = """\
import json, os, sys
from pathlib import Path
folder = Path.cwd().name
with open(os.environ["GH_LOG"], "a") as log:
    log.write(folder + " git remote\\n")
data = json.loads(Path(os.environ["GH_DATA"]).read_text())[folder]
if sys.argv[1:] != ["remote", "get-url", "origin"]:
    sys.exit(1)
print(data.get("origin", "https://github.com/owner/" + data["name"] + ".git"))
"""


def response(pulls):
    return {"data": {"repository": {"pullRequests": {
        "pageInfo": {"hasNextPage": False}, "nodes": pulls,
    }}}}


def pull():
    return {
        "number": 4, "headRefName": "lesson-place-and-help", "mergeable": "MERGEABLE",
        "autoMergeRequest": {"enabledAt": "2026-01-01"},
        "reviewThreads": {"pageInfo": {"hasPreviousPage": False}, "nodes": []},
        "commits": {"nodes": [{"commit": {"statusCheckRollup": {"contexts": {
            "pageInfo": {"hasNextPage": False}, "nodes": [],
        }}}}]},
    }


class PullRequestTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        top = Path(temp.name)
        self.root = top / "warhammer-coach"
        self.root.mkdir()
        self.bin = top / "bin"
        self.bin.mkdir()
        self.log = top / "calls"
        self.data = top / "responses.json"
        self.env = {**os.environ, "COACH_ROOT": str(self.root),
                    "PATH": str(self.bin), "GH_LOG": str(self.log), "GH_DATA": str(self.data)}
        self.repos = {self.root.name: {"name": self.root.name, "response": response([])}}
        for folder in ("API", "UI", "e2e", "extractor"):
            (self.root / folder / ".git").mkdir(parents=True)
            self.repos[folder] = {"name": "warhammer-coach-" + folder.lower(), "response": response([])}
        gh = self.bin / "gh"
        gh.write_text(f"#!{sys.executable}\n{FAKE_GH}")
        gh.chmod(0o755)
        git = self.bin / "git"
        git.write_text(f"#!{sys.executable}\n{FAKE_GIT}")
        git.chmod(0o755)

    def run_report(self):
        self.data.write_text(json.dumps(self.repos))
        return subprocess.run([sys.executable, TOOLS / "prs.py"], env=self.env,
                              text=True, capture_output=True, timeout=10)

    def test_no_open_pull_requests_and_one_graphql_call_per_repo(self):
        result = self.run_report()
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "No open pull requests.\n")
        calls = self.log.read_text().splitlines()
        self.assertEqual(len([call for call in calls if call.endswith("api graphql")]), 5)
        self.assertEqual(len(calls), 10)

    def test_rate_limit_failure_does_not_expose_gh_output(self):
        self.repos["API"].update(error=True, error_text="secret: RATE LIMIT exceeded",
                                 error_stdout="private output")
        result = self.run_report()
        self.assertEqual(result.returncode, 1)
        self.assertIn("the hourly GitHub limit is used up; wait, do not try again and again", result.stdout)
        self.assertNotIn("secret", result.stdout + result.stderr)
        self.assertNotIn("private output", result.stdout + result.stderr)
        self.assertEqual(len(self.log.read_text().splitlines()), 10)

    def test_rate_limit_in_failed_gh_stdout(self):
        self.repos["API"].update(error=True, error_stdout="Rate Limit exceeded")
        result = self.run_report()
        self.assertEqual(result.returncode, 1)
        self.assertIn("the hourly GitHub limit is used up; wait, do not try again and again", result.stdout)
        self.assertNotIn("Rate Limit exceeded", result.stdout + result.stderr)

    def test_rate_limit_graphql_error_even_with_data(self):
        self.repos["API"]["response"] = {**response([]), "errors": [
            {"type": "RATE_LIMIT", "message": "private detail"},
        ]}
        result = self.run_report()
        self.assertEqual(result.returncode, 1)
        self.assertIn("the hourly GitHub limit is used up; wait, do not try again and again", result.stdout)
        self.assertNotIn("private detail", result.stdout + result.stderr)

    def test_rate_limit_graphql_error_message(self):
        self.repos["API"]["response"] = {"errors": [{"message": "secret RATE LIMIT exceeded"}]}
        result = self.run_report()
        self.assertEqual(result.returncode, 1)
        self.assertIn("the hourly GitHub limit is used up; wait, do not try again and again", result.stdout)
        self.assertNotIn("secret", result.stdout + result.stderr)

    def test_github_remote_formats_supply_owner_and_name(self):
        for origin in ("https://github.com/example/project.git", "https://github.com/example/project",
                       "git@github.com:example/project.git", "git@github.com:example/project"):
            with self.subTest(origin=origin):
                self.repos["API"].update(origin=origin, name="project", expected_owner="example",
                                         response=response([pull()]))
                result = self.run_report()
                self.assertEqual(result.returncode, 0)
                self.assertIn("project #4", result.stdout)

    def test_non_github_origin_is_reported_without_calling_gh(self):
        self.repos["API"]["origin"] = "https://example.com/private/project.git"
        result = self.run_report()
        self.assertEqual(result.returncode, 1)
        self.assertIn("API: origin is not a GitHub repo.", result.stdout)
        self.assertNotIn("private", result.stdout + result.stderr)
        self.assertNotIn("API api graphql", self.log.read_text())

    def test_running_and_passed_checks_with_unresolved_conversation(self):
        pr = pull()
        pr["commits"]["nodes"][0]["commit"]["statusCheckRollup"]["contexts"]["nodes"] = [
            {"__typename": "CheckRun", "name": "copilot-review", "status": "IN_PROGRESS", "conclusion": None},
            {"__typename": "StatusContext", "context": "warhammer-coach-api-cd", "state": "SUCCESS"},
            {"__typename": "CheckRun", "name": "auto-merge", "status": "COMPLETED", "conclusion": "FAILURE"},
        ]
        pr["reviewThreads"]["nodes"] = [
            {"isResolved": False, "path": "src/file.tsx", "line": 97, "originalLine": 95,
             "comments": {"nodes": [{"databaseId": 5102349568, "body": "Please\n  check this"}]}},
            {"isResolved": True, "path": "old", "line": 1, "originalLine": 1,
             "comments": {"nodes": [{"databaseId": 1, "body": "resolved"}]}},
        ]
        self.repos["API"]["response"] = response([pr])
        result = self.run_report()
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        self.assertIn("warhammer-coach-api #4  lesson-place-and-help  auto-merge on", result.stdout)
        self.assertIn("copilot-review: running   warhammer-coach-api-cd: passed", result.stdout)
        self.assertIn("waits for: copilot-review, open conversations", result.stdout)
        self.assertIn("#5102349568 src/file.tsx:97\n    Please check this", result.stdout)
        self.assertNotIn("auto-merge: failed", result.stdout)
        self.assertNotIn("resolved", result.stdout)

    def test_ready_with_passed_checks(self):
        pr = pull()
        pr["commits"]["nodes"][0]["commit"]["statusCheckRollup"]["contexts"]["nodes"] = [
            {"__typename": "CheckRun", "name": "build", "status": "COMPLETED", "conclusion": "SUCCESS"},
        ]
        self.repos["UI"]["response"] = response([pr])
        result = self.run_report()
        self.assertEqual(result.returncode, 0)
        self.assertIn("build: passed", result.stdout)
        self.assertIn("waits for: ready", result.stdout)

    def test_failed_checks_conflict_and_auto_merge_off(self):
        pr = pull()
        pr["mergeable"] = "CONFLICTING"
        pr["autoMergeRequest"] = None
        pr["commits"]["nodes"][0]["commit"]["statusCheckRollup"]["contexts"]["nodes"] = [
            {"__typename": "CheckRun", "name": "test", "status": "COMPLETED", "conclusion": "FAILURE"},
            {"__typename": "StatusContext", "context": "deploy", "state": "PENDING"},
        ]
        self.repos["API"]["response"] = response([pr])
        result = self.run_report()
        self.assertIn("test: failed   deploy: running", result.stdout)
        self.assertIn("waits for: test, deploy, conflict, auto-merge off", result.stdout)

    def test_comment_is_one_line_at_most_600_characters_and_uses_original_line(self):
        pr = pull()
        pr["reviewThreads"]["nodes"] = [
            {"isResolved": False, "path": "a.py", "line": None, "originalLine": 12,
             "comments": {"nodes": [{"databaseId": 123, "body": "hello\n\x1b[31m" + "x" * 700}]}},
        ]
        self.repos["API"]["response"] = response([pr])
        result = self.run_report()
        self.assertIn("#123 a.py:12", result.stdout)
        text = result.stdout.splitlines()[-1].strip()
        self.assertEqual(len(text), 600)
        self.assertTrue(text.startswith("hello "))
        self.assertNotIn("\x1b", text)

    def test_failed_repo_does_not_hide_other_repos(self):
        self.repos["API"]["error"] = True
        self.repos["UI"]["response"] = response([pull()])
        result = self.run_report()
        self.assertEqual(result.returncode, 1)
        self.assertIn("API: gh could not access GitHub", result.stdout)
        self.assertIn("warhammer-coach-ui #4", result.stdout)
        self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_missing_gh_is_reported_for_each_repo(self):
        (self.bin / "gh").unlink()
        result = self.run_report()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.count("gh is not installed"), 5)
        self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_graphql_error_and_incomplete_results_are_not_reported_as_empty(self):
        self.repos["API"]["response"] = {"errors": [{"message": "failed"}]}
        self.repos["UI"]["response"]["data"]["repository"]["pullRequests"]["pageInfo"]["hasNextPage"] = True
        result = self.run_report()
        self.assertEqual(result.returncode, 1)
        self.assertIn("warhammer-coach-api: GitHub returned incomplete or invalid", result.stdout)
        self.assertIn("warhammer-coach-ui: GitHub returned incomplete or invalid", result.stdout)
        self.assertNotIn("No open pull requests", result.stdout)

    def test_more_than_100_review_conversations_is_reported_as_incomplete(self):
        pr = pull()
        pr["reviewThreads"]["pageInfo"]["hasPreviousPage"] = True
        self.repos["API"]["response"] = response([pr])
        result = self.run_report()
        self.assertEqual(result.returncode, 1)
        self.assertIn("warhammer-coach-api: GitHub returned incomplete or invalid", result.stdout)
        self.assertNotIn("waits for: ready", result.stdout)


if __name__ == "__main__":
    unittest.main()
