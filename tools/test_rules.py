"""Tests for rules transfer with invented files and a fake Tailscale."""
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

if __package__:
    from . import rules
else:
    import rules


OLDER = "2026-12-28T12:00:00+00:00"
NEWER = "2026-12-29T12:00:00+00:00"


class RulesTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.downloads = self.home / "Downloads"
        self.downloads.mkdir()
        self.root = self.home / "rules"
        self.package_count = 0
        self.enterContext(patch.dict(os.environ, {"COACH_RULES": str(self.root)}))
        self.enterContext(patch.object(Path, "home", return_value=self.home))

    def command(self, *args):
        output = io.StringIO()
        errors = io.StringIO()
        with patch.object(sys, "argv", ["rules.py", *map(str, args)]), redirect_stdout(output), redirect_stderr(errors):
            code = rules.main()
        return code, output.getvalue(), errors.getvalue()

    def write(self, name, contents):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(contents)

    def package(self, made, contents):
        suffix = f" ({self.package_count})" if self.package_count else ""
        self.package_count += 1
        archive = self.downloads / f"40k-core-rules-text{suffix}.zip"
        hashes = {name: hashlib.sha256(data).hexdigest() for name, data in contents.items()}
        with ZipFile(archive, "w") as package:
            for name, data in contents.items():
                package.writestr(name, data)
            package.writestr("manifest.json", json.dumps({"made": made, "files": hashes}))
        return archive

    def test_folder_uses_override_or_home_downloads(self):
        self.assertEqual(rules.folder(), self.root)
        del os.environ["COACH_RULES"]
        self.assertEqual(rules.folder(), self.downloads / "40k-core-rules-text")

    def test_pack_relative_paths_hashes_utc_and_exclusions(self):
        self.write("nested/one.txt", b"alpha")
        self.write("two.txt", b"beta")
        self.write("nested/.DS_Store", b"skip")
        self.write("nested/one.bak.txt", b"skip")
        self.write(".version", b"skip")
        archive = self.home / "rules.zip"
        self.assertEqual(self.command("pack", archive)[0], 0)
        with ZipFile(archive) as package:
            self.assertCountEqual(package.namelist(), ["nested/one.txt", "two.txt", "manifest.json"])
            manifest = json.loads(package.read("manifest.json"))
            self.assertEqual(datetime.fromisoformat(manifest["made"]).utcoffset(), timedelta(0))
            self.assertEqual(manifest["files"], {
                "nested/one.txt": hashlib.sha256(b"alpha").hexdigest(),
                "two.txt": hashlib.sha256(b"beta").hexdigest(),
            })
            self.assertEqual(package.read("nested/one.txt"), b"alpha")

    def test_pack_refuses_missing_and_empty_folders(self):
        archive = self.home / "rules.zip"
        code, _, errors = self.command("pack", archive)
        self.assertEqual(code, 1)
        self.assertIn("missing", errors)
        self.write(".DS_Store", b"skip")
        code, _, errors = self.command("pack", archive)
        self.assertEqual(code, 1)
        self.assertIn("empty", errors)
        self.assertFalse(archive.exists())

    def test_send_uses_tailscale_and_passes_on_exit_code(self):
        self.write("one.txt", b"alpha")

        def fake_tailscale(args):
            self.assertEqual(args[:3], [executable, "file", "cp"])
            archive = Path(args[3])
            self.assertEqual(archive.name, "40k-core-rules-text.zip")
            self.assertEqual(args[4:], ["windows:"])
            with ZipFile(archive) as package:
                self.assertEqual(package.read("one.txt"), b"alpha")
            print("device unavailable", file=sys.stderr)
            return subprocess.CompletedProcess(args, 42)

        fallback = "/Applications/Tailscale.app/Contents/MacOS/Tailscale"
        for found in ("fake-tailscale", None):
            with self.subTest(found=found):
                executable = found or fallback
                with patch.object(rules.shutil, "which", return_value=found) as which:
                    with patch.object(rules.subprocess, "run", side_effect=fake_tailscale) as run:
                        code, _, errors = self.command("send", "windows")
                which.assert_called_once_with("tailscale")
                self.assertEqual(code, 42)
                self.assertIn("device unavailable", errors)
                self.assertFalse(Path(run.call_args.args[0][3]).exists())

    def test_unpack_without_a_package_reports_success(self):
        code, output, _ = self.command("unpack")
        self.assertEqual(code, 0)
        self.assertIn("No rules package", output)
        self.assertFalse(self.root.exists())

    def test_unpack_uses_manifest_time_and_keeps_equal_or_newer_version(self):
        newest = self.package(NEWER, {"nested/one.txt": b"new"})
        self.package(OLDER, {"nested/one.txt": b"old"})
        self.assertEqual(self.command("unpack")[0], 0)
        self.assertEqual((self.root / "nested/one.txt").read_bytes(), b"new")
        self.write("nested/one.txt", b"local edit")
        self.assertEqual(self.command("unpack")[0], 0)
        self.assertEqual((self.root / "nested/one.txt").read_bytes(), b"local edit")
        newest.unlink()
        self.assertEqual(self.command("unpack", "--replace")[0], 0)
        self.assertEqual((self.root / "nested/one.txt").read_bytes(), b"local edit")

    def test_unpack_replaces_changes_and_removes_only_obsolete_package_files(self):
        self.package(OLDER, {"nested/gone.txt": b"gone", "one.txt": b"old"})
        self.assertEqual(self.command("unpack")[0], 0)
        self.write("nested/own.txt", b"keep")
        self.package(NEWER, {"one.txt": b"new", "two.txt": b"added"})
        original_replace = Path.replace
        replacements = []

        def record_replace(source, destination):
            replacements.append((source, destination))
            return original_replace(source, destination)

        with patch.object(Path, "replace", record_replace):
            self.assertEqual(self.command("unpack")[0], 0)
        self.assertFalse((self.root / "nested/gone.txt").exists())
        self.assertEqual((self.root / "nested/own.txt").read_bytes(), b"keep")
        self.assertEqual((self.root / "one.txt").read_bytes(), b"new")
        self.assertEqual((self.root / "two.txt").read_bytes(), b"added")
        self.assertEqual({destination.name for _, destination in replacements}, {"one.txt", "two.txt", ".version"})
        for source, destination in replacements:
            self.assertEqual(source.parent, destination.parent)
            self.assertNotEqual(source, destination)

    def test_unpack_validates_all_hashes_before_changes(self):
        self.package(OLDER, {"one.txt": b"old", "gone.txt": b"keep"})
        self.assertEqual(self.command("unpack")[0], 0)
        marker = (self.root / ".version").read_bytes()
        with ZipFile(self.downloads / "40k-core-rules-text (1).zip", "w") as package:
            package.writestr("one.txt", b"new")
            package.writestr("two.txt", b"bad")
            package.writestr("manifest.json", json.dumps({
                "made": NEWER,
                "files": {"one.txt": hashlib.sha256(b"new").hexdigest(), "two.txt": "0" * 64},
            }))
        code, _, errors = self.command("unpack")
        self.assertEqual(code, 0)
        self.assertIn("Ignoring", errors)
        self.assertIn("hash mismatch", errors)
        self.assertEqual((self.root / "one.txt").read_bytes(), b"old")
        self.assertEqual((self.root / "gone.txt").read_bytes(), b"keep")
        self.assertFalse((self.root / "two.txt").exists())
        self.assertEqual((self.root / ".version").read_bytes(), marker)

    def test_unpack_preserves_a_local_file_at_an_incoming_path(self):
        self.package(OLDER, {"one.txt": b"old"})
        self.assertEqual(self.command("unpack")[0], 0)
        self.write("own.txt", b"local")
        self.package(NEWER, {"own.txt": b"incoming"})
        code, _, errors = self.command("unpack")
        self.assertEqual(code, 1)
        self.assertIn("local file blocks destination", errors)
        self.assertEqual((self.root / "own.txt").read_bytes(), b"local")
        self.assertEqual((self.root / "one.txt").read_bytes(), b"old")

    def test_unpack_keeps_local_ownership_when_existing_content_matches(self):
        self.write("own.txt", b"same")
        self.package(OLDER, {"own.txt": b"same"})
        self.assertEqual(self.command("unpack", "--replace")[0], 0)
        self.package(NEWER, {"one.txt": b"new"})
        self.assertEqual(self.command("unpack")[0], 0)
        self.assertEqual((self.root / "own.txt").read_bytes(), b"same")

    def test_unpack_updates_paths_that_switch_between_files_and_directories(self):
        self.package(OLDER, {"one/nested/old.txt": b"old", "two": b"old"})
        self.assertEqual(self.command("unpack")[0], 0)
        self.package(NEWER, {"one": b"new", "two/nested/new.txt": b"new"})
        self.assertEqual(self.command("unpack")[0], 0)
        self.assertEqual((self.root / "one").read_bytes(), b"new")
        self.assertEqual((self.root / "two/nested/new.txt").read_bytes(), b"new")

    def test_unpack_ignores_broken_zip_and_uses_valid_package(self):
        self.package(OLDER, {"one.txt": b"valid"})
        (self.downloads / "40k-core-rules-text (1).zip").write_bytes(b"broken")
        code, _, errors = self.command("unpack")
        self.assertEqual(code, 0)
        self.assertIn("Ignoring", errors)
        self.assertEqual((self.root / "one.txt").read_bytes(), b"valid")

    def test_unpack_rejects_unsafe_paths(self):
        for name in ("/outside.txt", "C:/outside.txt", "C:outside.txt", "nested/../outside.txt", r"nested\..\outside.txt"):
            with self.subTest(name=name):
                self.package(NEWER, {name: b"bad"})
                code, _, errors = self.command("unpack")
                self.assertEqual(code, 0)
                self.assertIn("unsafe path", errors)
                self.assertFalse(self.root.exists())

    def test_unpack_refuses_unversioned_work_unless_replaced(self):
        self.write("one.txt", b"master")
        self.write("own.txt", b"keep")
        self.package(NEWER, {"one.txt": b"incoming"})
        code, _, errors = self.command("unpack")
        self.assertEqual(code, 1)
        self.assertIn("--replace", errors)
        self.assertEqual((self.root / "one.txt").read_bytes(), b"master")
        self.assertFalse((self.root / ".version").exists())
        self.assertEqual(self.command("unpack", "--replace")[0], 0)
        self.assertEqual((self.root / "one.txt").read_bytes(), b"incoming")
        self.assertEqual((self.root / "own.txt").read_bytes(), b"keep")

    def test_status_shows_folder_file_count_and_made(self):
        self.package(NEWER, {"one.txt": b"one", "nested/two.txt": b"two"})
        self.assertEqual(self.command("unpack")[0], 0)
        self.write("own.txt", b"keep")
        code, output, _ = self.command("status")
        self.assertEqual(code, 0)
        self.assertEqual(output.splitlines(), [str(self.root), "Files: 3", f"Made: {NEWER}"])


if __name__ == "__main__":
    unittest.main()
