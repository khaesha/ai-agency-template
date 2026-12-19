"""Command Code CLI adapter."""

import json
import subprocess

from .. import sandbox_macos

BINARY = "command-code"
LIMIT_EXIT_CODE = 8


def validate(read_only, allow_headless_writes):
    if allow_headless_writes and read_only:
        raise ValueError("--allow-headless-writes requires a writable Command Code assignment")
    if not read_only and not allow_headless_writes:
        raise ValueError(
            "Writable Command Code assignments require --allow-headless-writes "
            "(--yolo); use --read-only for a read-only assignment"
        )


def build_command(binary, prompt, model, read_only, tier, limits, effort=None):
    mode = ["--permission-mode", "plan"] if read_only else ["--yolo"]
    model_args = ["--model", model] if model else []
    effort = effort or {"standard": "low", "advanced": "medium"}[tier]
    turns = limits.get("max_turns")
    turn_args = ["--max-turns", str(turns)] if turns else []
    return [
        binary, "--print", *mode, *model_args, "--effort", effort, *turn_args,
        "--output-format", "json", prompt,
    ]


def build_env(_read_only, _limits):
    return None


def run(command, project, timeout, allow_headless_writes, env=None):
    if allow_headless_writes:
        return sandbox_macos.run(command, project, timeout, env)
    return subprocess.run(
        command, cwd=project, check=False, timeout=timeout, env=env,
        capture_output=True, text=True,
    )


def parse_output(result):
    final_text = None
    usage = None
    stop_reason = None
    subtype = None
    error = None
    tool_ids = set()
    tool_events = 0
    for line in (result.stdout or "").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            data = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(data, dict):
            continue
        if data.get("type") == "result":
            final_text = data.get("finalText")
            usage = data.get("usage") if isinstance(data.get("usage"), dict) else None
            stop_reason = data.get("stopReason")
            subtype = data.get("subtype")
            if isinstance(data.get("error"), str):
                error = data["error"]
        elif data.get("type") == "event" and isinstance(data.get("event"), dict):
            event = data["event"]
            if "tool" in str(event.get("type", "")):
                tool_events += 1
                tool_id = event.get("toolCallId")
                if tool_id:
                    tool_ids.add(tool_id)
    return {
        "final_text": final_text if isinstance(final_text, str) else None,
        "usage": usage,
        "requests": None,
        "tool_calls": len(tool_ids) if tool_ids else tool_events,
        "stop_reason": stop_reason,
        "subtype": subtype,
        "error": error,
    }
