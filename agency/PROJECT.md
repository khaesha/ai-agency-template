# Project defaults

Edit this file as needed. Every entry is optional. Leave a value blank or set it to `N/A` when it does not apply. Give run-specific overrides in the prompt. The Orchestrator reads this file during planning, execution, delegation, and usage recording. Do not paste it into role briefs; pass only the rows relevant to the assignment.

| Setting | Default |
| --- | --- |
| Intake mode | `auto` (`direct` for one reviewable item, `backlog` for several) |
| Concurrent subagents | `2` |
| New subagents per run | `N/A` (no default creation limit) |
| External delegation | `off` (`off` or `on`; read before the first dispatch; when `on`, only Backend and Frontend role assignments use the external provider below, and every other role keeps native delegation; a prompt can override) |
| External delegation provider | `native` (`command-code`, `opencode`, or an ordered fallback such as `command-code, opencode`; used when External delegation is `on`; a prompt can override) |
| External runtime and model routing | Review the draft role-specific model IDs, the `external_roles` scope (currently `backend` and `frontend`), OpenCode `free_only` policy, tier timeouts, and turn or step limits in [`agency/delegation/runtime.json`](delegation/runtime.json) before external dispatch. |
| Token log time zone | `Asia/Jakarta` (WIB) |
| Issue tracker for ticket IDs (tracker and project or repository) | |
| Ticket, task, or existing plan | |
| Product requirements or feature brief | |
| Architecture or technical constraints | |
| Other sources, such as designs or API contracts | |
| Backend paths and related tests | |
| Frontend paths and related tests | |
| DevOps paths and related checks | |
| Documentation paths, style guide, and checks | |
| Shared code, configuration, or schemas | |
| Local setup and runtime commands | |
| Test, lint, type-check, or integration commands | |
| Preview steps and test fixtures | |
| Project conventions and compatibility constraints | |

Use repository-relative paths, accessible paths outside the repository, links, tracker IDs, or short notes. Add optional context as it becomes available. A ticket title and description or a task written in the prompt can be the only source. For an unfilled check or preview setting, look for the relevant setup in repository instructions, package scripts, and existing tests.

The prompt can add, replace, or exclude particular defaults for the current run. To start a ticket without the project's other reference documents, for example, say “Use the ticket text and the repository only.” The Orchestrator records the effective mode and sources in the run. Update an existing run's scope explicitly if new input changes what will be reviewed.

Use a lower whole number to tighten concurrent assignments, or a nonnegative whole number to cap new subagents per run. Setting either limit to `0` uses the main session for all assignments. A blank or `N/A` uses the workflow default; there is no default creation cap.
