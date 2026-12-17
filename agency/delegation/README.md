# External delegation

`agency/delegate_external.py` is the stable command-line entry point. It calls `cli.py` to validate the assignment and load the shared role brief.

`runtime.json` contains draft model routes for each role. Each cell shows Standard / Advanced when both tiers apply.

| Role | Command Code | OpenCode free |
| --- | --- | --- |
| Explorer | `gpt-6-luna` | `opencode/mimo-v2.6-flash-free` |
| Planner | `zai-org/glm-5.3` | `opencode/hy4-flash-free` |
| Backend | `deepseek/deepseek-v4.1-flash` / `moonshotai/kimi-k2.7-code` | `opencode/deepseek-v4.1-flash-free` / `opencode/hy4-flash-free` |
| Frontend | `minimaxai/minimax-m3` / `moonshotai/kimi-k2.7-code` | `opencode/mimo-v2.6-flash-free` / `opencode/hy4-flash-free` |
| DevOps | `qwen/qwen3.7-plus` / `gpt-6.2-sol` | `opencode/deepseek-v4.1-flash-free` / `opencode/hy4-flash-free` |
| Technical Writer | `claude-haiku-5-5` / `mistral/mistral-large-4` | `opencode/deepseek-v4.1-flash-free` / `opencode/hy4-flash-free` |
| Code Reviewer | `zai-org/glm-5.3` | `opencode/hy4-flash-free` |
| QA | `gpt-6-luna` / `zai-org/glm-5.3` | `opencode/mimo-v2.6-flash-free` / `opencode/hy4-flash-free` |
| Security Audit | `gpt-6.2-sol` | `opencode/deepseek-v4.1-flash-free` |

OpenCode routes use only the three models marked free in the [Console catalog](https://opencode.ai/docs/console/models/): DeepSeek V4.1 Flash for code and security review, MiMo V2.6 Flash for quick exploration and interface or QA work, and Hy4 Flash for broader Advanced assignments. Their free periods are limited. The `free_only` setting rejects a paid `--model` override as well as a paid configured route; changing this policy requires an explicit configuration edit. Advanced here means a more demanding assignment and does not promise a paid-model quality level. Keep the normal [risk criteria and verification rules](../WORKFLOW.md#model-routing), especially for security work. OpenCode says DeepSeek and Hy4 follow zero-retention policies; review the [privacy terms](https://opencode.ai/docs/console/models/#privacy) before sending sensitive project material.

Command Code retains its low-cost and advanced routes. On 2026-12-17, its [price list](https://commandcode.ai/models/) showed DeepSeek Flash around $0.15 input / $0.60 output, Luna and Haiku around $0.10 / $0.50, and Sol around $2 / $10 per million tokens. Prices and access can change.

Command Code lists the selected IDs in its [model registry](https://commandcode.ai/docs/reference/cli/models). OpenCode lists the selected free IDs in its [Console catalog](https://opencode.ai/docs/console/models/); its [model guidance](https://opencode.ai/docs/models/) says availability depends on the connected provider and project. Confirm access with `opencode models` in the installed project before first dispatch. The dispatcher checks `roles.<role>.<tier>` first, then `models.<tier>` as a fallback. `--model` overrides both for one assignment, subject to `free_only`. An unconfigured result is rejected before CLI launch.

The Orchestrator selects Standard or Advanced using `agency/WORKFLOW.md`. Pass `--tier` for Backend, Frontend, DevOps, Technical Writer, and QA. Explorer is fixed to Standard; Planner, Code Reviewer, and Security Audit are fixed to Advanced. The timeout defaults to `max_timeout_seconds` (1800 seconds) and a `--timeout` override may only shorten it.

Command Code receives `--effort low` for Standard and `--effort medium` for Advanced, matching Agency routing. A selected model must support the requested level; treat a provider rejection as a blocker. OpenCode currently receives only its selected free model ID and uses that model's configured or default thinking behavior. Free model variants have not been verified for consistent `low` and `medium` controls, so the dispatcher does not append a variant or change OpenCode's reasoning settings. Record its effective thinking level only when OpenCode reports it.

Example using the Standard Backend route in OpenCode:

```sh
python3 agency/delegate_external.py --provider opencode --role backend \
  --tier standard --brief /path/to/brief.txt
```

Run the helper from the installed project root. A model ID is a provider-specific string, not a native client model ceiling. Record the requested ID and verify the effective model if the CLI reports it. Treat read-only modes as provider controls and inspect the workspace diff after every invocation.

The `adapters/` directory builds provider-specific commands. `command_code.py` selects print and plan or writable mode. `opencode.py` selects `run` and the plan agent when the role is read-only. `sandbox_macos.py` restricts file access for writable Command Code runs.

To add a provider, add an adapter with a `BINARY` name and `validate`, `build_command`, and `run` functions. Register it in `cli.py`, document its permission behavior in `agency/WORKFLOW.md`, and add a dispatch test in `scripts/test_delegate_external.py`. The default provider in `agency/PROJECT.md` stays `native` unless the project selects another provider.
