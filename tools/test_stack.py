"""Tests for stack startup with fake commands and no network."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


STACK = Path(__file__).resolve().parent / "stack.sh"
FAKE = """\
import json, os, sys
from pathlib import Path

name = Path(sys.argv[0]).name
args = sys.argv[1:]
with open(os.environ["CALLS"], "a") as log:
    log.write(name + " " + " ".join(args) + "\\n")
if name == "aspire" and args[0] == "run" and os.environ.get("FAIL_RUN"):
    sys.exit(1)
elif name == "lsof":
    port = next(arg.split(":")[-1] for arg in args if arg.startswith("-iTCP:"))
    ports = json.loads(Path(os.environ["PORTS"]).read_text())
    state_path = Path(os.environ["STATE"])
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    index = state.get(port, 0)
    state[port] = index + 1
    state_path.write_text(json.dumps(state))
    values = ports.get(port, [None])
    holders = values[min(index, len(values) - 1)]
    if not holders:
        sys.exit(1)
    for pid, program in holders:
        print(pid if "-t" in args else f"p{pid}\\nc{program}")
elif name == "ps":
    pid = args[args.index("-p") + 1]
    if pid == "456":
        print(os.environ["APPHOST"])
    else:
        print("unrelated process")
"""


class StackTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.tools = root / "tools"
        self.tools.mkdir()
        (root / "API").mkdir()
        (root / "e2e").mkdir()
        shutil.copyfile(STACK, self.tools / "stack.sh")
        bin_dir = root / "bin"
        bin_dir.mkdir()
        for name in ("aspire", "lsof", "curl", "npm", "sleep", "ps"):
            command = bin_dir / name
            command.write_text(f"#!{sys.executable}\n{FAKE}")
            command.chmod(0o755)
        self.calls = root / "calls"
        self.ports = root / "ports"
        self.env = {
            **os.environ,
            "PATH": str(bin_dir) + os.pathsep + os.environ["PATH"],
            "CALLS": str(self.calls),
            "PORTS": str(self.ports),
            "STATE": str(root / "state"),
            "APPHOST": str(root / "API/src/AppHost/bin/Debug/net10.0/AppHost"),
        }

    def run_stack(self, action, ports):
        self.ports.write_text(json.dumps(ports))
        result = subprocess.run(
            ["/bin/sh", self.tools / "stack.sh", action],
            env=self.env, text=True, capture_output=True, timeout=10,
        )
        return result, self.calls.read_text().splitlines()

    def test_free_ports_start_the_app(self):
        result, calls = self.run_stack("up", {})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(any(call.startswith("aspire run ") for call in calls))
        for port in ("5173", "15080", "20080"):
            self.assertTrue(any("-iTCP:" + port in call for call in calls))

    def test_ssh_port_reports_pipeline_without_starting(self):
        result, calls = self.run_stack("up", {"15080": [[[123, "ssh"]]]})
        self.assertEqual(result.returncode, 1)
        self.assertEqual(len(result.stderr.splitlines()), 1)
        for text in ("15080", "ssh", "pipeline", "wait"):
            self.assertIn(text, result.stderr)
        self.assertFalse(any(call.startswith("aspire run ") for call in calls))
        self.assertFalse(any(call.startswith("sleep ") for call in calls))

    def test_other_program_reports_remedy_without_starting(self):
        result, calls = self.run_stack("up", {"20080": [[[123, "nginx"]]]})
        self.assertEqual(result.returncode, 1)
        self.assertEqual(len(result.stderr.splitlines()), 1)
        for text in ("20080", "nginx", "stop", "tools/stack.sh down"):
            self.assertIn(text, result.stderr)
        self.assertFalse(any(call.startswith("aspire run ") for call in calls))

    def test_own_app_keeps_existing_up_behavior(self):
        ports = {
            "5173": [[[457, "dcp"]]],
            "15080": [[[457, "dcp"]]],
            "20080": [[[456, "AppHost"]]],
        }
        self.env["FAIL_RUN"] = "1"
        result, calls = self.run_stack("up", ports)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(any(call.startswith("aspire run ") for call in calls))

    def test_an_apphost_of_another_folder_is_a_stranger(self):
        result, calls = self.run_stack("up", {"20080": [[[123, "AppHost"]]]})
        self.assertEqual(result.returncode, 1)
        self.assertFalse(any(call.startswith("aspire run ") for call in calls))

    def test_e2e_waits_for_port_to_become_free(self):
        ports = {"5173": [[[456, "AppHost"]], [[123, "ssh"]], None]}
        result, calls = self.run_stack("e2e", ports)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sum(call.startswith("sleep ") for call in calls), 2)
        actions = [call.split()[1] for call in calls if call.startswith("aspire ")]
        self.assertEqual(actions, ["stop", "run", "stop"])
        self.assertTrue(any(call.startswith("npm test") for call in calls))

    def test_e2e_gives_up_after_ten_seconds_without_starting(self):
        result, calls = self.run_stack("e2e", {"5173": [[[123, "ssh"]]]})
        self.assertEqual(result.returncode, 1)
        self.assertIn("5173", result.stderr)
        self.assertEqual(sum(call.startswith("sleep ") for call in calls), 10)
        self.assertFalse(any(call.startswith("aspire run ") for call in calls))
        self.assertEqual(sum(call.startswith("aspire stop ") for call in calls), 1)
        self.assertFalse(any(call.startswith("npm ") for call in calls))


if __name__ == "__main__":
    unittest.main()
