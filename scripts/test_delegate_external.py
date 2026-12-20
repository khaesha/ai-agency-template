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
                     models=None, free_only=None, stdout="", files=None,
                     binaries=(), create_skills=True, sleep_seconds=0, external_roles=None):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as home:
            root = Path(directory)
            role_dir = root / "agency" / "roles"
            role_dir.mkdir(parents=True)
            installed_script = root / "agency" / "delegate_external.py"
            shutil.copyfile(SCRIPT, installed_script)
            shutil.copytree(DELEGATION, root / "agency" / "delegation")
            config_path = root / "agency" / "delegation" / "runtime.json"
            config = json.loads(config_path.read_text())
            if external_roles is not None:
                config["external_roles"] = external_roles
            if models is not None:
                config["providers"][provider]["models"] = models
                config["providers"][provider]["roles"] = {}
            if free_only is not None:
                config["providers"][provider]["free_only"] = free_only
            if models is not None or free_only is not None or external_roles is not None:
                config_path.write_text(json.dumps(config))
            (role_dir / (role.upper() + ".md")).write_text("Role instructions\n")
            if create_skills:
                for relative in (
                    ".agents/skills/agency-orchestrate/SKILL.md",
                    ".agents/skills/agency-plan/SKILL.md",
                    ".agents/skills/agency-verify/SKILL.md",
                    "agency/skills/ponytail/SKILL.md",
                    "agency/skills/simple-english/SKILL.md",
                ):
                    path = root / relative
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text("Skill instructions\n")
            for relative, content in (files or {}).items():
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
            for name in binaries:
                extra = root / name
                extra.write_text("#!/usr/bin/env python3\n")
                extra.chmod(0o755)
            brief = root / "brief.txt"
            brief.write_text("Check the assigned change.\n")
            capture = root / "capture.txt"
            binary = root / ("command-code" if provider == "command-code" else "opencode")
            binary.write_text(
                "#!/usr/bin/env python3\n"
                "import json, os, sys\n"
                "open(os.environ['CAPTURE'], 'w').write(json.dumps({"
                "'argv': sys.argv[1:], 'cwd': os.getcwd(), "
                "'opencode_config': os.environ.get('OPENCODE_CONFIG_CONTENT')}))\n"
                f"sys.stdout.write({stdout!r})\n"
                "sys.stdout.flush()\n"
                + (f"import time\ntime.sleep({sleep_seconds})\n" if sleep_seconds else "")
                + f"sys.exit({exit_code})\n"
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
            python_link = root / "python3"
            python_link.symlink_to(sys.executable)
            env = dict(os.environ, HOME=home, PATH=str(root), CAPTURE=str(capture))
            env.pop("VIRTUAL_ENV", None)
            env.pop("OPENCODE_CONFIG_CONTENT", None)
            command = [sys.executable, str(installed_script), "--provider", provider, "--role", role,
                       "--brief", str(brief), *extra_args]
            if model:
                command.extend(["--model", model])
            result = subprocess.run(command, env=env, capture_output=True, text=True)
            actual = json.loads(capture.read_text()) if capture.exists() else None
            trace_path = root / "agency" / "runs" / "delegation-usage.jsonl"
            if actual is not None and trace_path.exists():
                actual["traces"] = [
                    json.loads(line) for line in trace_path.read_text().splitlines() if line.strip()
                ]
            return result, actual

    def test_command_code_read_only_role(self):
        result, actual = self.run_delegate(
            "command-code", "backend", "example-model",
            extra_args=("--tier", "standard", "--read-only"),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][:5], ["--print", "--permission-mode", "plan", "--model", "example-model"])
        self.assertEqual(actual["argv"][5:7], ["--effort", "low"])
        self.assertIn("agency/roles/BACKEND.md", actual["argv"][-1])
        self.assertIn("Check the assigned change.", actual["argv"][-1])

    def test_opencode_write_role(self):
        result, actual = self.run_delegate("opencode", "backend", extra_args=("--tier", "standard"),
                                           models={"standard": "standard-model", "advanced": "advanced-model"},
                                           free_only=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][0], "run")
        self.assertNotIn("--agent", actual["argv"])
        self.assertEqual(actual["argv"][1:3], ["--model", "standard-model"])
        self.assertIn("--standalone", actual["argv"])
        self.assertEqual(actual["argv"][3:5], ["--format", "json"])

    def test_advanced_model_route(self):
        result, actual = self.run_delegate("opencode", "backend", extra_args=("--tier", "advanced"),
                                           models={"standard": "standard-model", "advanced": "advanced-model"},
                                           free_only=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][1:3], ["--model", "advanced-model"])

    def test_draft_command_code_model_route(self):
        result, actual = self.run_delegate(
            "command-code", "frontend",
            extra_args=("--tier", "advanced", "--read-only"),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][3:5], ["--model", "minimax/minimax-m4"])
        self.assertEqual(actual["argv"][5:7], ["--effort", "medium"])

    def test_draft_opencode_model_route(self):
        result, actual = self.run_delegate("opencode", "backend", extra_args=("--tier", "standard"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][1:3], ["--model", "opencode/deepseek-v4.1-flash-free"])
        self.assertNotIn("--effort", actual["argv"])

    def test_role_routes_differ_within_same_tier(self):
        backend, backend_call = self.run_delegate("opencode", "backend", extra_args=("--tier", "standard"))
        frontend, frontend_call = self.run_delegate("opencode", "frontend", extra_args=("--tier", "standard"))
        self.assertEqual(backend.returncode, 0, backend.stderr)
        self.assertEqual(frontend.returncode, 0, frontend.stderr)
        self.assertEqual(backend_call["argv"][1:3], ["--model", "opencode/deepseek-v4.1-flash-free"])
        self.assertEqual(frontend_call["argv"][1:3], ["--model", "opencode/mimo-v2.6-flash-free"])

    def test_opencode_read_only_role(self):
        result, actual = self.run_delegate(
            "opencode", "backend", "opencode/test-free",
            extra_args=("--tier", "standard", "--read-only"),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(actual["argv"][:3], ["run", "--agent", "plan"])

    def test_disallowed_role_does_not_start_cli(self):
        result, actual = self.run_delegate("command-code", "planner", "example-model")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("not enabled for role planner", result.stderr)
        self.assertIsNone(actual)

    def test_explicit_read_only_for_frontend(self):
        result, actual = self.run_delegate("opencode", "frontend", "opencode/test-free",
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
                                           extra_args=("--tier", "standard"),
                                           external_roles=["planner"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("requires the advanced tier", result.stderr)
        self.assertIsNone(actual)

    def test_timeout_cannot_exceed_configured_maximum(self):
        result, actual = self.run_delegate(
            "opencode", "backend", "opencode/test-free",
            extra_args=("--tier", "standard", "--timeout", "1801"),
        )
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

    def test_external_roles_are_limited_to_backend_and_frontend(self):
        config = json.loads((DELEGATION / "runtime.json").read_text())
        self.assertEqual(config["external_roles"], ["backend", "frontend"])

    def test_command_code_routes_support_tier_effort(self):
        efforts = {
            "deepseek/deepseek-v4.1-flash": {"off", "low", "high", "max"},
            "gpt-6-luna": {"low", "medium", "high", "xhigh", "max"},
            "minimax/minimax-m4": {"low", "medium", "high", "xhigh", "max"},
            "minimaxai/minimax-m3": {"low", "medium", "high"},
            "qwen/qwen3.8-flash": {"low", "medium", "xhigh"},
            "claude-haiku-5-5": {"low", "medium", "high", "xhigh", "max"},
            "qwen/qwen3.8-max": {"low", "medium", "xhigh"},
            "xai/grok-4.5": {"low", "medium", "high"},
            "google/gemini-3.8-flash": {"low", "medium", "high"},
        }
        config = json.loads((DELEGATION / "runtime.json").read_text())
        routes = config["providers"]["command-code"]
        configured_efforts = routes["efforts"]
        for tier, model in [
            *routes["models"].items(),
            *(model for role in routes["roles"].values() for model in role.items()),
        ]:
            self.assertIn(model, efforts, model)
            self.assertIn(model, configured_efforts, f"missing static effort for {model}")
            self.assertIn(configured_efforts[model], efforts[model], f"{model} ({tier})")

    def test_external_prompt_scopes_role_context(self):
        result, actual = self.run_delegate(
            "command-code", "backend",
            extra_args=("--tier", "standard", "--read-only"),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        prompt = actual["argv"][-1]
        self.assertIn("agency/roles/BACKEND.md", prompt)
        self.assertIn("Do not load agency/WORKFLOW.md, README.md", prompt)
        self.assertNotIn("# AI Agency workflow", prompt)
        self.assertNotIn("## Optional external delegation", prompt)

    def test_command_code_uses_static_model_effort(self):
        cases = [
            ("backend", ("--tier", "standard", "--read-only"), "deepseek/deepseek-v4.1-flash", "low"),
            ("backend", ("--tier", "advanced", "--read-only"), "minimax/minimax-m4", "medium"),
            ("frontend", ("--tier", "standard", "--read-only"), "minimaxai/minimax-m3", "low"),
            ("frontend", ("--tier", "advanced", "--read-only"), "minimax/minimax-m4", "medium"),
        ]
        for role, extra_args, model, effort in cases:
            with self.subTest(role=role, extra_args=extra_args):
                result, actual = self.run_delegate("command-code", role, extra_args=extra_args)
                self.assertEqual(result.returncode, 0, result.stderr)
                index = actual["argv"].index("--model")
                self.assertEqual(actual["argv"][index + 1], model)
                index = actual["argv"].index("--effort")
                self.assertEqual(actual["argv"][index + 1], effort)

    def test_command_code_sets_turn_limit_by_tier(self):
        frontend, frontend_call = self.run_delegate(
            "command-code", "frontend", "example-model",
            extra_args=("--tier", "advanced", "--read-only"),
        )
        self.assertEqual(frontend.returncode, 0, frontend.stderr)
        self.assertEqual(frontend_call["argv"][7:9], ["--max-turns", "40"])
        backend, backend_call = self.run_delegate("command-code", "backend", "example-model",
                                                  extra_args=("--tier", "standard", "--allow-headless-writes"))
        self.assertEqual(backend.returncode, 0, backend.stderr)
        self.assertEqual(backend_call["argv"][6:8], ["--max-turns", "20"])

    def test_opencode_sets_step_limit_and_action_denials(self):
        result, actual = self.run_delegate("opencode", "backend", extra_args=("--tier", "standard"))
        self.assertEqual(result.returncode, 0, result.stderr)
        config = json.loads(actual["opencode_config"])
        for name in ("build", "plan"):
            agent = config["agents"][name]
            self.assertEqual(agent["steps"], 20)
            rules = agent["permissions"]
            self.assertIn({"action": "subagent", "resource": "*", "effect": "deny"}, rules)
            self.assertIn({"action": "external_directory", "resource": "*", "effect": "deny"}, rules)
            self.assertIn({"action": "shell", "resource": "npm install*", "effect": "deny"}, rules)
            self.assertIn({"action": "edit", "resource": "*package.json", "effect": "deny"}, rules)
            self.assertIn({"action": "edit", "resource": ".commandcode/*", "effect": "deny"}, rules)

    def test_opencode_advanced_sets_higher_step_limit(self):
        result, actual = self.run_delegate("opencode", "backend", extra_args=("--tier", "advanced"))
        self.assertEqual(result.returncode, 0, result.stderr)
        config = json.loads(actual["opencode_config"])
        self.assertEqual(config["agents"]["plan"]["steps"], 40)

    def test_command_code_turn_limit_reports_incomplete(self):
        result, _ = self.run_delegate(
            "command-code", "backend", "example-model",
            extra_args=("--tier", "standard", "--read-only"), exit_code=8,
        )
        self.assertEqual(result.returncode, 8)
        self.assertIn("incomplete", result.stderr)

    def test_trace_records_assignment(self):
        result, actual = self.run_delegate(
            "command-code", "backend", "example-model",
            extra_args=("--tier", "advanced", "--read-only"),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        trace = actual["traces"][-1]
        self.assertEqual(trace["provider"], "command-code")
        self.assertEqual(trace["role"], "backend")
        self.assertEqual(trace["tier"], "advanced")
        self.assertEqual(trace["model"], "example-model")
        self.assertTrue(trace["read_only"])
        self.assertEqual(trace["timeout_seconds"], 1200)
        self.assertEqual(trace["limits"], {"max_turns": 40})
        self.assertEqual(trace["status"], "completed")
        self.assertFalse(trace["limit_reached"])
        self.assertEqual(trace["exit_code"], 0)
        self.assertGreaterEqual(trace["duration_seconds"], 0)

    def test_trace_marks_limit_status(self):
        result, actual = self.run_delegate(
            "command-code", "backend", "example-model",
            extra_args=("--tier", "standard", "--read-only"), exit_code=8,
        )
        self.assertEqual(result.returncode, 8)
        trace = actual["traces"][-1]
        self.assertEqual(trace["status"], "limit")
        self.assertTrue(trace["limit_reached"])

    def test_command_code_json_output_is_parsed_into_trace(self):
        output = "\n".join([
            json.dumps({"type": "event", "event": {
                "type": "tool_running", "toolCallId": "t1", "toolName": "read_file",
            }}),
            json.dumps({"type": "result", "subtype": "success", "stopReason": "end_turn",
                        "usage": {"input_tokens": 10, "output_tokens": 5},
                        "durationMs": 12, "finalText": "Fixed the bug."}),
        ]) + "\n"
        result, actual = self.run_delegate(
            "command-code", "backend", "example-model",
            extra_args=("--tier", "advanced", "--read-only"), stdout=output,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "Fixed the bug.")
        trace = actual["traces"][-1]
        self.assertEqual(trace["stop_reason"], "end_turn")
        self.assertEqual(trace["subtype"], "success")
        self.assertEqual(trace["tool_calls"], 1)
        self.assertEqual(trace["usage"], {"input_tokens": 10, "output_tokens": 5})
        self.assertEqual(trace["summary"], "Fixed the bug.")

    def test_opencode_json_output_is_parsed_into_trace(self):
        output = "\n".join([
            json.dumps({"type": "step_start"}),
            json.dumps({"type": "tool_use", "part": {"type": "tool"}}),
            json.dumps({"type": "step_finish", "part": {
                "type": "step-finish", "reason": "tool-calls", "cost": 0,
                "tokens": {"input": 10, "output": 2, "reasoning": 0, "cache": {"read": 1, "write": 0}},
            }}),
            json.dumps({"type": "text", "part": {"type": "text", "text": "DONE"}}),
            json.dumps({"type": "step_finish", "part": {
                "type": "step-finish", "reason": "stop", "cost": 0,
                "tokens": {"input": 5, "output": 1, "reasoning": 0, "cache": {"read": 0, "write": 0}},
            }}),
        ]) + "\n"
        result, actual = self.run_delegate("opencode", "backend", extra_args=("--tier", "standard"), stdout=output)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "DONE")
        trace = actual["traces"][-1]
        self.assertEqual(trace["requests"], 2)
        self.assertEqual(trace["tool_calls"], 1)
        self.assertEqual(trace["stop_reason"], "stop")
        self.assertEqual(trace["usage"], {
            "input": 15, "output": 3, "reasoning": 0, "cache_read": 1, "cache_write": 0, "cost": 0,
        })
        self.assertEqual(trace["summary"], "DONE")

    def test_opencode_error_event_is_traced(self):
        output = json.dumps({
            "type": "error",
            "error": {"type": "provider.no-route", "message": "Model unavailable: x"},
        }) + "\n"
        result, actual = self.run_delegate("opencode", "backend", extra_args=("--tier", "standard"),
                                           exit_code=1, stdout=output)
        self.assertEqual(result.returncode, 1)
        trace = actual["traces"][-1]
        self.assertEqual(trace["status"], "failed")
        self.assertEqual(trace["error"], "Model unavailable: x")

    def test_opencode_timeout_records_partial_output(self):
        output = "\n".join([
            json.dumps({"type": "step_start"}),
            json.dumps({"type": "tool_use", "part": {"type": "tool"}}),
            json.dumps({"type": "step_finish", "part": {
                "type": "step-finish", "reason": "tool-calls", "cost": 0,
                "tokens": {"input": 10, "output": 2, "reasoning": 1, "cache": {"read": 3, "write": 0}},
            }}),
            json.dumps({"type": "text", "part": {"type": "text", "text": "Partial progress."}}),
        ]) + "\n"
        result, actual = self.run_delegate(
            "opencode", "backend", extra_args=("--tier", "standard", "--timeout", "1"),
            stdout=output, sleep_seconds=5,
        )
        self.assertEqual(result.returncode, 124)
        self.assertIn("exceeded the 1-second timeout", result.stderr)
        trace = actual["traces"][-1]
        self.assertEqual(trace["status"], "timeout")
        self.assertEqual(trace["exit_code"], 124)
        self.assertEqual(trace["requests"], 1)
        self.assertEqual(trace["tool_calls"], 1)
        self.assertEqual(trace["usage"], {
            "input": 10, "output": 2, "reasoning": 1, "cache_read": 3, "cache_write": 0, "cost": 0,
        })
        self.assertEqual(trace["summary"], "Partial progress.")

    def test_preflight_reports_ok_with_skills_and_cli(self):
        result, actual = self.run_delegate("opencode", "explorer", extra_args=("--preflight",))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIsNone(actual)
        report = json.loads(result.stdout)
        self.assertTrue(report["ok"])
        self.assertTrue(report["skills"]["ok"])
        self.assertTrue(report["command"]["installed"])
        self.assertFalse(report["codegraph"]["available"])

    def test_missing_skills_block_dispatch(self):
        result, actual = self.run_delegate(
            "opencode", "backend", extra_args=("--tier", "standard"), create_skills=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Missing AI Agency skill files", result.stderr)
        self.assertIsNone(actual)

    def test_preflight_reports_missing_dependencies(self):
        result, actual = self.run_delegate(
            "opencode", "backend", extra_args=("--tier", "standard", "--preflight"),
            files={"package.json": json.dumps({"dependencies": {"left-pad": "1.0.0"}})},
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIsNone(actual)
        report = json.loads(result.stdout)
        self.assertFalse(report["dependencies"]["ok"])
        self.assertEqual(report["dependencies"]["missing"], ["package.json (no node_modules)"])

    def test_preflight_detects_installed_node_dependencies(self):
        result, _ = self.run_delegate(
            "opencode", "backend", extra_args=("--tier", "standard", "--preflight"),
            files={"package.json": json.dumps({"dependencies": {"left-pad": "1.0.0"}}),
                   "node_modules/.keep": ""},
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertTrue(report["dependencies"]["ok"])

    def test_preflight_gates_codegraph_on_directory_and_cli(self):
        result, _ = self.run_delegate(
            "opencode", "explorer", extra_args=("--preflight",),
            files={".codegraph/index": "data"},
        )
        report = json.loads(result.stdout)
        self.assertTrue(report["codegraph"]["present"])
        self.assertFalse(report["codegraph"]["cli"])
        self.assertFalse(report["codegraph"]["available"])
        result, _ = self.run_delegate(
            "opencode", "explorer", extra_args=("--preflight",),
            files={".codegraph/index": "data"}, binaries=("codegraph",),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertTrue(report["codegraph"]["available"])

    def test_preflight_accepts_provider_mcp_for_codegraph(self):
        result, _ = self.run_delegate(
            "command-code", "explorer", extra_args=("--preflight",),
            files={".codegraph/index": "data",
                   ".mcp.json": json.dumps({"mcpServers": {"codegraph": {}}})},
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertTrue(report["codegraph"]["present"])
        self.assertTrue(report["codegraph"]["mcp"])
        self.assertTrue(report["codegraph"]["available"])

    def test_preflight_warning_is_recorded_in_prompt_and_trace(self):
        result, actual = self.run_delegate(
            "opencode", "backend", extra_args=("--tier", "standard"),
            files={"package.json": json.dumps({"dependencies": {"left-pad": "1.0.0"}})},
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Preflight warning", result.stderr)
        self.assertFalse(actual["traces"][-1]["environment"]["dependencies"]["ok"])
        self.assertIn("Project dependencies: missing", actual["argv"][-1])


if __name__ == "__main__":
    unittest.main()
