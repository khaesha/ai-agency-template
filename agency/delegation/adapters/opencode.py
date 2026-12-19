"""OpenCode CLI adapter."""

import json
import os
import subprocess

BINARY = "opencode"

RESTRICTED_SHELL = (
    "npm install*", "npm i *", "npm ci*", "npm add *",
    "yarn add*", "yarn install*", "yarn global add*", "yarn dlx*",
    "pnpm add*", "pnpm install*", "pnpm i *", "pnpm dlx*",
    "bun add*", "bun install*", "bun i *", "bunx *",
    "npx *",
    "pip install*", "pip3 install*", "python -m pip install*", "python3 -m pip install*",
    "uv pip install*", "uv add*", "uv sync*",
    "poetry add*", "poetry install*", "pipenv install*",
    "conda install*", "mamba install*",
    "gem install*", "bundle install*",
    "composer install*", "composer require*",
    "cargo add*", "cargo install*",
    "go get*", "go install*",
    "brew install*",
    "apt install*", "apt-get install*", "apk add*", "dnf install*", "yum install*",
)

RESTRICTED_EDIT = (
    "*package.json", "*package-lock.json", "*pnpm-lock.yaml", "*yarn.lock",
    "*bun.lock", "*bun.lockb",
    "*pyproject.toml", "*requirements*.txt", "*poetry.lock", "*Pipfile*", "*uv.lock",
    "*setup.py", "*setup.cfg",
    "*go.mod", "*go.sum", "*Cargo.toml", "*Cargo.lock", "*Gemfile*",
    "*composer.json", "*composer.lock",
    ".commandcode/*", ".agents/*", ".claude/*", ".opencode/*", ".cursor/*",
    ".codex/*", ".gemini/*", ".mcp.json",
    "agency/delegation/*",
)


def validate(read_only, allow_headless_writes):
    if allow_headless_writes:
        raise ValueError("--allow-headless-writes requires a writable Command Code assignment")


def build_command(binary, prompt, model, read_only, _tier, _limits, _effort=None):
    agent_args = ["--agent", "plan"] if read_only else []
    model_args = ["--model", model] if model else []
    # Standalone avoids reusing a background server that ignores OPENCODE_CONFIG_CONTENT.
    return [
        binary, "run", *agent_args, *model_args,
        "--format", "json", "--standalone", prompt,
    ]


def build_env(_read_only, limits):
    rules = [
        {"action": "subagent", "resource": "*", "effect": "deny"},
        {"action": "external_directory", "resource": "*", "effect": "deny"},
        *({"action": "shell", "resource": pattern, "effect": "deny"} for pattern in RESTRICTED_SHELL),
        *({"action": "edit", "resource": pattern, "effect": "deny"} for pattern in RESTRICTED_EDIT),
    ]
    content = {}
    try:
        existing = json.loads(os.environ.get("OPENCODE_CONFIG_CONTENT", ""))
    except json.JSONDecodeError:
        existing = None
    if isinstance(existing, dict):
        content = existing
    agents = content.setdefault("agents", {})
    if not isinstance(agents, dict):
        agents = {}
        content["agents"] = agents
    steps = limits.get("max_steps")
    for name in ("build", "plan"):
        agent = agents.get(name)
        if not isinstance(agent, dict):
            agent = {}
            agents[name] = agent
        permissions = agent.get("permissions")
        if not isinstance(permissions, list):
            permissions = []
        agent["permissions"] = [*permissions, *rules]
        if steps:
            agent["steps"] = steps
    return {**os.environ, "OPENCODE_CONFIG_CONTENT": json.dumps(content)}


def run(command, project, timeout, _allow_headless_writes, env=None):
    return subprocess.run(
        command, cwd=project, check=False, timeout=timeout, env=env,
        capture_output=True, text=True,
    )


def parse_output(result):
    texts = []
    usage = {"input": 0, "output": 0, "reasoning": 0, "cache_read": 0, "cache_write": 0, "cost": 0}
    seen_usage = False
    requests = 0
    tool_calls = 0
    stop_reason = None
    error = None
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
        kind = data.get("type")
        part = data.get("part") if isinstance(data.get("part"), dict) else {}
        if kind == "text" and isinstance(part.get("text"), str):
            texts.append(part["text"])
        elif kind == "tool_use":
            tool_calls += 1
        elif kind == "error":
            detail = data.get("error")
            if isinstance(detail, dict):
                error = detail.get("message") or json.dumps(detail)
            elif isinstance(detail, str):
                error = detail
        elif kind == "step_finish":
            requests += 1
            if isinstance(part.get("reason"), str):
                stop_reason = part["reason"]
            if isinstance(part.get("cost"), (int, float)):
                usage["cost"] += part["cost"]
            tokens = part.get("tokens")
            if isinstance(tokens, dict):
                seen_usage = True
                usage["input"] += tokens.get("input", 0) or 0
                usage["output"] += tokens.get("output", 0) or 0
                usage["reasoning"] += tokens.get("reasoning", 0) or 0
                cache = tokens.get("cache") if isinstance(tokens.get("cache"), dict) else {}
                usage["cache_read"] += cache.get("read", 0) or 0
                usage["cache_write"] += cache.get("write", 0) or 0
    final_text = "\n".join(texts).strip() or None
    return {
        "final_text": final_text,
        "usage": usage if seen_usage else None,
        "requests": requests or None,
        "tool_calls": tool_calls,
        "stop_reason": stop_reason,
        "subtype": None,
        "error": error,
    }
