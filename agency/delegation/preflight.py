"""Pre-dispatch environment checks for external delegation assignments."""

import json
import os
from pathlib import Path
import shutil

REQUIRED_SKILLS = (
    ".agents/skills/agency-orchestrate/SKILL.md",
    ".agents/skills/agency-plan/SKILL.md",
    ".agents/skills/agency-verify/SKILL.md",
    "agency/skills/ponytail/SKILL.md",
    "agency/skills/simple-english/SKILL.md",
)
IGNORED_DIRS = {
    ".git", "node_modules", ".venv", "venv", "vendor", ".bundle",
    "dist", "build", "target", ".next", ".turbo", ".cache",
    ".commandcode", ".agents", ".claude", ".opencode",
}
PYTHON_MANIFESTS = ("pyproject.toml", "requirements.txt", "Pipfile")


def _readable(path):
    try:
        with path.open("rb"):
            return True
    except OSError:
        return False


def check_skills(project):
    missing = [relative for relative in REQUIRED_SKILLS if not _readable(project / relative)]
    return {"ok": not missing, "checked": list(REQUIRED_SKILLS), "missing": missing}


def _has_node_modules(start, project):
    directory = start
    while True:
        if (directory / "node_modules").is_dir():
            return True
        if directory == project or directory.parent == directory:
            return False
        directory = directory.parent


def _has_venv(start, project):
    if os.environ.get("VIRTUAL_ENV"):
        return True
    for directory in (start, project):
        if (directory / ".venv").is_dir() or (directory / "venv").is_dir():
            return True
    return False


def check_dependencies(project):
    missing = []
    notes = []
    manifests = 0
    for current, directories, files in os.walk(project):
        directories[:] = [name for name in directories if name not in IGNORED_DIRS]
        directory = Path(current)
        if "package.json" in files:
            manifests += 1
            try:
                data = json.loads((directory / "package.json").read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                data = None
            if isinstance(data, dict):
                has_deps = any(
                    isinstance(data.get(key), dict) and data[key]
                    for key in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies")
                )
                if has_deps and not _has_node_modules(directory, project):
                    relative = (directory / "package.json").relative_to(project).as_posix()
                    missing.append(f"{relative} (no node_modules)")
        for name in PYTHON_MANIFESTS:
            if name in files:
                manifests += 1
                if not _has_venv(directory, project):
                    relative = (directory / name).relative_to(project).as_posix()
                    notes.append(f"{relative} (no .venv or venv detected)")
    return {"ok": not missing, "manifests_checked": manifests, "missing": missing, "notes": notes}


def _mentions_codegraph(paths):
    for path in paths:
        try:
            if path.is_file() and "codegraph" in path.read_text(encoding="utf-8", errors="ignore").lower():
                return True
        except OSError:
            continue
    return False


def check_codegraph(project, provider):
    present = (project / ".codegraph").is_dir()
    cli = shutil.which("codegraph") is not None
    home = Path.home()
    if provider == "command-code":
        paths = [project / ".mcp.json", home / ".commandcode" / "mcp.json"]
        paths.extend(sorted(home.glob(".commandcode/projects/*/mcp.json")))
        mcp = _mentions_codegraph(paths)
    else:
        paths = [
            project / "opencode.json", project / "opencode.jsonc",
            project / ".opencode" / "opencode.json", project / ".opencode" / "opencode.jsonc",
            home / ".config" / "opencode" / "opencode.json",
            home / ".config" / "opencode" / "opencode.jsonc",
        ]
        mcp = (
            _mentions_codegraph(paths)
            or "codegraph" in os.environ.get("OPENCODE_CONFIG_CONTENT", "").lower()
        )
    return {"present": present, "cli": cli, "mcp": mcp, "available": present and (cli or mcp)}


def check(project, provider, binary=None):
    skills = check_skills(project)
    dependencies = check_dependencies(project)
    codegraph = check_codegraph(project, provider)
    command = None
    ok = skills["ok"]
    if binary is not None:
        installed = shutil.which(binary) is not None
        command = {"binary": binary, "installed": installed}
        ok = ok and installed
    return {
        "ok": ok,
        "command": command,
        "skills": skills,
        "dependencies": dependencies,
        "codegraph": codegraph,
    }


def prompt_lines(report):
    lines = []
    command = report.get("command")
    if command:
        state = "installed" if command["installed"] else "not on PATH"
        lines.append(f"Provider CLI: {command['binary']} is {state}.")
    dependencies = report["dependencies"]
    if dependencies["ok"]:
        if dependencies["manifests_checked"]:
            lines.append("Project dependencies: checked manifests have local installs available.")
        else:
            lines.append("Project dependencies: no dependency manifest requires a local install check.")
    else:
        lines.append(
            "Project dependencies: missing local installs for "
            + "; ".join(dependencies["missing"])
            + ". Do not install dependencies; report the blocker."
        )
    if dependencies["notes"]:
        lines.append("Dependency notes: " + "; ".join(dependencies["notes"]) + ".")
    codegraph = report["codegraph"]
    if codegraph["available"]:
        sources = " and ".join(
            name for name, key in (("CLI", "cli"), ("MCP", "mcp")) if codegraph[key]
        )
        lines.append(f"CodeGraph: available for this project via {sources}; use only the existing setup.")
    else:
        reasons = []
        if not codegraph["present"]:
            reasons.append("no .codegraph directory")
        if not codegraph["cli"]:
            reasons.append("codegraph CLI not on PATH")
        if not codegraph["mcp"]:
            reasons.append("no CodeGraph MCP configuration")
        lines.append(
            "CodeGraph: unavailable ("
            + ", ".join(reasons)
            + "); do not search for, configure, or install CodeGraph."
        )
    return lines
