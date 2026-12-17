"""Validate one role assignment and dispatch it through a selected adapter."""

import argparse
from pathlib import Path
import shutil
import subprocess

from .adapters import command_code, opencode
from .runtime import resolve


ROLES = {
    "explorer", "planner", "backend", "frontend", "devops",
    "technical-writer", "code-reviewer", "qa", "security-audit",
}
READ_ONLY_ROLES = {"explorer", "planner", "code-reviewer", "security-audit"}
ADAPTERS = {"command-code": command_code, "opencode": opencode}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=ADAPTERS, required=True)
    parser.add_argument("--role", choices=sorted(ROLES), required=True)
    parser.add_argument("--brief", type=Path, required=True, help="UTF-8 assignment brief")
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parent.parent.parent)
    parser.add_argument("--model", help="Optional provider-specific model ID")
    parser.add_argument("--tier", choices=("standard", "advanced"), help="Required for roles with both tiers")
    parser.add_argument("--read-only", action="store_true", help="Use the provider's plan mode")
    parser.add_argument(
        "--allow-headless-writes", action="store_true",
        help="Enable Command Code's --yolo flag for a writable headless assignment",
    )
    parser.add_argument("--timeout", type=int, help="Seconds, up to the configured maximum")
    args = parser.parse_args()
    adapter = ADAPTERS[args.provider]
    read_only = args.read_only or args.role in READ_ONLY_ROLES
    try:
        adapter.validate(read_only, args.allow_headless_writes)
    except ValueError as error:
        parser.error(str(error))

    project = args.project.resolve()
    try:
        tier, model, timeout = resolve(
            project / "agency" / "delegation" / "runtime.json",
            args.provider, args.role, args.tier, args.model, args.timeout,
        )
    except ValueError as error:
        parser.error(str(error))
    role_file = project / "agency" / "roles" / (args.role.upper() + ".md")
    if not role_file.is_file():
        parser.error(f"Missing AI Agency role file: {role_file}")
    try:
        brief = args.brief.read_text(encoding="utf-8").strip()
    except OSError as error:
        parser.error(str(error))
    if not brief:
        parser.error("The assignment brief is empty")

    binary = shutil.which(adapter.BINARY)
    if binary is None:
        parser.error(f"{adapter.BINARY} is not installed or not on PATH")

    prompt = (
        f"You are the AI Agency {args.role} specialist ({tier} tier). Read and follow "
        f"{role_file.relative_to(project)} and the relevant project instructions. "
        "Work only on the assignment below. Do not dispatch other agents. "
        "Return the outcome, changed paths, commands and results, and any blockers. "
        "Do not advance the Agency run or edit its records; the Orchestrator owns them.\n\n"
        f"Assignment:\n{brief}\n"
    )
    command = adapter.build_command(binary, prompt, model, read_only, tier)
    try:
        result = adapter.run(command, project, timeout, args.allow_headless_writes)
    except subprocess.TimeoutExpired:
        parser.exit(124, f"{args.provider} exceeded the {timeout}-second timeout\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Could not start {args.provider}: {error}\n")
    return result.returncode
