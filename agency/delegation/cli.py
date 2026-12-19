"""Validate one role assignment and dispatch it through a selected adapter."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time
from types import SimpleNamespace

from . import preflight
from .adapters import command_code, opencode
from .runtime import resolve


ROLES = {
    "explorer", "planner", "backend", "frontend", "devops",
    "technical-writer", "code-reviewer", "qa", "security-audit",
}
READ_ONLY_ROLES = {"explorer", "planner", "code-reviewer", "security-audit"}
ADAPTERS = {"command-code": command_code, "opencode": opencode}
DEFAULT_TRACE = Path("agency/runs/delegation-usage.jsonl")
SUMMARY_LIMIT = 500


def summarize(value, limit=SUMMARY_LIMIT):
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text:
        return None
    if len(text) > limit:
        return text[:limit] + "..."
    return text


def trace_path(args, project):
    path = args.trace if args.trace is not None else DEFAULT_TRACE
    return path if path.is_absolute() else project / path


def write_trace(args, project, record):
    path = trace_path(args, project)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError as error:
        print(f"Could not write delegation trace {path}: {error}", file=sys.stderr)


def build_record(args, tier, model, read_only, timeout, limits, started_at,
                 finished_at, duration, exit_code, status, limit_reached,
                 metadata=None, error=None, environment=None):
    metadata = metadata or {}
    return {
        "provider": args.provider,
        "role": args.role,
        "tier": tier,
        "model": model,
        "read_only": read_only,
        "brief": str(args.brief),
        "timeout_seconds": timeout,
        "limits": limits,
        "started_at": started_at.isoformat(timespec="seconds"),
        "finished_at": finished_at.isoformat(timespec="seconds"),
        "duration_seconds": duration,
        "exit_code": exit_code,
        "status": status,
        "limit_reached": limit_reached,
        "requests": metadata.get("requests"),
        "tool_calls": metadata.get("tool_calls"),
        "stop_reason": metadata.get("stop_reason"),
        "subtype": metadata.get("subtype"),
        "usage": metadata.get("usage"),
        "summary": summarize(metadata.get("final_text")),
        "error": error,
        "environment": environment,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=ADAPTERS, required=True)
    parser.add_argument("--role", choices=sorted(ROLES), required=True)
    parser.add_argument("--brief", type=Path, help="UTF-8 assignment brief")
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parent.parent.parent)
    parser.add_argument("--model", help="Optional provider-specific model ID")
    parser.add_argument("--tier", choices=("standard", "advanced"), help="Required for roles with both tiers")
    parser.add_argument("--read-only", action="store_true", help="Use the provider's plan mode")
    parser.add_argument(
        "--allow-headless-writes", action="store_true",
        help="Enable Command Code's --yolo flag for a writable headless assignment",
    )
    parser.add_argument("--timeout", type=int, help="Seconds, up to the configured maximum")
    parser.add_argument(
        "--trace", type=Path,
        help="JSONL trace path, relative to the project (default: agency/runs/delegation-usage.jsonl)",
    )
    parser.add_argument(
        "--preflight", action="store_true",
        help="Print environment checks as JSON and exit without dispatching",
    )
    args = parser.parse_args()
    if args.brief is None and not args.preflight:
        parser.error("the following arguments are required: --brief")
    adapter = ADAPTERS[args.provider]
    read_only = args.read_only or args.role in READ_ONLY_ROLES
    if not args.preflight:
        try:
            adapter.validate(read_only, args.allow_headless_writes)
        except ValueError as error:
            parser.error(str(error))

    project = args.project.resolve()
    if args.preflight:
        report = preflight.check(project, args.provider, adapter.BINARY)
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["ok"] else 1
    try:
        tier, model, timeout, limits, effort = resolve(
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

    report = preflight.check(project, args.provider, adapter.BINARY)
    if not report["skills"]["ok"]:
        parser.error("Missing AI Agency skill files: " + ", ".join(report["skills"]["missing"]))
    if not report["dependencies"]["ok"]:
        print(
            "Preflight warning: project dependencies appear incomplete: "
            + "; ".join(report["dependencies"]["missing"]),
            file=sys.stderr,
        )
    environment = "\n".join(f"- {line}" for line in preflight.prompt_lines(report))
    prompt = (
        f"You are the AI Agency {args.role} specialist ({tier} tier). Read and follow "
        f"{role_file.relative_to(project)} and the assignment below. Open only files "
        "those point to and files within the assignment scope. Do not load "
        "agency/WORKFLOW.md, README.md, or unrelated project files. "
        "Work only on the assignment below. Do not install or update dependencies, "
        "create helper scripts, change configuration files, dispatch other agents, "
        "or edit outside the assignment scope. If any of those is required, stop "
        "and report the need to the Orchestrator. Return the outcome, changed "
        "paths, commands and results, and any blockers. If the assignment cannot "
        "be finished within the turn or step limit, report it as incomplete with "
        "the remaining work. Do not advance the Agency run or edit its records; "
        "the Orchestrator owns them.\n\n"
        f"Environment preflight:\n{environment}\n\n"
        f"Assignment:\n{brief}\n"
    )
    command = adapter.build_command(binary, prompt, model, read_only, tier, limits, effort)
    env = adapter.build_env(read_only, limits)
    started_at = datetime.now(timezone.utc)
    start = time.monotonic()
    try:
        result = adapter.run(command, project, timeout, args.allow_headless_writes, env)
    except subprocess.TimeoutExpired as error:
        finished_at = datetime.now(timezone.utc)
        partial = SimpleNamespace(
            stdout=error.stdout.decode("utf-8", "replace") if isinstance(error.stdout, bytes) else (error.stdout or ""),
            stderr=error.stderr.decode("utf-8", "replace") if isinstance(error.stderr, bytes) else (error.stderr or ""),
            returncode=124,
        )
        metadata = adapter.parse_output(partial)
        if partial.stderr:
            sys.stderr.write(partial.stderr)
        timeout_error = f"exceeded the {timeout}-second timeout"
        if metadata.get("error"):
            timeout_error += f"; {metadata['error']}"
        write_trace(args, project, build_record(
            args, tier, model, read_only, timeout, limits, started_at, finished_at,
            round(time.monotonic() - start, 3), 124, "timeout", False,
            metadata=metadata, error=timeout_error, environment=report,
        ))
        parser.exit(124, f"{args.provider} exceeded the {timeout}-second timeout\n")
    except (OSError, ValueError) as error:
        finished_at = datetime.now(timezone.utc)
        write_trace(args, project, build_record(
            args, tier, model, read_only, timeout, limits, started_at, finished_at,
            round(time.monotonic() - start, 3), 1, "error", False,
            error=str(error), environment=report,
        ))
        parser.exit(1, f"Could not start {args.provider}: {error}\n")

    finished_at = datetime.now(timezone.utc)
    duration = round(time.monotonic() - start, 3)
    metadata = adapter.parse_output(result)
    if result.stderr:
        sys.stderr.write(result.stderr)
    output = metadata.get("final_text")
    if output is None:
        output = result.stdout
    if output:
        sys.stdout.write(output)
        if not output.endswith("\n"):
            sys.stdout.write("\n")
    limit_reached = (
        result.returncode == getattr(adapter, "LIMIT_EXIT_CODE", None)
        or metadata.get("subtype") == "max_turns"
        or metadata.get("stop_reason") == "max_turns"
    )
    if limit_reached:
        status = "limit"
    elif result.returncode == 0:
        status = "completed"
    else:
        status = "failed"
    write_trace(args, project, build_record(
        args, tier, model, read_only, timeout, limits, started_at, finished_at,
        duration, result.returncode, status, limit_reached, metadata=metadata,
        error=metadata.get("error") or (summarize(result.stderr) if result.returncode != 0 else None),
        environment=report,
    ))
    if limit_reached:
        print(
            f"{args.provider} stopped at the configured limit; assignment incomplete",
            file=sys.stderr,
        )
    return result.returncode
