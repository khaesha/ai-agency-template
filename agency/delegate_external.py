"""Run one explicitly selected AI Agency role assignment in an external CLI."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROLES = {
    "explorer", "planner", "backend", "frontend", "devops",
    "technical-writer", "code-reviewer", "qa", "security-audit",
}
COMMANDS = {"command-code": "command-code", "opencode": "opencode"}
READ_ONLY_ROLES = {"explorer", "planner", "code-reviewer", "security-audit"}


def sandboxed_command(command, project):
    """Wrap a writable Command Code invocation in a macOS file-access sandbox."""
    if sys.platform != "darwin":
        raise ValueError("Writable Command Code headless runs require a supported OS sandbox")
    sandbox = shutil.which("sandbox-exec")
    if sandbox is None:
        raise ValueError("sandbox-exec is required for writable Command Code headless runs")
    home = Path.home().resolve()
    if project == home or project in home.parents or len(project.parts) < 4:
        raise ValueError("Choose a project directory narrower than the home or filesystem root")

    # Metadata remains visible so Node can resolve its executable. File content
    # under home is limited to the project, CLI runtime, and CLI credentials.
    readable = [project, home / ".commandcode"]
    for executable in (command[0], shutil.which("node")):
        if executable:
            resolved = Path(executable).resolve()
            if resolved == home or home in resolved.parents:
                readable.append(resolved.parent.parent)
    nvm = home / ".nvm"
    if nvm.exists():
        readable.append(nvm)
    profile = [
        "(version 1)", "(allow default)",
        f"(deny file-read-data (subpath {json.dumps(str(home))}))",
        "(allow file-read-data " + " ".join(f"(subpath {json.dumps(str(path))})" for path in readable) + ")",
        "(deny file-write*)",
        f"(allow file-write* (subpath {json.dumps(str(project))}))",
        f"(deny file-write* (subpath {json.dumps(str(project / '.git'))}))",
    ]
    return sandbox, "\n".join(profile) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=COMMANDS, required=True)
    parser.add_argument("--role", choices=sorted(ROLES), required=True)
    parser.add_argument("--brief", type=Path, required=True, help="UTF-8 assignment brief")
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--model", help="Optional provider-specific model ID")
    parser.add_argument("--read-only", action="store_true", help="Use the provider's plan mode")
    parser.add_argument(
        "--allow-headless-writes", action="store_true",
        help="Enable Command Code's --yolo flag for a writable headless assignment",
    )
    parser.add_argument("--timeout", type=int, default=1800, help="Maximum seconds (default: 1800)")
    args = parser.parse_args()
    if args.timeout < 1:
        parser.error("--timeout must be a positive number of seconds")
    if args.allow_headless_writes and (args.provider != "command-code" or args.read_only or args.role in READ_ONLY_ROLES):
        parser.error("--allow-headless-writes requires a writable Command Code assignment")
    if args.provider == "command-code" and args.role not in READ_ONLY_ROLES:
        if not args.read_only and not args.allow_headless_writes:
            parser.error(
                "Writable Command Code assignments require --allow-headless-writes "
                "(--yolo); use --read-only for a read-only assignment"
            )

    project = args.project.resolve()
    role_file = project / "agency" / "roles" / (args.role.upper() + ".md")
    if not role_file.is_file():
        parser.error(f"Missing AI Agency role file: {role_file}")
    try:
        brief = args.brief.read_text(encoding="utf-8").strip()
    except OSError as error:
        parser.error(str(error))
    if not brief:
        parser.error("The assignment brief is empty")

    binary = shutil.which(COMMANDS[args.provider])
    if binary is None:
        parser.error(f"{COMMANDS[args.provider]} is not installed or not on PATH")

    prompt = (
        f"You are the AI Agency {args.role} specialist. Read and follow "
        f"{role_file.relative_to(project)} and the relevant project instructions. "
        "Work only on the assignment below. Do not dispatch other agents. "
        "Return the outcome, changed paths, commands and results, and any blockers. "
        "Do not advance the Agency run or edit its records; the Orchestrator owns them.\n\n"
        f"Assignment:\n{brief}\n"
    )
    model_args = ["--model", args.model] if args.model else []
    read_only = args.read_only or args.role in READ_ONLY_ROLES
    if args.provider == "command-code":
        mode_args = ["--permission-mode", "plan"] if read_only else ["--yolo"]
        command = [binary, "--print", *mode_args, *model_args, prompt]
    else:
        agent_args = ["--agent", "plan"] if read_only else []
        command = [binary, "run", *agent_args, *model_args, prompt]

    try:
        if args.provider == "command-code" and args.allow_headless_writes:
            sandbox, profile = sandboxed_command(command, project)
            with tempfile.TemporaryDirectory() as directory:
                profile_path = Path(directory) / "command-code.sb"
                profile_path.write_text(profile, encoding="utf-8")
                result = subprocess.run([sandbox, "-f", str(profile_path), *command], cwd=project, check=False, timeout=args.timeout)
        else:
            result = subprocess.run(command, cwd=project, check=False, timeout=args.timeout)
    except subprocess.TimeoutExpired:
        parser.exit(124, f"{args.provider} exceeded the {args.timeout}-second timeout\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Could not start {args.provider}: {error}\n")
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
