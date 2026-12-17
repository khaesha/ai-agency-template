"""OpenCode CLI adapter."""

import subprocess

BINARY = "opencode"


def validate(read_only, allow_headless_writes):
    if allow_headless_writes:
        raise ValueError("--allow-headless-writes requires a writable Command Code assignment")


def build_command(binary, prompt, model, read_only, _tier):
    agent_args = ["--agent", "plan"] if read_only else []
    model_args = ["--model", model] if model else []
    # Free model variants are not guaranteed to expose matching effort levels.
    return [binary, "run", *agent_args, *model_args, prompt]


def run(command, project, timeout, allow_headless_writes):
    return subprocess.run(command, cwd=project, check=False, timeout=timeout)
