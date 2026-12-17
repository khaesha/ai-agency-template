"""Command Code CLI adapter."""

import subprocess

from .. import sandbox_macos

BINARY = "command-code"


def validate(read_only, allow_headless_writes):
    if allow_headless_writes and read_only:
        raise ValueError("--allow-headless-writes requires a writable Command Code assignment")
    if not read_only and not allow_headless_writes:
        raise ValueError(
            "Writable Command Code assignments require --allow-headless-writes "
            "(--yolo); use --read-only for a read-only assignment"
        )


def build_command(binary, prompt, model, read_only, tier):
    mode = ["--permission-mode", "plan"] if read_only else ["--yolo"]
    model_args = ["--model", model] if model else []
    effort = {"standard": "low", "advanced": "medium"}[tier]
    return [binary, "--print", *mode, *model_args, "--effort", effort, prompt]


def run(command, project, timeout, allow_headless_writes):
    if allow_headless_writes:
        return sandbox_macos.run(command, project, timeout)
    return subprocess.run(command, cwd=project, check=False, timeout=timeout)
