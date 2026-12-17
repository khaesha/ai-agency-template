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
    def run_delegate(self, provider, role, model=None, extra_args=(), exit_code=0,
                     models=None, free_only=None):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            role_dir = root / "agency" / "roles"
            role_dir.mkdir(parents=True)
            installed_script = root / "agency" / "delegate_external.py"
            shutil.copyfile(SCRIPT, installed_script)
            shutil.copytree(DELEGATION, root / "agency" / "delegation")
            config_path = root / "agency" / "delegation" / "runtime.json"
            config = json.loads(config_path.read_text())
            if models is not None:
                config["providers"][provider]["models"] = models
                config["providers"][provider]["roles"] = {}
            if free_only is not None:
                config["providers"][provider]["free_only"] = free_only
            if models is not None or free_only is not None:
                config_path.write_text(json.dumps(config))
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
        self.assertEqual(actual["argv"][5:7], ["--effort", "medium"])
        self.assertIn("agency/roles/CODE-REVIEWER.md", actual["argv"][-1])
        self.assertIn("Check the assigned change.", actual["argv"][-1])

    def test_opencode_write_role(self):
        result, actual = self.run_delegate("opencode", "backend", extra_args=("--tier", "standard"),
                                           models={"standard": "standard-model", "advanced": "advanced-model"},
                                           free_only=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][0], "run")
        self.assertNotIn("--agent", actual["argv"])
        self.assertEqual(actual["argv"][1:3], ["--model", "standard-model"])

    def test_advanced_model_route(self):
        result, actual = self.run_delegate("opencode", "backend", extra_args=("--tier", "advanced"),
                                           models={"standard": "standard-model", "advanced": "advanced-model"},
                                           free_only=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][1:3], ["--model", "advanced-model"])

    def test_draft_command_code_model_route(self):
        result, actual = self.run_delegate("command-code", "planner")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][3:5], ["--model", "zai-org/glm-5.3"])
        self.assertEqual(actual["argv"][5:7], ["--effort", "medium"])

    def test_draft_opencode_model_route(self):
        result, actual = self.run_delegate("opencode", "backend", extra_args=("--tier", "standard"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][1:3], ["--model", "opencode/deepseek-v4.1-flash-free"])
        self.assertNotIn("--effort", actual["argv"])

    def test_role_routes_differ_within_same_tier(self):
        planner, planner_call = self.run_delegate("opencode", "planner")
        reviewer, reviewer_call = self.run_delegate("opencode", "security-audit")
        self.assertEqual(planner.returncode, 0, planner.stderr)
        self.assertEqual(reviewer.returncode, 0, reviewer.stderr)
        self.assertEqual(planner_call["argv"][3:5], ["--model", "opencode/hy4-flash-free"])
        self.assertEqual(reviewer_call["argv"][3:5], ["--model", "opencode/deepseek-v4.1-flash-free"])

    def test_opencode_read_only_role(self):
        result, actual = self.run_delegate("opencode", "explorer", "opencode/test-free")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][:3], ["run", "--agent", "plan"])

    def test_planner_uses_read_only_external_route(self):
        result, actual = self.run_delegate("command-code", "planner", "example-model")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][:3], ["--print", "--permission-mode", "plan"])

    def test_explicit_read_only_for_qa(self):
        result, actual = self.run_delegate("opencode", "qa", "opencode/test-free",
                                           extra_args=("--tier", "standard", "--read-only"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][:3], ["run", "--agent", "plan"])

    def test_provider_failure_is_returned(self):
        result, _ = self.run_delegate("opencode", "backend", "opencode/test-free",
                                      extra_args=("--tier", "standard"), exit_code=7)
        self.assertEqual(result.returncode, 7)

    @unittest.skipUnless(sys.platform == "darwin", "Command Code sandbox uses macOS")
    def test_command_code_headless_writes_are_explicit(self):
        result, actual = self.run_delegate("command-code", "backend", "example-model",
                                           extra_args=("--tier", "standard", "--allow-headless-writes"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][0:2], ["--print", "--yolo"])
        self.assertEqual(actual["argv"][4:6], ["--effort", "low"])

    def test_command_code_write_without_flag_does_not_start_cli(self):
        result, actual = self.run_delegate("command-code", "backend", "example-model",
                                           extra_args=("--tier", "standard"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--allow-headless-writes", result.stderr)
        self.assertIsNone(actual)

    def test_missing_tier_does_not_start_cli(self):
        result, actual = self.run_delegate("opencode", "backend", "opencode/test-free")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--tier is required", result.stderr)
        self.assertIsNone(actual)

    def test_missing_model_does_not_start_cli(self):
        result, actual = self.run_delegate("opencode", "backend", extra_args=("--tier", "standard"),
                                           models={"standard": None, "advanced": None})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("No standard model configured", result.stderr)
        self.assertIsNone(actual)

    def test_fixed_role_rejects_wrong_tier(self):
        result, actual = self.run_delegate("opencode", "planner", "opencode/test-free",
                                           extra_args=("--tier", "standard"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("requires the advanced tier", result.stderr)
        self.assertIsNone(actual)

    def test_timeout_cannot_exceed_configured_maximum(self):
        result, actual = self.run_delegate("opencode", "explorer", "opencode/test-free",
                                           extra_args=("--timeout", "1801"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("between 1 and 1800", result.stderr)
        self.assertIsNone(actual)

    def test_opencode_rejects_paid_model_override(self):
        result, actual = self.run_delegate("opencode", "backend", "opencode/gpt-6.2-sol",
                                           extra_args=("--tier", "standard"))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("free models only", result.stderr)
        self.assertIsNone(actual)

    def test_opencode_routes_are_all_free(self):
        config = json.loads((DELEGATION / "runtime.json").read_text())
        routes = config["providers"]["opencode"]
        for model in [*routes["models"].values(), *(model for role in routes["roles"].values()
                                                     for model in role.values())]:
            self.assertTrue(model.startswith("opencode/") and model.endswith("-free"), model)


if __name__ == "__main__":
    unittest.main()
