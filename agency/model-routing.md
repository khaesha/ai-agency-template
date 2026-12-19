# AI Agency model routing

The Orchestrator uses the model selected for the main session. Choose the tier for each assignment using its brief, repository findings, and current phase. Apply the existing role triggers before choosing a model. Assess QA test planning and verification separately, including any retest whose scope or complexity changes.

Keep Agency routing within the current client's model family ceiling and a maximum effort of `medium`. Use `low` for Standard and `medium` for Advanced. Apply the ceilings to reused agents, escalations, and fallbacks. Start the main session with an eligible model and effort of `medium` or lower. For Gemini CLI, use the corresponding thinking level (`LOW` or `MEDIUM`).

| Client | Model family ceiling |
| --- | --- |
| Codex | Sol |
| Claude Code | Sonnet |
| Gemini CLI | Gemini Pro |

| Role (agent name stem) | Standard | Advanced |
| --- | --- | --- |
| Explorer (`explorer`) | Gather evidence through related searches in a read-only assignment. See [read-only exploration](#read-only-exploration). | |
| Planner (`planner`) | | Use for delegated ticket planning, backlog creation, or PLAN breakdown. |
| Backend (`backend`) | Bounded change with understood behavior and known checks. | Material risk to persisted data, permissions, transaction consistency, or compatibility across modules. |
| Frontend (`frontend`) | Bounded change with understood behavior and known checks. | Material risk to a shared contract, client state, or behavior across screens or modules. |
| DevOps (`devops`) | Scoped CI, build, or observability change with known validation. | Infrastructure changes, deployment permissions, or complex rollout or recovery work. |
| Technical Writer (`technical-writer`) | Scoped documentation with consistent source material. | Reconciling conflicting source material across contracts, migration guidance, or runbooks. |
| Code Reviewer (`code-reviewer`) | | Use whenever a code review or follow-up is required. |
| QA (`qa`) | Prepare straightforward test cases or run known checks and report results. | Design cross-service verification, assess concurrency or complex fixture behavior, or investigate hard-to-reproduce failures. |
| Security Audit (`security-audit`) | | Use whenever a security audit or follow-up is required, including standalone audits. |

For roles with both tiers, use the Standard agent for bounded work and select Advanced if a listed risk applies or focused investigation leaves material technical uncertainty. Follow the intake rules for unresolved requirements.

| Client | Base name for Standard or single-tier roles | Advanced name for roles with both tiers |
| --- | --- | --- |
| Codex | `agency_<stem>` with underscores in the stem | `agency_<stem>_advanced` |
| Claude Code and Gemini CLI | `agency-<stem>` | `agency-<stem>-advanced` |

Apply the [role brief rules](WORKFLOW.md#role-briefs-and-tool-output) and [subagent limits](WORKFLOW.md#subagent-limits) before dispatch. Reuse a suitable agent or start the selected named agent when capacity allows; otherwise use a suitable generic agent with the role file. If the named route is unavailable or exceeds either ceiling, record why and try a suitable generic agent before the main-session fallback. For Advanced, use a generic subagent only if an equivalent model within both ceilings is available. If the only route is a main session above a ceiling, ask the user to adjust settings and continue independent work.

For a role with both tiers, tell the Standard agent to pause and return work and evidence if it uncovers an Advanced condition. Reassess and hand remaining work to the Advanced variant with findings, outstanding checks, and current diff. A routine fix or retest after a known failing check can stay with the current agent.

Record each route with role, phase or task, tier, selected agent, and reason; append fallback or escalation reasons and client-confirmed model and effort. Use `TICKET.md` for direct runs; for backlog runs use `BACKLOG.md`, the selected PLAN, and task files as applicable. Record the choice before dispatch when a record exists, report standalone audit routes and keep the workspace read only, and on resume reassess older fallback decisions and append reasons for changes.

## Read-only exploration

Use the [Explorer role](roles/EXPLORER.md) for a scoped group of related searches or when the user asks for delegated exploration. Do quick lookups in the active session. Give Explorer one question and the relevant paths, symbols, URLs, or search boundaries, such as finding an endpoint, its callers, and tests. Use `agency_explorer` on Codex with Luna at `low` or `agency-explorer` on Claude Code with Haiku at `low`; it uses the available search and read tools. Apply [subagent limits](WORKFLOW.md#subagent-limits), reuse a suitable Explorer, and leave capacity for required assignments.

If the route or a needed tool is unavailable, gather remaining evidence in the main session. When both slots are occupied, wait instead of moving ready Explorer work to the main session. Use the same read-only role brief for fallback, including clients without native Explorer. Report the route used for explicit delegation, and keep the original action's scope and stopping point when findings call for more work.

## Codex QA reasoning pilot

Enable the pilot per review item only when explicitly requested, for example `Run <run-id> with the Codex QA reasoning pilot`. Record the choice in the item and reuse it on resume. Use it only for Codex QA verification or retest with predefined commands, known setup, and expected results. Apply subagent limits and choose `agency_qa_checks_low` when available; otherwise use standard routing. QA planning uses the normal route. If verification needs new test design or diagnosis, return evidence and questions to the Orchestrator and reroute to Standard or Advanced QA.

Record confirmed model and effort and add available QA counters to the token log. The pilot uses the same model and `low` effort as Standard QA. When comparing routes, use the same checks and expected evidence, compare input, cached input, and output counts with AC coverage, verdict, and follow-up work, and compare separate runs or an explicitly requested benchmark.
