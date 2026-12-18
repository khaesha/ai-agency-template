# AI Agency workflow

## Actions

These are natural-language instructions to the assistant. Resolve the action first, then load context for that action.

| Action | Orchestrator behavior |
| --- | --- |
| `Orchestrate: <context input>` | Apply the requested Agency action. When the input supplies only context, plan the work and stop before implementation. |
| `Delegate to <role>: <context input>` | Assign the scoped task to the named role and return its result. Apply model routing and the role's instructions. |
| `Read <ticket-id-or-url>` or `Read this <ticket-id-or-url>` | Resolve the primary ticket, use any additional input if supplied, and continue through preview by default. Use direct mode for a new run unless explicitly overridden. |
| `Plan <run-id>` | In direct mode, prepare the ticket record with acceptance criteria and a test plan. In backlog mode, prepare the backlog. Stop before implementation. |
| `Run <run-id> [PLAN-ID]` | Open or initialize the run. Execute the direct ticket or one eligible PLAN through preview. Continue the active PLAN first if there is one. |
| `Resume <run-id>` | Read the saved state. Continue active work when possible. If a decision is pending, show the preview. If only prepared work is queued, report what is ready. |
| `Status <run-id>` | Report state, the next eligible item, blockers, or the pending preview. Read only. |
| `Security audit <scope>` | Route the Security Audit role using [model routing](#model-routing) and report the findings and selected route. Read only. |
| `Record token usage <report or path>` | [Record the supplied usage](#record-token-usage) in the daily log. |
| `Approve / Request changes / Hold <run-id> <item-id> <revision>` | Apply the explicit decision to the current preview using the rules below. |
| `Apply improvement <run-id> <item-id> <proposal-id>` | Apply the named workflow change from the approved preview. Follow the improvement review rules below. |

Use a run ID made of lowercase letters, digits, and hyphens. Choose a clear ID if the user supplies a new scope and requests work without naming a run. Ask for identification if several existing runs match or a supplied ID already belongs to different work. Treat a repeat request for the same scope as a continuation. An explicit plan-and-run request authorizes both actions.

### Orchestrate a request

Read the input after `Orchestrate:` on the same line or later lines. If it specifies an Agency action, apply that action with its normal scope and stopping point. For example, `Orchestrate: Plan account-settings` prepares a plan and `Orchestrate: Run account-settings` executes through preview or a blocker. With context alone, select the mode using the intake rules, choose or reuse a run ID, and stop at the planning deliverable. Use project defaults if the prefix has no input, and ask for a ticket, task, or plan if the defaults provide no usable scope. Honor explicit read-only and plan-only instructions.

When `Orchestrate: Plan` or `Orchestrate: Run` identifies an issue-tracker ticket by ID or URL, use the ticket resolution rules below. Reuse its matching run if one exists and honor the requested stopping point.

### Read a ticket

Apply the `Read` shortcut when the request starts with `Read` or `Read this` and identifies one primary issue-tracker ticket. If the request contains only the shortcut, proceed using the ticket and applicable project defaults. Optional context, requirements, constraints, or supporting files and links may follow on the same line or later lines. Use supplied input in the scope, sources, and planning or QA briefs as applicable. Apply the intake rules to material conflicts. Treat reads of other links or files as ordinary read requests.

For a ticket ID, use the tracker configured in `agency/PROJECT.md` or one established by the project instructions or current context. A numeric reference such as `123` or `#123` needs an identified tracker and project or repository. If the ticket remains ambiguous, ask for the link or the missing tracker context. Read the ticket or an equivalent description provided by the user before implementing. Ask for the ticket text if access is unavailable and no equivalent description was supplied.

Honor an explicit summary or inspect-only request as read-only. If the user asks for a plan only, use the planning workflow and stop at its deliverable. Otherwise, follow [agency-orchestrate](../.agents/skills/agency-orchestrate/SKILL.md) through the human preview or a blocker. Reuse a run that matches the ticket's tracker identity and keep its saved mode. If none matches, choose a run ID and report it with the outcome.

If the item is `AWAITING_HUMAN`, route it through the preview decision before resuming execution or selecting another item. A direct run ends at `APPROVED`. Report an unknown or ineligible requested PLAN and its blocker before selecting any other work.

### Delegate a scoped task

Use the role name or name stem from [model routing](#model-routing) and the context after `Delegate to <role>:`. The context can start on the same line or a later line. Ask for the role or task if it is missing or ambiguous. Read the corresponding role file and resolve any referenced ticket or plan. Use the [role brief](#role-briefs-and-tool-output), routing, and fallback rules, including the main-session fallback when subagents are unavailable. Allow edits only as requested and within the role's responsibilities.

For a task tied to an existing run, use its criteria and dependencies and record the route and evidence in the relevant work record. For changes within that run, follow its readiness, verification, and preview rules. If the item is awaiting a human decision, handle that decision before making changes. For standalone tasks, report the route and result in the response. A delegation request authorizes the specified assignment. Starting or advancing the rest of the workflow still follows the usual run and human decision rules.

## Context by action

Find headings with a targeted search such as `rg -n '^#{1,3} ' agency/WORKFLOW.md`, then read the applicable sections by range or heading. Read `agency/PROJECT.md` when planning, executing, delegating, or recording usage. Read each role file and skill at the step that needs it. Reuse sections already in context when the file version is unchanged. Load additional sections when the run reaches a new phase or needs more evidence.

| Action | Sections and records to open |
| --- | --- |
| `Status` | [State and recovery](#state-and-recovery), current ticket or backlog and active PLAN as applicable, and the pending preview or blocker if needed to report it. |
| `Resume` or continuation of `Run` | Start with [State and recovery](#state-and-recovery) and the saved status, decisions, and evidence for the active item. Open the next incomplete phase below or the linked preview when a decision is pending. Reopen sources when scope changed, evidence is stale, or a fact needs verification. |
| New `Plan` or `Run`, including `Read` and `Orchestrate:` | Apply the relevant shortcut above. Open [Intake](#1-intake) and [Role delegation for small tickets](#role-delegation-for-small-tickets). Open [Prepare one review item](#2-prepare-one-review-item) for a direct ticket or a selected PLAN. Load [Implement and verify](#3-implement-and-verify) and [Preview and human decision](#4-preview-and-human-decision) when execution reaches those phases. |
| `Delegate to` or `Security audit` | Open the applicable role and shared assignment sections below. For `Delegate to`, also open the scoped delegation rules. If the task belongs to a saved run, check its state, scope, and any pending decision. |
| `Approve`, `Request changes`, or `Hold` | Open [Preview and human decision](#4-preview-and-human-decision) and the current review item and preview revision. Read implementation and verification sections if a recheck or revision is needed. Read [Workflow improvement review](#5-workflow-improvement-review) after approval. |
| `Apply improvement` | Open [Workflow improvement review](#5-workflow-improvement-review), the approved preview, and the named target. |
| `Record token usage` | Open [Record token usage](#record-token-usage), the supplied measurement, and the log format and affected date in `agency/TOKEN-USAGE.md`. |

For any role assignment, read [Model routing](#model-routing), [Role briefs and tool output](#role-briefs-and-tool-output), and [Subagent limits](#subagent-limits). Use [SimpleEnglish](#simpleenglish-for-english-deliverables) when it applies. Open [Record token usage](#record-token-usage) when completed counters are available for a write-enabled action.

## Optional external delegation

The default delegation provider is `native`. Read `External delegation provider` in `agency/PROJECT.md` before the first dispatch of each run and apply it to every role assignment, including a small direct ticket. The value is `native`, `command-code`, `opencode`, or an ordered fallback list such as `command-code, opencode`; try listed providers in that order. A prompt override takes precedence over the project default. Do not infer external selection merely because a CLI is installed. Only the Orchestrator invokes an external provider.

When the value names an external provider, route every role assignment through `agency/delegate_external.py` instead of the native named agents. Use a native subagent only when the prompt requests it or every listed external provider fails or is unavailable, and record the blocker and reason in the run's routing table. If a listed provider is skipped or fails before returning a result, record why the next provider or native route was used. Never record that external delegation was not used without a blocker.

For an external assignment, prepare the usual role brief and save it as a UTF-8 file under the run's scratch area or another suitable local path. The brief must be ready to work without the Orchestrator's session: state the goal and requested outcome, relevant files and paths, context already discovered, edit scope, acceptance criteria, available check commands, version under review, and stop conditions. Do not write a vague brief such as "investigate and fix the project"; the external CLI starts a new session and does not inherit the Orchestrator's conversation. From the installed project root, invoke `python3 agency/delegate_external.py --provider <provider> --role <role-stem> --brief <path>`. Pass `--tier standard|advanced` for Backend, Frontend, DevOps, Technical Writer, and QA. Explorer is always Standard; Planner, Code Reviewer, and Security Audit are always Advanced. Apply the same tier selection criteria as native routing. Set the provider's model IDs in `agency/delegation/runtime.json` or pass `--model <provider-model-id>` for this assignment. OpenCode's `free_only` setting rejects paid model IDs, including `--model` overrides. The runner refuses to start without an explicit model ID and passes it to the CLI. The timeout defaults to 15 minutes for Standard and 20 minutes for Advanced within a 30-minute ceiling; `--timeout` can override it up to the ceiling. It uses Command Code's plan permission mode or OpenCode's plan agent for Explorer, Planner, Code Reviewer, and Security Audit. Add `--read-only` for another read-only assignment, such as QA planning. Ensure the user has authorized the external provider and the assignment's edit scope before starting it; the external CLI uses its own credentials and permissions.

External assignments are default-deny for side effects. Do not ask the external agent to install or update dependencies, create helper scripts, change configuration files, dispatch other agents, or edit outside the assigned scope. The runner enforces action limits from `agency/delegation/runtime.json`: Command Code receives `--max-turns` and OpenCode receives a `steps` cap, returning an incomplete result when a cap is reached. OpenCode receives permission rules and writable Command Code runs use the macOS sandbox to deny dependency installs, protected configuration writes, and further delegation. When an assignment needs a restricted action, the agent must stop and report a blocker; the Orchestrator decides whether to make the change itself or issue a new assignment.

Before the first dispatch, check the environment with `python3 agency/delegate_external.py --provider <provider> --role <role> --preflight`; the runner also runs these checks automatically before launch. The check reports whether the bundled AI Agency skill files are readable, the provider CLI is installed, dependency manifests have local installs, and CodeGraph is available (`.codegraph/` plus the `codegraph` CLI or a provider MCP configuration). The runner refuses to start when required skill files or the provider CLI are missing and warns when dependencies appear incomplete. The report is included in the brief prompt and the trace. Mark CodeGraph unavailable unless every condition is met; reference CodeGraph in a brief only when the preflight reports it available. Install missing project dependencies in the Orchestrator before dispatch; do not ask the external agent to install them.

Command Code's `--print` mode blocks writes even with `--accept-edits`. For every writable Command Code assignment, the Orchestrator must add `--allow-headless-writes`; the runner then passes `--yolo` for that one CLI invocation and refuses to start without the flag. On macOS, the runner wraps that invocation in `sandbox-exec`: file writes are limited to the selected project directory, writes to `.git`, dependency directories, dependency manifests, lockfiles, tool configuration, `agency/delegation`, and `agency/runs` are denied, and file contents under the user's home directory are limited to the project and Command Code runtime and credentials. The runner refuses writable Command Code headless assignments on other operating systems until an equivalent OS sandbox is implemented. `--yolo` bypasses Command Code's own permission prompts, so dispatch this route only when the user has authorized it. If authorization is missing, do not start the assignment; explain the blocker and seek a route the user authorizes. For a read-only assignment under a normally writable role, add `--read-only`. OpenCode does not require this flag for scoped edits.

Count each external invocation as one active assignment and one new agent under [Subagent limits](#subagent-limits). Record its provider, role, tier, requested model ID, task, command, and pending state before launch. The runner requests `low` effort for Command Code Standard and `medium` for Command Code Advanced. It leaves OpenCode free-model thinking at the model or client default until supported variants are verified. Record the requested effort where applicable; record an effective thinking level only when the provider confirms it. Record the exit status, reported model if available, and evidence afterward. Do not place secrets in the brief or command arguments. Keep the brief's paths and edit scope narrow, and tell the external agent to return requests for broader access, further delegation, or additional work to the Orchestrator. Read-only CLI modes are provider controls, not proof that the workspace stayed unchanged; inspect the actual diff after every invocation, including read-only ones. For writable work, reject out-of-scope edits and run the required QA and reviews before preview. A nonzero exit, timeout, cap hit, missing CLI, unexpected diff, or incomplete result is a blocker to assess; never silently rerun the same assignment with native delegation or another provider. A zero exit code does not prove that the assignment was completed: Command Code can return zero after reporting a permission blocker. The Orchestrator still owns run records, scope decisions, and the human preview. Native client model-family ceilings do not define model IDs for external providers. If the CLI does not confirm the effective model, record the configured or overridden ID as requested and mark the effective model unverified. Apply any project-specific cost or model constraint before dispatch.

Each runner invocation appends one JSON Lines record to `agency/runs/delegation-usage.jsonl`, or to the path given by `--trace` relative to the project root. The record contains the provider, role, tier, model, read-only flag, brief path, timeout, configured limits, start and finish time, duration, exit code, status (`completed`, `limit`, `failed`, `timeout`, or `error`), whether a limit was reached, available request and tool-call counts, stop reason, token usage when the provider reports it, and a short result summary. Use this per-assignment record with the routing entry to attribute usage; never treat a monthly or account total as the cost of one assignment. Add completed token measurements to [agency/TOKEN-USAGE.md](TOKEN-USAGE.md) when the provider reports them.

## Role briefs and tool output

- For every role assignment, include the requested outcome, relevant acceptance criteria (AC) IDs where available, applicable checks, and any authorized writable areas. Point to exact paths, headings, or ticket sections for the requirements, contracts, and evidence the role needs. Quote a short excerpt when the role cannot access the source. Include the version under review for QA and reviews. Ask each role to open only the relevant sections first and expand the search when a dependency, finding, or requirement calls for it.
- For a follow-up to the same agent, send the changed files or diff reference, affected criteria, and remaining checks. For a new agent, also give the baseline and links to prior evidence needed for the assignment. Carry forward open findings and unchanged constraints. QA and reviewers inspect the actual changes and verify relevant evidence independently.
- In the main session and in each role brief, request concise tool output. Use targeted searches, bounded file reads, and concise test or build reporters when available. Capture long diagnostic logs in scratch when needed and inspect relevant excerpts. Preserve the command's exit status when filtering its output. Summarize command, result, relevant failures, and evidence location or reproduction steps. Read more output if the excerpt omits evidence needed to diagnose a failure or support a verdict. Carry required evidence into the run record, and pass the next role a reference and the relevant findings.

## Subagent limits

The Orchestrator can run up to **2 subagents at a time** in its session. There is **no default limit on new subagents per run ID**. Apply a lower concurrent limit or an explicit creation cap from `agency/PROJECT.md` or the prompt to every role assignment, including native and external agents, targeted delegation, and follow-up work. For multiple supplied limits of the same type, use the lowest nonnegative whole number. A blank or `N/A` creation value means no creation cap. If either effective limit is `0`, do all role work in the main session. Only the Orchestrator dispatches subagents. Tell delegated roles to return any further delegation needs to the Orchestrator.

- Before dispatch, check active assignments. An assignment starting or still in progress occupies one slot, including work given to a reused agent. When slots are full, wait for a result before dispatching more; do not move ready role work to the main session merely to reserve a future slot. Honor any lower client limit. Keep the existing dependency and workspace checks for parallel implementation.
- Reuse an available agent from the same run when its role, model tier, and context fit. Reuse occupies a slot while the assignment runs. It uses no additional creation allowance. When an explicit creation cap is reached and no suitable agent can be reused, do the assignment in the main session with the role instructions and record the fallback. Complete the applicable QA, review, and audit steps using the usual evidence rules.
- For a write-enabled saved run, keep one creation log in `agency/runs/<run-id>/SUBAGENTS.md`. Include the run's mode and primary source or scope so a repeat request can find the run even if intake stopped before the ticket or backlog was written. Record the role, task, and pending status before each spawn. Update that entry with the result and the agent ID when supplied. Count successful creations and any attempts still pending. Release a pending entry only if the client confirms that no agent was created. Keep successful entries after agents finish or close.
- Read the log before any further dispatch for that run ID. `Plan`, `Run`, `Resume`, later PLANs, and preview revisions share any explicit creation cap. For older runs without a log, recover prior creations from available routing records and client history only when a creation cap applies. An unknown historical count does not block new delegation when creation is uncapped. Verify that previous assignments have stopped before editing overlapping files.
- For a standalone or read-only assignment, apply the same concurrent limit and track creations in the session. Keep read-only requests read-only; do not update a saved run's creation log for them. When an explicit creation cap applies and the historical count cannot be established without writing, use a suitable existing agent or the main session. With no creation cap, delegate the read-only role and report its route in the response.

<a id="main-session-for-small-tickets"></a>

## Role delegation for small tickets

Delegate applicable role work by default, including a clear, small direct ticket. Assign Planner for intake and ticket or PLAN preparation, QA for test planning and final verification, and the relevant implementation role for the edit. Do not use ticket size, one implementation owner, or known checks as a reason to skip a specialist. Apply the existing Code Reviewer and Security Audit triggers; they are not automatic for every small ticket. A request for the [Codex QA pilot](#codex-qa-reasoning-pilot) authorizes that QA route when it qualifies.

Before each dispatch, announce the role, tier, and reason. Use a configured named agent when available, then a suitable generic agent with the role file. Use the main session only for an explicit single-session request, an effective limit of `0`, or unavailable delegation routes. Explain and record each fallback, apply the role instructions and required skills, and label main-session QA `single-session QA` in the preview. On resume, reassess older main-session fallback decisions before assigning remaining work. Keep verified evidence that still applies.

## Record token usage

At the end of a write-enabled Agency action, the Orchestrator records completed usage measurements already available for that work in [agency/TOKEN-USAGE.md](TOKEN-USAGE.md). Use its daily total and role breakdown, and match measurements to role assignments using the run record or client thread. Keep read-only actions read-only. If the client exposes usage only after the response or outside the assistant session, enter the report later with `Record token usage <report or path>`. Use the same action for a report pasted into the prompt. Allow the user to supply the measurement time, run ID, client, agent role, or measurement scope when the report omits them. Keep the work outcome independent of usage availability.

For `Record token usage`, update only the log. From structured reports, read the usage fields and the metadata needed to identify the measurement. If the supplied report has no attributable, completed token measurement, identify the missing data and leave the log as is. If the log is missing, create it using the daily format and rules from the source template. Preserve existing entries when appending a measurement or adding a date section.

## SimpleEnglish for English deliverables

[Technical Writer](roles/TECHNICAL-WRITER.md) applies the [bundled SimpleEnglish skill](skills/simple-english/SKILL.md) by default when writing or revising English documentation, including in single-session runs. For other roles, apply it in the main session or include the skill path and the intended deliverable in the role brief when clearer English would help the reader.

| Role | Example deliverables |
| --- | --- |
| Orchestrator or Planner | Preview summaries, stakeholder questions, or acceptance criteria. |
| DevOps | Deployment or rollback instructions and incident summaries. |
| QA | Bug reproduction steps or test results. |
| Frontend or Backend | User-facing interface text, error messages, or API guidance for integrators. |
| Code Reviewer or Security Audit | Finding impact and remediation. Preserve severity, evidence, and certainty. |

Apply Plain mode to the assigned prose. Use Strict mode when the user explicitly requests Simplified Technical English (ASD-STE100). Preserve technical terms, commands, identifiers, exact quotes, and the meaning and certainty of requirements. Keep the required output format and follow the project's terminology and style.

## 1. Intake

1. Read the current request, project instructions, and available inputs. Apply per-run overrides to `agency/PROJECT.md`. Ignore blank or `N/A` values. For a continuing run, use its recorded mode, sources, and decisions unless the user explicitly revises the scope. A ticket, task text, external link, or existing plan can be the only input. Find the relevant code and tests for implementation context when available. Use the [Explorer route](#read-only-exploration) when a scoped search would help.
2. Record source references and the scope in English. Preserve original quotes and source material. If a tracker link is unavailable, use an equivalent description supplied by the user or ask for the missing text when necessary. For an incomplete ticket, use the repository for established conventions and current behavior. Record reversible assumptions. Ask a focused question only when unresolved ambiguity materially affects scope, expected behavior, a contract, compatibility, or a required check. Mark the affected item `BLOCKED` and proceed with independent in-scope work where possible.
3. Respect an explicit `direct` or `backlog` selection. In `auto`, choose direct for one reviewable outcome, even when it touches multiple code areas. Choose backlog for several independently reviewable outcomes. If the user supplies an existing plan, reuse its requirements, tasks, and dependencies where applicable. Derive missing criteria or checks from the input and repo evidence.
4. Use `agency-plan` to prepare the chosen format. Apply [model routing](#model-routing) and delegate Planner by default, including for a small direct ticket. Write the record using the matching template in `agency/templates/`.

| Mode | Run record under `agency/runs/<run-id>/` | Review item ID |
| --- | --- | --- |
| Direct | `TICKET.md` holds scope, status, criteria, checks, implementation, and QA. Add steps inside that record if several owners are needed. | `TICKET`. Keep the external ticket ID in the source field. |
| Backlog | `BACKLOG.md` lists PLANs in order, with their dependencies. Create `plans/PLAN-001.md` and `tasks/PLAN-001-T01.md` when preparing a selected PLAN. | A stable ID such as `PLAN-001`. |

The Orchestrator owns run documents. Preserve existing IDs, history, and verified results when updating queued scope. For an active item with a revised scope, update the work record, revisit affected criteria and checks, and invalidate stale evidence before rerunning.

## 2. Prepare one review item

- For backlog runs, select the named or first eligible PLAN. Dependencies must be `APPROVED` and scope blockers resolved. Record it as the active PLAN. Prepare its scope, acceptance criteria (AC), and implementation tasks with one owner per task. Use the Planner routing from intake for a delegated PLAN breakdown. Use stable task IDs within a PLAN and stable AC IDs within each review item.
- For direct runs, use the ticket as the implementation brief when one owner can complete it. For work spanning layers, assign ordered steps inside `TICKET.md`.
- Assign [DevOps](roles/DEVOPS.md) to changes in CI/CD, build or packaging automation, infrastructure, deployment configuration, or operational observability. For work that also changes application behavior, record which role owns each change and any dependencies between them.
- Check documentation impact for a direct ticket or selected PLAN. Look for existing documentation covering the behavior that will change, such as an API contract, setup command, or operational procedure. When documentation is an explicit deliverable or the planned change would make existing documentation inaccurate, record the in-scope paths or sections and what must change in the same ticket or PLAN. Add an observable acceptance criterion and assign the work to [Technical Writer](roles/TECHNICAL-WRITER.md). Schedule documentation verification after the relevant implementation or authoritative source is available. Record affected documentation explicitly excluded from scope as a limitation.
- For shared files or contracts, identify one owner per file and settle the relevant interface, errors, access rules, and compatibility before dispatching dependent work.
- During planning, identify whether the user requested a security audit for this work item or whether the planned change affects a trust boundary, access control, secrets, sensitive data, or deployment permissions. When either applies, record the reason and review scope in `TICKET.md` or the selected PLAN, and include any observable security requirements in the acceptance criteria.
- Save the scope and criteria, then apply [model routing](#model-routing) for QA test planning. Have QA use `agency-verify` to prepare a test plan before implementation. Map each AC to an expected result, a repeatable check, and any setup or fixture it needs. Mark checks required or optional. Reuse a prepared test plan when the relevant scope and setup still match. For a direct `Plan` request, stop here with the item `QUEUED` if ready.
- When execution begins, keep a baseline of the affected code and any existing local changes before editing. A Git HEAD and a description of relevant local edits work for a Git repo. Otherwise, use the relevant file state. Set the review item to `IN_PROGRESS`.

## 3. Implement and verify

Apply [model routing](#model-routing) to assignments in this stage, including implementation, QA verification, and follow-up reviews or audits. Use the [small-ticket delegation rules](#role-delegation-for-small-tickets) when the scope is bounded.

1. Before assigning implementation edits to Backend, Frontend, or DevOps, check that `agency/skills/ponytail/SKILL.md` is readable in the workspace. The bundled file is required, including in single-session mode. Apply Ponytail in `full` mode by default and pass any explicit user mode override in the role brief. If the file cannot be read, set the review item to `BLOCKED` before the affected edits and report the path. Resume implementation once the file is restored and readable.
2. Use a [scoped role brief](#role-briefs-and-tool-output) for each implementation assignment. Use `TICKET.md` as the source for direct work. Run sequentially by default. Parallel work requires satisfied dependencies, disjoint write scopes, and a workspace that supports it. For deployment changes, record the [DevOps handoff](roles/DEVOPS.md) in the ticket or task and include it in the QA and any code review briefs.
3. Inspect the integrated changes. Route them to [Code Reviewer](roles/CODE-REVIEWER.md) when the user requests a review or the change materially affects a shared contract, a data migration, or design across modules. Give the reviewer the baseline, scope, relevant criteria and contracts, and a commit or relevant file hashes for the reviewed version. Send findings that break agreed requirements or contracts to the assigned owner and review the affected fixes before final QA and any security audit.
4. Route QA against the criteria and actual workspace state. Record commands or reproduction steps and observed results. For several tasks, verify the integrated outcome and reuse current task evidence when it covers the same behavior.
5. Before preview, apply the security audit triggers from planning to the actual changes. If an audit is newly needed or its scope has changed, update the work record and revisit affected criteria and QA checks. Run any new or changed required checks. Give Security Audit the scope, relevant project constraints, and the version to review. Use a commit that contains the exact reviewed content or hashes of the relevant files, including added files and markers for deletions. Use [the role brief](roles/SECURITY-AUDIT.md) for delegated and single-session reviews.
6. Send failures and regressions back to the assigned owner, then rerun the affected checks. Send security findings that invalidate required criteria or checks back through the same process. If a required check cannot run, try a check that provides equivalent evidence. Record the gap as a blocker if required evidence is still missing.
7. Before creating a preview, apply the Code Reviewer and security audit triggers to the final changes. Route any newly applicable review and recheck the affected scope when a fix or other edit changes reviewed files, relevant dependencies or configuration, or expands the review scope. Reuse earlier evidence for unaffected areas after confirming its inputs still match. Mark a finding fixed only when the follow-up review or audit confirms it. Route follow-up findings back through the applicable remediation step and rerun affected checks. Record the reviewed scope, version references, findings, remediation status, and coverage limits in the preview.
8. Create a preview once each required AC has adequate evidence, each applicable review covers the relevant changes at the previewed version, and, in backlog mode, all implementation tasks are `VERIFIED`. Record missing required review or audit evidence as a blocker.

Use named specialists when configured and supported. Otherwise, give a generic subagent the corresponding file from `agency/roles/` and the task brief. If delegation is unavailable, perform the roles sequentially in the main session. Record `single-session QA` when QA runs in the main session. For chat without workspace access, provide draft changes or review steps and request the needed execution evidence. Mark checks as `NOT_RUN` until there is an actual result.

### Model routing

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

Apply the [role brief and output rules](#role-briefs-and-tool-output) to every assignment and the [subagent limits](#subagent-limits) before dispatch. Reuse a suitable agent or start the selected named agent with its configured model and effort when capacity allows. If the named route is unavailable or exceeds either ceiling, try a suitable generic agent with the role file before using the main-session fallback. For an Advanced assignment, use a generic subagent only if an equivalent model within both ceilings is available. Record why each delegated route was unavailable. If the only remaining route is a main session above either ceiling, ask the user to adjust the session settings and continue any independent work with an available route.

For a role with both tiers, tell the Standard agent to pause and return its work and evidence if it uncovers an Advanced condition. Reassess the scope and hand the remaining work to the Advanced variant with the findings, outstanding checks, and current diff if there are edits. Follow the existing scope and verification rules before continuing. A routine fix or retest following a known failing check can stay with its current agent.

Record each route with the role, phase or task, tier, selected agent, and a short reason. Include a fallback or escalation and its reason when it occurs. Record the effective model and effort when the client confirms them. Keep the client thread or turn reference when available for matching usage to an assignment.

- Use `TICKET.md` for direct runs. In backlog mode, use `BACKLOG.md` for initial planning, the selected PLAN for its planning and item-level verification or review, and the task file for task-level assignments.
- Record the choice before dispatch when its record exists or when creating a new record from planning. Record main-session planning as a fallback with its reason. Report standalone audit routing in the response and keep the workspace read only.
- On resume, reassess older main-session fallback decisions before assigning remaining work. Reuse an applicable delegated route within the current ceilings and append changes with their reason. For older records without routing entries, choose and record the route when the next assignment is ready.

#### Read-only exploration

Use the [Explorer role](roles/EXPLORER.md) when the Orchestrator needs a scoped group of related searches, or when the user asks to delegate exploration. Do quick lookups in the active session. Give the Explorer one question and the relevant paths, symbols, URLs, or search boundaries. For example, ask it to find an endpoint, its callers, and the tests that exercise it.

Use `agency_explorer` on Codex with Luna at `low` or `agency-explorer` on Claude Code with Haiku at `low`. The Explorer uses the search and read tools the client makes available. Apply the [subagent limits](#subagent-limits), reuse a suitable Explorer when available, and leave capacity for remaining required assignments.

If the route or a needed tool is unavailable, gather the remaining evidence in the main session. When both slots are occupied, wait for capacity instead of moving a ready Explorer assignment to the main session. Use the same read-only role brief for a fallback, including on clients without a native Explorer. For an explicit delegation, report the route used. Follow the original action's scope and stopping point when the findings call for work beyond exploration.

#### Codex QA reasoning pilot

Enable the pilot for a review item by explicitly requesting it, for example `Run <run-id> with the Codex QA reasoning pilot`. Record that choice in the current item and reuse it for that item on resume. Use it only for a Codex QA verification or retest assignment with predefined commands or steps, known setup, and expected results. Apply the existing subagent limits and choose `agency_qa_checks_low` for that assignment when available. Otherwise use standard routing. QA planning uses the normal route. If verification needs new test design or diagnosis, return the evidence and remaining questions to the Orchestrator and reroute to Standard or Advanced QA as appropriate.

Record the model and reasoning effort when confirmed, and add available QA counters to the token log. The pilot runs with the same model and `low` effort as Standard QA. If comparing the two routes, use the same checks and expected evidence to assess the focused QA brief. Compare input, cached input, and output counts together with acceptance-criteria coverage, verdict, and any follow-up work. Compare separate runs or an explicitly requested benchmark.

## 4. Preview and human decision

1. Save `previews/<item-id>-r01.md` and increment the revision for each replacement preview. Include changes, links to evidence, review steps, and a reference to the verified result. For deployment changes, link the DevOps handoff and summarize validation gaps. Use a commit that covers the reviewed content, or hashes of relevant files, including new files and markers for deletions. Record the versions or snapshots of relevant input, contracts, and criteria.
2. Set the current item to `AWAITING_HUMAN`, link the preview from the run record, and end execution. Report the run ID, item ID, revision, and how to review it.
3. Accept an explicit decision for the current preview. Use implied IDs only if the reply clearly identifies one pending preview. If the user gives an older revision, show the current one and wait for a decision. Before approval, confirm that the relevant verified result and scope still match. If either changed, reverify the affected work, repeat affected code review or security audit as applicable, and produce a new revision for review.
4. Record the decision in the preview and update the run record. If a decision was already applied, confirm the recorded state without duplicating it. Preserve past previews.

| Decision | Result |
| --- | --- |
| `APPROVE` | Set the item to `APPROVED`. For a backlog run, clear the active PLAN. Review workflow improvements before any requested continuation. Continue to another PLAN only when the user also asks to run it. Merging, deployment, and publication require their own instructions. |
| `REQUEST CHANGES` | Record the feedback and return the same item to `IN_PROGRESS`. Update affected criteria or steps, reimplement as needed, and rerun QA. Pause affected work if a material scope decision remains unresolved. Issue a new preview revision. |
| `HOLD` | Record the hold and keep the item at `AWAITING_HUMAN` with the same preview. |

## 5. Workflow improvement review

After approving a ticket or PLAN, review its QA findings, retries, handoffs, and human feedback. Compare any suspected gap with the project defaults and the role or skill used. If the gap could recur, look for related evidence in earlier approved previews.

- Record an observation when a finding may recur but the evidence is limited. Propose an edit when the same gap affects more than one work item or a standing project requirement is confirmed by the owner or repo instructions. Keep ticket-specific findings in the run. Record `No update recommended` when the review finds no reusable improvement.
- Use `agency/roles/` for changes to responsibilities or handoff expectations, `.agents/skills/` for changes to repeatable procedures, and `agency/PROJECT.md` for project-specific paths, commands, or conventions. Prefer a small edit in the local project that produced the evidence.
- Write the outcome in the approved preview's **Workflow improvement review** section. For each new proposal, record an ID such as `IMP-01`, the target file, the exact edit, links to the evidence, and the expected benefit. Mark it `PENDING` and report its ID to the user. If the same change is already pending, link to its original preview and report the original run, item, and proposal IDs. On repeated approval, finish a missing review or report the recorded outcome.

An approved work item and its improvement proposals have separate decisions. Pending proposals leave the work item approved and any requested continuation can proceed.

On `Apply improvement`, locate the named proposal in the approved preview. For a `PENDING` proposal, compare the proposed edit with the current project files. Apply only the selected edit when it still fits, then verify the diff and mark it `APPLIED` in that preview. If later changes make the proposal unnecessary or require a different edit, report why and mark it `SUPERSEDED`. Obtain approval for any replacement proposal. A repeated apply request reports the recorded result.

## State and recovery

- The source of truth is the status field in `TICKET.md` for direct runs and the PLAN row in `BACKLOG.md` for backlog runs. Review states are `QUEUED`, `IN_PROGRESS`, `BLOCKED`, `AWAITING_HUMAN`, and `APPROVED`. Keep at most one active PLAN per run. A PLAN blocked before selection can return to `QUEUED` once unblocked. A blocked active item resumes at its last incomplete stage.
- For separate backlog task files, use `READY`, `IN_PROGRESS`, `CHANGES_REQUESTED`, `BLOCKED`, and `VERIFIED`. Schedule dependent tasks after prerequisite work is verified or the prerequisite is demonstrated available. Keep dependencies acyclic.
- Write status, evidence, and decisions as they become available. On resume, check the records against the workspace. Preserve unrelated edits and completed in-scope work. Recover missing state from evidence where possible. Explicit user decisions are the basis for an approved state.
- Use one active Orchestrator session per run. Use separate checkouts or schedule overlapping work sequentially when multiple runs edit the same code.
