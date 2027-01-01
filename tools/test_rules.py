"""Tests for the library tool, with invented files and a stand-in for the Azure CLI. They never touch Azure."""
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from fnmatch import fnmatch
from pathlib import Path
from unittest.mock import patch

if __package__:
    from . import rules
else:
    import rules


def text(photos="", edition="11", status="complete", body="Tea.\n"):
    line = f"photos: {photos}\n" if photos else ""
    return f"---\nedition: {edition}\nsource: a tea book\nread: 2026-12-31\nstatus: {status}\n{line}---\n{body}".encode()


class FakeAz:
    """Understands the four calls the tool may make, and keeps the files in memory."""

    def __init__(self):
        self.files = {}
        self.calls = []
        self.error = None
        self.before_upload = None

    def etag(self, name):
        return f'"{abs(hash(self.files[name]))}"'

    def run(self, command, **_):
        args = [str(part) for part in command]
        self.calls.append(args)
        flags = {a: b for a, b in zip(args, args[1:]) if a.startswith("--")}
        if self.error:
            return subprocess.CompletedProcess(args, 1, "", self.error)
        assert args[1:3] == ["storage", "blob"] and flags["--auth-mode"] == "login" and flags["--account-name"] == "teashop"
        return getattr(self, args[3].replace("-", "_"))(args, flags)

    def done(self, args, out=""):
        return subprocess.CompletedProcess(args, 0, out, "")

    def list(self, args, flags):
        assert flags["--container-name"] == "library" and "--num-results" in flags, "without it the CLI stops at 5000"
        names = [n for n in sorted(self.files) if n.startswith(flags.get("--prefix", ""))]
        return self.done(args, json.dumps([{"name": n, "properties": {"etag": self.etag(n), "contentLength": len(self.files[n])}}
                                           for n in names]))

    def download(self, args, flags):
        if flags["--name"] not in self.files:
            return subprocess.CompletedProcess(args, 3, "", "ErrorCode:BlobNotFound")
        Path(flags["--file"]).write_bytes(self.files[flags["--name"]])
        return self.done(args)

    def download_batch(self, args, flags):
        assert flags["--source"] == "library"
        for name, data in self.files.items():
            if fnmatch(name, flags.get("--pattern", "*")):
                path = Path(flags["--destination"]) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
        return self.done(args)

    def upload(self, args, flags):
        if self.before_upload:
            self.before_upload()
        name, known = flags["--name"], flags.get("--if-match")
        if flags.get("--if-none-match") == "*" and name in self.files:
            return subprocess.CompletedProcess(args, 1, "", "ErrorCode:BlobAlreadyExists")
        if known and (name not in self.files or known != self.etag(name)):
            return subprocess.CompletedProcess(args, 1, "", "ErrorCode:ConditionNotMet")
        assert known or flags.get("--if-none-match") == "*", "every upload says what it expects to replace"
        self.files[name] = Path(flags["--file"]).read_bytes()
        return self.done(args)


class RulesTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.az = FakeAz()
        self.enterContext(patch.dict(os.environ, {"COACH_LIBRARY": "teashop"}))
        self.enterContext(patch.object(Path, "home", return_value=self.home))
        self.enterContext(patch.object(rules.subprocess, "run", self.az.run))
        self.enterContext(patch.object(rules.shutil, "which", return_value="az"))

    def command(self, *args):
        output, errors = io.StringIO(), io.StringIO()
        with patch.object(sys, "argv", ["rules.py", *map(str, args)]), redirect_stdout(output), redirect_stderr(errors):
            code = rules.main()
        return code, output.getvalue(), errors.getvalue()

    def file(self, data):
        path = self.home / "draft.md"
        path.write_bytes(data)
        return path

    # list and cat

    def test_list_shows_name_size_and_version(self):
        self.az.files = {"tea/green.md": b"12345", "cake.md": b"1"}
        code, out, _ = self.command("list", "tea/")
        self.assertEqual(0, code)
        self.assertIn("tea/green.md", out)
        self.assertIn(self.az.etag("tea/green.md"), out)
        self.assertNotIn("cake", out)

    def test_cat_prints_the_text_and_leaves_no_file(self):
        self.az.files = {"tea.md": "Té verde\n".encode()}
        before = set(Path(tempfile.gettempdir()).iterdir())
        self.assertEqual((0, "Té verde\n"), self.command("cat", "tea.md")[:2])
        self.assertEqual(before, set(Path(tempfile.gettempdir()).iterdir()))

    def test_cat_says_when_there_is_no_such_file(self):
        code, out, errors = self.command("cat", "tea.md")
        self.assertEqual((1, ""), (code, out))
        self.assertIn("tea.md", errors)

    # put

    def test_put_adds_a_new_file(self):
        self.assertEqual(0, self.command("put", self.file(text()), "tea.md")[0])
        self.assertEqual(text(), self.az.files["tea.md"])

    def test_put_never_replaces_a_file_by_accident(self):
        self.az.files = {"tea.md": b"old"}
        code, _, errors = self.command("put", self.file(text()), "tea.md")
        self.assertEqual(1, code)
        self.assertIn("--over", errors)
        self.assertEqual(b"old", self.az.files["tea.md"])

    def test_put_replaces_the_version_that_was_read(self):
        self.az.files = {"tea.md": b"old"}
        self.assertEqual(0, self.command("put", self.file(text()), "tea.md", "--over", self.az.etag("tea.md"))[0])
        self.assertEqual(text(), self.az.files["tea.md"])

    def test_put_refuses_when_somebody_else_changed_it(self):
        self.az.files = {"tea.md": b"old"}
        known = self.az.etag("tea.md")
        self.az.before_upload = lambda: self.az.files.update({"tea.md": b"theirs"})
        code, _, errors = self.command("put", self.file(text()), "tea.md", "--over", known)
        self.assertEqual(1, code)
        self.assertIn("changed", errors)
        self.assertEqual(b"theirs", self.az.files["tea.md"])

    def test_put_refuses_unsafe_names(self):
        for name in ("../tea.md", "/tea.md", "a//b.md", "a\\b.md", ""):
            with self.subTest(name=name):
                self.assertEqual(1, self.command("put", self.file(text()), name)[0])
        self.assertEqual({}, self.az.files)

    # check

    def test_check_passes_and_shows_the_register(self):
        self.az.files = {"tea.md": text("IMG_1, IMG_2"), "photos/IMG_1.JPG": b"", "photos/IMG_2.PNG": b""}
        code, out, _ = self.command("check")
        self.assertEqual(0, code)
        self.assertRegex(out, r"\| IMG_1 \| tea\.md \| complete \|")
        self.assertRegex(out, r"\| IMG_2 \| tea\.md \| complete \|")

    def test_check_finds_what_is_wrong(self):
        cases = {
            "edition": {"tea.md": text(edition="10")},
            "header": {"tea.txt": b"Tea without a header\n"},
            "source": {"tea.md": b"---\nedition: 11\nread: 2026-12-31\nstatus: complete\n---\n"},
            "IMG_7": {"tea.md": text(), "photos/IMG_7.JPG": b""},
            "IMG_8": {"tea.md": text("IMG_8")},
            "status": {"tea.md": text(status="maybe")},
        }
        for word, files in cases.items():
            with self.subTest(word=word):
                self.az.files = files
                code, _, errors = self.command("check")
                self.assertEqual(1, code)
                self.assertIn(word, errors)

    def test_check_names_what_is_cut_off_but_passes(self):
        self.az.files = {"tea.md": text(status="cut off")}
        code, out, _ = self.command("check")
        self.assertEqual(0, code)
        self.assertIn("cut off", out)

    def test_check_leaves_lists_archive_and_register_alone(self):
        self.az.files = {"a/army-lists/mine.txt": b"x", "archive/old.txt": b"x", "register.md": b"x", "a/notes.json": b"{}",
                         "maps/one.png": b"x"}
        self.assertEqual(0, self.command("check")[0])

    def test_check_can_save_the_register(self):
        self.az.files = {"tea.md": text("IMG_1"), "photos/IMG_1.JPG": b"", "register.md": b"old"}
        self.assertEqual(0, self.command("check", "--save")[0])
        self.assertIn(b"| IMG_1 | tea.md |", self.az.files["register.md"])

    # settings and errors

    def test_reads_the_account_from_the_settings_file(self):
        settings = self.home / ".config" / "warhammer-coach" / "library.json"
        settings.parent.mkdir(parents=True)
        settings.write_text('{"account": "teashop"}', encoding="utf-8")
        with patch.dict(os.environ):
            del os.environ["COACH_LIBRARY"]
            self.assertEqual(0, self.command("list")[0])

    def test_says_what_to_do_without_settings_sign_in_or_cli(self):
        with patch.dict(os.environ):
            del os.environ["COACH_LIBRARY"]
            self.assertIn("library.json", self.command("list")[2])
        self.az.error = "Please run 'az login' to setup account."
        self.assertIn("az login", self.command("list")[2])
        with patch.object(rules.shutil, "which", return_value=None):
            self.assertIn("Azure CLI", self.command("list")[2])


if __name__ == "__main__":
    unittest.main()
