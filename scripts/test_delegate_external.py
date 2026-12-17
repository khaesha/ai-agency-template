"""Focused tests for external CLI dispatch without contacting a provider."""

import os
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parent.parent / "agency" / "delegate_external.py"
DELEGATION = SCRIPT.parent / "delegation"


class DelegateExternalTests(unittest.TestCase):
    def run_delegate(self, provider, role, model=None, extra_args=(), exit_code=0):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            role_dir = root / "agency" / "roles"
            role_dir.mkdir(parents=True)
            installed_script = root / "agency" / "delegate_external.py"
            shutil.copyfile(SCRIPT, installed_script)
            shutil.copytree(DELEGATION, root / "agency" / "delegation")
            (role_dir / (role.upper() + ".md")).write_text("Role instructions\n")
            brief = root / "brief.txt"
            brief.write_text("Check the assigned change.\n")
            capture = root / "capture.txt"
            binary = root / ("command-code" if provider == "command-code" else "opencode")
            binary.write_text(
                "#!/usr/bin/env python3\n"
                "import json, os, sys\n"
                "open(os.environ['CAPTURE'], 'w').write(json.dumps({'argv': sys.argv[1:], 'cwd': os.getcwd()}))\n"
                f"sys.exit({exit_code})\n"
            )
            binary.chmod(0o755)
            sandbox = root / "sandbox-exec"
            sandbox.write_text(
                "#!/usr/bin/env python3\n"
                "import os, sys\n"
                "assert sys.argv[1] == '-f'\n"
                "assert os.path.isfile(sys.argv[2])\n"
                "os.execv(sys.argv[3], sys.argv[3:])\n"
            )
            sandbox.chmod(0o755)
            env = dict(os.environ, PATH=str(root) + os.pathsep + os.environ.get("PATH", ""), CAPTURE=str(capture))
            command = [sys.executable, str(installed_script), "--provider", provider, "--role", role,
                       "--brief", str(brief), *extra_args]
            if model:
                command.extend(["--model", model])
            result = subprocess.run(command, env=env, capture_output=True, text=True)
            return result, json.loads(capture.read_text()) if capture.exists() else None

    def test_command_code_read_only_role(self):
        result, actual = self.run_delegate("command-code", "code-reviewer", "example-model")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][:5], ["--print", "--permission-mode", "plan", "--model", "example-model"])
        self.assertIn("agency/roles/CODE-REVIEWER.md", actual["argv"][-1])
        self.assertIn("Check the assigned change.", actual["argv"][-1])

    def test_opencode_write_role(self):
        result, actual = self.run_delegate("opencode", "backend")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][0], "run")
        self.assertNotIn("--agent", actual["argv"])

    def test_opencode_read_only_role(self):
        result, actual = self.run_delegate("opencode", "explorer")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][:3], ["run", "--agent", "plan"])

    def test_planner_uses_read_only_external_route(self):
        result, actual = self.run_delegate("command-code", "planner")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][:3], ["--print", "--permission-mode", "plan"])

    def test_explicit_read_only_for_qa(self):
        result, actual = self.run_delegate("opencode", "qa", extra_args=("--read-only",))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][:3], ["run", "--agent", "plan"])

    def test_provider_failure_is_returned(self):
        result, _ = self.run_delegate("opencode", "backend", exit_code=7)
        self.assertEqual(result.returncode, 7)

    @unittest.skipUnless(sys.platform == "darwin", "Command Code sandbox uses macOS")
    def test_command_code_headless_writes_are_explicit(self):
        result, actual = self.run_delegate("command-code", "backend", extra_args=("--allow-headless-writes",))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][0:2], ["--print", "--yolo"])

    def test_command_code_write_without_flag_does_not_start_cli(self):
        result, actual = self.run_delegate("command-code", "backend")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--allow-headless-writes", result.stderr)
        self.assertIsNone(actual)


if __name__ == "__main__":
    unittest.main()
