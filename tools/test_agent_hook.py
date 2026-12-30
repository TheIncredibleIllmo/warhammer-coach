"""The commit check, run for real in a throwaway repository: python3 -m unittest discover tools"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / ".agents/hooks/agent_hook.py"
PRIVATE = (".env", "API/.env.local", ".env.production.local", "appsettings.Local.json",
           "API/src/Api/appsettings.Development.Local.json", "data/rules.txt", "photo.JPG")
PUBLIC = (".env.example", "appsettings.Development.json", "README.md", "src/environment.ts")


class CommitTests(unittest.TestCase):
    def commit_check(self, name):
        with tempfile.TemporaryDirectory() as folder:
            hook, file = Path(folder, ".agents/hooks/agent_hook.py"), Path(folder, name)
            hook.parent.mkdir(parents=True)
            shutil.copy(HOOK, hook)
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("x")
            subprocess.run(["git", "init", "-q"], cwd=folder, check=True)
            subprocess.run(["git", "add", "-f", "--", name], cwd=folder, check=True)
            return subprocess.run([sys.executable, hook, "git", "commit"], cwd=folder, capture_output=True, text=True)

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


if __name__ == "__main__":
    unittest.main()
