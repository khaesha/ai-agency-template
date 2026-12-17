"""Restrict writable Command Code runs to their project on macOS."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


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
        f"(deny file-write* (subpath {json.dumps(str(project / '.git'))}))",
    ]
    return sandbox, "\n".join(profile) + "\n"


def run(command, project, timeout):
    sandbox, profile = sandboxed_command(command, project)
    with tempfile.TemporaryDirectory() as directory:
        profile_path = Path(directory) / "command-code.sb"
        profile_path.write_text(profile, encoding="utf-8")
        return subprocess.run(
            [sandbox, "-f", str(profile_path), *command],
            cwd=project, check=False, timeout=timeout,
        )
