"""Restrict writable Command Code runs to their project on macOS."""

import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


RESTRICTED_WRITE_DIRS = (
    ".git",
    ".commandcode",
    ".agents",
    ".claude",
    ".opencode",
    ".cursor",
    ".codex",
    ".gemini",
    ".venv",
    "venv",
    "node_modules",
    "vendor",
    ".bundle",
    "agency/delegation",
    "agency/runs",
)
RESTRICTED_WRITE_NAMES = (
    "package.json",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "bun.lock",
    "bun.lockb",
    "pyproject.toml",
    "requirements.txt",
    "requirements-dev.txt",
    "poetry.lock",
    "Pipfile",
    "Pipfile.lock",
    "uv.lock",
    "setup.py",
    "setup.cfg",
    "go.mod",
    "go.sum",
    "Cargo.toml",
    "Cargo.lock",
    "Gemfile",
    "Gemfile.lock",
    "composer.json",
    "composer.lock",
    ".mcp.json",
    "agency/PROJECT.md",
    "agency/TOKEN-USAGE.md",
)
RESTRICTED_WRITE_REGEXES = (
    r"^.*/requirements[^/]*\.txt$",
)


def sandboxed_command(command, project):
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
    ]
    for directory in RESTRICTED_WRITE_DIRS:
        profile.append(f"(deny file-write* (subpath {json.dumps(str(project / directory))}))")
    for name in RESTRICTED_WRITE_NAMES:
        pattern = json.dumps("^.*/" + re.escape(name) + "$")
        profile.append(f"(deny file-write* (regex {pattern}))")
    for pattern in RESTRICTED_WRITE_REGEXES:
        profile.append(f"(deny file-write* (regex {json.dumps(pattern)}))")
    return sandbox, "\n".join(profile) + "\n"


def run(command, project, timeout, env=None):
    sandbox, profile = sandboxed_command(command, project)
    with tempfile.TemporaryDirectory() as directory:
        profile_path = Path(directory) / "command-code.sb"
        profile_path.write_text(profile, encoding="utf-8")
        return subprocess.run(
            [sandbox, "-f", str(profile_path), *command],
            cwd=project, check=False, timeout=timeout, env=env,
            capture_output=True, text=True,
        )
