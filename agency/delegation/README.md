# External delegation

`agency/delegate_external.py` is the stable command-line entry point. It calls `cli.py` to validate the assignment and load the shared role brief.

## Dispatch rules

The `External delegation` setting in `agency/PROJECT.md` is an `off`/`on` switch, default `off`; `External delegation provider` defaults to `native`. Read both rows before the first dispatch of a run; a prompt override wins. Do not infer external selection because a CLI is installed. Only the Orchestrator invokes an external provider. When the switch is `on` and an external provider is named, route only Backend and Frontend role assignments here; every other role uses native delegation. The runner enforces `external_roles` in `agency/delegation/runtime.json` (currently `backend` and `frontend`) and rejects other roles. For an eligible role, use native only when the switch is `off`, the prompt requests native, or every listed provider fails or is unavailable, and record the reason. Never record that external delegation was not used for an eligible role without a reason or blocker, and never silently rerun a failed assignment through another route. Confirm the user authorized the provider and edit scope before dispatch.

Write a ready-to-work UTF-8 brief under the run scratch area or another local path. State the goal and outcome, relevant paths, discovered context, edit scope, acceptance criteria, check commands, version under review, and stop conditions. The external CLI starts a new session and does not inherit the Orchestrator conversation. Keep secrets out of the brief and arguments, keep paths and scope narrow, and tell the agent to return broader access, dependencies, configuration changes, or further delegation to the Orchestrator. External assignments are default-deny for side effects; when a restricted action is required, the agent reports a blocker and the Orchestrator decides.

Invoke from the installed project root: `python3 agency/delegate_external.py --provider <provider> --role <role-stem> --brief <path>`. Pass `--tier` for Backend and Frontend. The runner rejects roles outside `external_roles` in `runtime.json`, currently `backend` and `frontend`; other roles use native delegation. Use `--read-only` for a read-only assignment, `--allow-headless-writes` for writable Command Code, `--model` to override, `--timeout` up to the ceiling, `--trace` to change the trace path, and `--preflight` to check the environment. Record the provider, role, tier, requested model ID, task, command, and pending state before launch, and count the invocation as one active assignment and new agent under the [subagent limits](../WORKFLOW.md#subagent-limits).

Inspect the workspace diff after every invocation, including read-only ones. Read-only modes are provider controls, not proof that the workspace stayed unchanged. Reject out-of-scope edits and run required QA and reviews before preview. A nonzero exit, timeout, cap hit, missing CLI, unexpected diff, or incomplete result is a blocker. Command Code can return zero after reporting a permission blocker, so zero exit does not prove completion. If the CLI does not confirm the effective model, record the configured or overridden ID as requested and mark the effective model unverified. Native client model-family ceilings do not define external model IDs. Record the exit status, reported model when available, reported effort, and evidence afterward. Apply any project cost or model constraint before dispatch.

`--print` mode blocks Command Code writes even with `--accept-edits`. Writable Command Code assignments require `--allow-headless-writes`, which passes `--yolo` for that invocation and refuses to start without the flag. The macOS sandbox is required; the runner refuses writable Command Code headless assignments on other operating systems until an equivalent sandbox exists. Only dispatch `--yolo` when the user authorized it. OpenCode does not require the flag for scoped edits.

`runtime.json` contains model routes for each role. Its top-level `external_roles` list limits external dispatch to Backend and Frontend; routes for other roles remain configured for future use and the runner rejects them. Each cell shows Standard / Advanced when both tiers apply.

| Role | Command Code | OpenCode free |
| --- | --- | --- |
| Explorer | `gpt-6-luna` | `opencode/mimo-v2.6-flash-free` |
| Planner | `minimax/minimax-m4` | `opencode/hy4-flash-free` |
| Backend | `deepseek/deepseek-v4.1-flash` / `minimax/minimax-m4` | `opencode/deepseek-v4.1-flash-free` / `opencode/hy4-flash-free` |
| Frontend | `minimaxai/minimax-m3` / `minimax/minimax-m4` | `opencode/mimo-v2.6-flash-free` / `opencode/hy4-flash-free` |
| DevOps | `qwen/qwen3.8-flash` / `qwen/qwen3.8-max` | `opencode/deepseek-v4.1-flash-free` / `opencode/hy4-flash-free` |
| Technical Writer | `claude-haiku-5-5` / `google/gemini-3.8-flash` | `opencode/deepseek-v4.1-flash-free` / `opencode/hy4-flash-free` |
| Code Reviewer | `minimax/minimax-m4` | `opencode/hy4-flash-free` |
| QA | `gpt-6-luna` / `minimax/minimax-m4` | `opencode/mimo-v2.6-flash-free` / `opencode/hy4-flash-free` |
| Security Audit | `xai/grok-4.5` | `opencode/deepseek-v4.1-flash-free` |

## Context footprint by role

Each delegated role reads its role file, its referenced skill, the assignment brief, and task-scoped source files. It does not read `agency/WORKFLOW.md`, `agency/model-routing.md`, or `README.md`.

| Role | Role file | Referenced skill |
| --- | --- | --- |
| Explorer | `agency/roles/EXPLORER.md` | none |
| Planner | `agency/roles/PLANNER.md` | `.agents/skills/agency-plan/SKILL.md` |
| Backend | `agency/roles/BACKEND.md` | `agency/skills/ponytail/SKILL.md` |
| Frontend | `agency/roles/FRONTEND.md` | `agency/skills/ponytail/SKILL.md` |
| DevOps | `agency/roles/DEVOPS.md` | `agency/skills/ponytail/SKILL.md` |
| Technical Writer | `agency/roles/TECHNICAL-WRITER.md` | `agency/skills/simple-english/SKILL.md` (`references/` only when the skill calls for it) |
| Code Reviewer | `agency/roles/CODE-REVIEWER.md` | none |
| QA | `agency/roles/QA.md` | `.agents/skills/agency-verify/SKILL.md` |
| Security Audit | `agency/roles/SECURITY-AUDIT.md` | none |

OpenCode routes use only the three models marked free in the [Console catalog](https://opencode.ai/docs/console/models/): DeepSeek V4.1 Flash for code and security review, MiMo V2.6 Flash for quick exploration and interface or QA work, and Hy4 Flash for broader Advanced assignments. Their free periods are limited. The `free_only` setting rejects a paid `--model` override as well as a paid configured route; changing this policy requires an explicit configuration edit. Advanced here means a more demanding assignment and does not promise a paid-model quality level. Keep the normal [risk criteria and verification rules](../model-routing.md#model-routing), especially for security work. OpenCode says DeepSeek and Hy4 follow zero-retention policies; review the [privacy terms](https://opencode.ai/docs/console/models/#privacy) before sending sensitive project material.

Command Code retains its low-cost and advanced routes. On 2026-12-17, its [price list](https://commandcode.ai/models/) showed DeepSeek Flash around $0.15 input / $0.60 output, Luna and Haiku around $0.10 / $0.50, and Sol around $2 / $10 per million tokens. Prices and access can change.

Command Code lists the selected IDs in its [model registry](https://commandcode.ai/docs/reference/cli/models). OpenCode lists the selected free IDs in its [Console catalog](https://opencode.ai/docs/console/models/); its [model guidance](https://opencode.ai/docs/models/) says availability depends on the connected provider and project. Confirm access with `opencode models` in the installed project before first dispatch. The dispatcher checks `roles.<role>.<tier>` first, then `models.<tier>` as a fallback. `--model` overrides both for one assignment, subject to `free_only`. An unconfigured result is rejected before CLI launch.

The Orchestrator selects Standard or Advanced using [model routing](../model-routing.md#model-routing). Pass `--tier` for Backend and Frontend. The timeout defaults to `timeout_seconds.standard` (900 seconds) or `timeout_seconds.advanced` (1200 seconds); `--timeout` can override it up to `max_timeout_seconds` (1800 seconds).

Each assignment is capped by `limits.<provider>.<tier>`. Command Code receives `--max-turns` (20 Standard / 40 Advanced). A cap hit exits 8; the runner prints an incomplete message and returns the same code. OpenCode receives `steps` (20 Standard / 40 Advanced) through `OPENCODE_CONFIG_CONTENT` and runs with `--standalone` so the injected config is used; reaching the cap forces a text-only response so the agent can report the remaining work as incomplete.

External assignments are default-deny for side effects. OpenCode receives permission rules that deny subagent delegation, external directories, dependency-install shell commands, and edits to dependency manifests, lockfiles, and tool or run configuration. Writable Command Code runs use the macOS sandbox, which limits writes to the project and denies writes to `.git`, dependency directories, manifests, lockfiles, tool configuration, `agency/delegation`, and `agency/runs`. Helper-script creation is prohibited in the runner prompt and checked by the Orchestrator's diff review. When an assignment needs a restricted action, the agent reports a blocker; the Orchestrator makes the change itself or starts a new assignment.

Each invocation appends one JSON Lines record to `agency/runs/delegation-usage.jsonl` by default, or to `--trace <path>` relative to the project root. The record includes provider, role, tier, model, read-only flag, brief path, timeout, limits, start and finish time, duration, exit code, status (`completed`, `limit`, `failed`, `timeout`, or `error`), `limit_reached`, request and tool-call counts when reported, stop reason, token usage, a truncated final summary, and the preflight report under `environment`. Command Code runs with `--output-format json` and OpenCode with `--format json`; the runner parses the final text for output and the usage fields for the trace, and forwards provider stderr. Use the trace to attribute usage to one assignment rather than a monthly total.

`preflight.py` checks the environment before launch. Run it alone with `--preflight` (provider and role are required; the brief is optional) to print the JSON report without dispatching. The report covers `command` (provider CLI on `PATH`), `skills` (the bundled AI Agency skill files are readable), `dependencies` (Node manifests with dependencies have a local `node_modules`; Python manifests without a detected `.venv` or `venv` are reported as notes), and `codegraph` (available only when `.codegraph/` exists and the `codegraph` CLI or a provider MCP configuration is present). Missing skill files or CLI block dispatch; incomplete dependencies produce a warning and a prompt note; the report is added to the prompt and trace. Install missing project dependencies in the Orchestrator before dispatch; do not ask the external agent to install them. Reference CodeGraph in a brief only when the preflight reports it available; mark it unavailable unless every condition is met.

Command Code receives the static effort configured for the selected model in `efforts` in `runtime.json`, not a tier-derived value. Each routed model needs an entry that its Command Code model supports; a `--model` override without an entry falls back to `low` for Standard and `medium` for Advanced. Check the model catalog before changing a route, and treat a provider rejection as a blocker. The routed model IDs and their efforts were verified on 2026-12-19 with Command Code 1.100.1 on a GOAT plan. OpenCode currently receives only its selected free model ID and uses that model's configured or default thinking behavior. Free model variants have not been verified for consistent `low` and `medium` controls, so the dispatcher does not append a variant or change OpenCode's reasoning settings. Record its effective thinking level only when OpenCode reports it.

Example using the Standard Backend route in OpenCode:

```sh
python3 agency/delegate_external.py --provider opencode --role backend \
  --tier standard --brief /path/to/brief.txt
```

Run the helper from the installed project root. A model ID is a provider-specific string, not a native client model ceiling. Record the requested ID and verify the effective model if the CLI reports it. Treat read-only modes as provider controls and inspect the workspace diff after every invocation.

The `adapters/` directory builds provider-specific commands. `command_code.py` selects print and plan or writable mode and adds the turn limit. `opencode.py` selects `run` and the plan agent when the role is read-only, and injects step and permission limits through `OPENCODE_CONFIG_CONTENT`. `sandbox_macos.py` restricts file access for writable Command Code runs and denies writes to protected paths. `preflight.py` performs the environment checks used by `cli.py`.

To add a provider, add an adapter with a `BINARY` name and `validate`, `build_command`, `build_env`, and `run` functions. Register it in `cli.py`, document its permission behavior in `agency/WORKFLOW.md` and this guide, and add a dispatch test in `scripts/test_delegate_external.py`. The defaults in `agency/PROJECT.md` stay `External delegation` `off` and provider `native` unless the project changes them.
