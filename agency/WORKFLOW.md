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
| `Security audit <scope>` | Route the Security Audit role using [model routing](model-routing.md#model-routing) and report the findings and selected route. Read only. |
| `Record token usage <report or path>` | [Record the supplied usage](#record-token-usage) in the daily log. |
| `Approve / Request changes / Hold <run-id> <item-id> <revision>` | Apply the explicit decision to the current preview using the rules below. |
| `Apply improvement <run-id> <item-id> <proposal-id>` | Apply the named workflow change from the approved preview. Follow the improvement review rules below. |
| `Uninstall AI Agency` | Follow [Uninstall an existing installation](#uninstall-an-existing-installation). Not a run: remove only installed template files and keep the project unchanged. |

Use a run ID made of lowercase letters, digits, and hyphens. Choose a clear ID if the user supplies a new scope and requests work without naming a run. Ask for identification if several existing runs match or a supplied ID already belongs to different work. Treat a repeat request for the same scope as a continuation. An explicit plan-and-run request authorizes both actions.

### Orchestrate a request

Read the input after `Orchestrate:`. If it specifies an Agency action, apply it with its normal scope and stopping point. With context alone, select the mode using intake rules, choose or reuse a run ID, and stop at the planning deliverable. Use project defaults when the prefix has no input, ask for a ticket, task, or plan when no usable scope exists, and honor explicit read-only and plan-only instructions.

When `Orchestrate: Plan` or `Run` names an issue-tracker ticket, use the ticket resolution rules below, reuse a matching run, and honor the requested stopping point.

### Read a ticket

Apply the `Read` shortcut when the request starts with `Read` or `Read this` and identifies one primary issue-tracker ticket. With only the shortcut, use the ticket and applicable project defaults. Optional context, requirements, constraints, or supporting files and links may follow; use supplied input in the scope, sources, and briefs. Apply intake rules to material conflicts, and treat other link or file reads as ordinary read requests.

Use the tracker configured in `agency/PROJECT.md` or one established by project instructions or current context. A numeric reference needs an identified tracker and project or repository; if ambiguous, ask for the link or missing tracker context. Read the ticket or an equivalent user-provided description before implementing, and ask for ticket text when access is unavailable.

Honor explicit summary or inspect-only requests as read-only. For plan-only requests, stop at the planning deliverable. Otherwise follow [agency-orchestrate](../.agents/skills/agency-orchestrate/SKILL.md) through preview or a blocker. Reuse a matching tracked run and keep its saved mode; if none matches, choose a run ID and report it with the outcome.

If the item is `AWAITING_HUMAN`, route it through the preview decision before resuming or selecting another item. A direct run ends at `APPROVED`. Report an unknown or ineligible requested PLAN and its blocker before selecting other work.

### Delegate a scoped task

Use the role name or name stem from [model routing](model-routing.md#model-routing) and the context after `Delegate to <role>:`. Ask for the role or task if missing or ambiguous. Read the corresponding role file and resolve any referenced ticket or plan. Use the [role brief](#role-briefs-and-tool-output), routing, and fallback rules, including main-session fallback. Allow edits only as requested and within the role's responsibilities.

For an existing run, use its criteria and dependencies and record the route and evidence in its work record; follow its readiness, verification, and preview rules and handle pending human decisions first. For standalone tasks, report the route and result. A delegation authorizes only the specified assignment; starting or advancing the rest of the workflow still follows run and human decision rules.

## Context by action

Load only what the current action needs:

- Find headings with a targeted search such as `rg -n '^#{1,3} ' agency/WORKFLOW.md`, then read the applicable sections by range or heading. Reuse unchanged sections already in context and open more only when a new phase or evidence needs it.
- Read `agency/PROJECT.md` when planning, executing, delegating, or recording usage. Pass only the applicable rows to role briefs; do not paste the whole file.
- Do not load `README.md` during a run. Open [the external delegation guide](delegation/README.md) only when `External delegation` is `on` and an external provider is selected, and `agency/TOKEN-USAGE.md` when recording usage.
- Read each role file and its referenced skill at the step that needs it. Delegated role assignments read only their role file, referenced skills, the brief, and task-scoped files. They do not read `WORKFLOW.md` or `README.md`.

| Action | Sections and records to open |
| --- | --- |
| `Status` | [State and recovery](#state-and-recovery), current ticket or backlog and active PLAN as applicable, and the pending preview or blocker if needed to report it. |
| `Resume` or continuation of `Run` | Start with [State and recovery](#state-and-recovery) and the saved status, decisions, and evidence for the active item; open the next incomplete phase or pending preview. Reopen sources when scope changed, evidence is stale, or a fact needs verification. |
| New `Plan` or `Run`, including `Read` and `Orchestrate:` | Apply the relevant shortcut above. Open [Intake](#1-intake), [Role delegation for small tickets](#role-delegation-for-small-tickets), and [Prepare one review item](#2-prepare-one-review-item) as applicable. Load [Implement and verify](#3-implement-and-verify) and [Preview and human decision](#4-preview-and-human-decision) when execution reaches those phases. |
| `Delegate to` or `Security audit` | Open the applicable role and shared assignment sections below. For `Delegate to`, also open the scoped delegation rules. If the task belongs to a saved run, check its state, scope, and any pending decision. |
| `Approve`, `Request changes`, or `Hold` | Open [Preview and human decision](#4-preview-and-human-decision), the current review item, and the preview revision. Read implementation and verification sections if a recheck or revision is needed, and [Workflow improvement review](#5-workflow-improvement-review) after approval. |
| `Apply improvement` | Open [Workflow improvement review](#5-workflow-improvement-review), the approved preview, and the named target. |
| `Record token usage` | Open [Record token usage](#record-token-usage), the supplied measurement, and the log format and affected date in `agency/TOKEN-USAGE.md`. |

For any role assignment, read [model routing](model-routing.md#model-routing), [Role briefs and tool output](#role-briefs-and-tool-output), and [Subagent limits](#subagent-limits). Use [SimpleEnglish](#simpleenglish-for-english-deliverables) when it applies. When `External delegation` is `on` and `External delegation provider` names an external provider, open [the external delegation guide](delegation/README.md) before the first dispatch. Open [Record token usage](#record-token-usage) when completed counters are available for a write-enabled action.

## Optional external delegation

`External delegation` in `agency/PROJECT.md` is an `off`/`on` switch, `off` by default, and `External delegation provider` defaults to `native`. Read both rows before the first dispatch of each run. A prompt override takes precedence. Do not infer external selection merely because a CLI is installed. Only the Orchestrator invokes an external provider.

When the switch is `on`, an external provider is named, and no prompt override selects native, route only Backend and Frontend role assignments through `agency/delegate_external.py`; use native delegation for every other role. The runner rejects roles outside `external_roles` in `agency/delegation/runtime.json` (currently `backend` and `frontend`). When `External delegation` is `off` or the provider row is `native`, use native delegation for all roles. For an eligible Backend or Frontend assignment, use native only when the prompt requests native or every listed provider fails or is unavailable; record the reason, and never record that external delegation was not used for an eligible role without a reason or blocker. If a listed provider is skipped or fails before returning a result, record why the next provider or native route was used. Never silently rerun a failed assignment through another route.

Before dispatch, write a ready-to-work brief under the run scratch area or another local path. Include the goal and requested outcome, relevant files and paths, discovered context, edit scope, acceptance criteria, available checks, version under review, and stop conditions. The external CLI starts a new session and does not inherit the Orchestrator's conversation. Keep secrets out of the brief and arguments, keep paths and edit scope narrow, and tell the agent to return requests for broader access, dependencies, configuration changes, or further delegation to the Orchestrator. Confirm the user authorized the provider and edit scope.

External assignments are default-deny for side effects. The runner enforces turn or step limits, preflight checks, and the OS sandbox for writable Command Code runs. Writable Command Code assignments require `--allow-headless-writes`, which passes `--yolo` and needs macOS; do not dispatch without authorization. Count each invocation as one active assignment and new agent under [Subagent limits](#subagent-limits). Record the provider, role, tier, requested model ID, task, command, and pending state before launch; record the exit status, reported model when available, and evidence afterward. Record the requested effort where applicable and the effective thinking level only when the provider confirms it. Native client model-family ceilings do not define external model IDs.

Inspect the workspace diff after every invocation, including read-only ones; read-only modes are provider controls, not proof that the workspace stayed unchanged. Reject out-of-scope edits and run required QA and reviews before preview. A nonzero exit, timeout, cap hit, missing CLI, unexpected diff, or incomplete result is a blocker. A zero exit does not prove completion. The Orchestrator still owns run records, scope decisions, and the human preview. Add reported token counts to [agency/TOKEN-USAGE.md](TOKEN-USAGE.md). Each invocation appends a JSONL trace to `agency/runs/delegation-usage.jsonl` or the `--trace` path; use it to attribute usage to one assignment.

## Role briefs and tool output

- For every role assignment, include the requested outcome, relevant acceptance criteria (AC) IDs where available, applicable checks, and any authorized writable areas. Point to exact paths, headings, or ticket sections for the requirements, contracts, and evidence the role needs. Do not paste `WORKFLOW.md`, `PROJECT.md`, `README.md`, or whole ticket, PLAN, or task records into a brief; pass record paths, AC IDs, applicable rows, and check commands. Quote a short excerpt only when the role cannot access the source. Include the version under review for QA and reviews. Ask each role to read only the relevant sections first and expand when a dependency, finding, or requirement calls for it. A role reads only its role file, referenced skills, the brief, and task-scoped files.
- For a follow-up to the same agent, send the changed files or diff reference, affected criteria, and remaining checks. For a new agent, also give the baseline and links to prior evidence needed for the assignment. Carry forward open findings and unchanged constraints. QA and reviewers inspect the actual changes and verify relevant evidence independently.
- In the main session and in each role brief, request concise tool output. Use targeted searches, bounded file reads, and concise test or build reporters when available. Capture long diagnostic logs in scratch when needed and inspect relevant excerpts. Preserve the command's exit status when filtering its output. Summarize command, result, relevant failures, and evidence location or reproduction steps. Read more output if the excerpt omits evidence needed to diagnose a failure or support a verdict. Carry required evidence into the run record, and pass the next role a reference and the relevant findings.

## Subagent limits

The Orchestrator runs up to **2 subagents at a time**. There is **no default limit on new subagents per run ID**. Apply a lower concurrent limit or an explicit creation cap from `agency/PROJECT.md` or the prompt to every role assignment, including native, external, targeted, and follow-up work. For multiple limits of the same type, use the lowest nonnegative whole number. A blank or `N/A` creation value means no creation cap. If either effective limit is `0`, do all role work in the main session. Only the Orchestrator dispatches subagents; tell delegated roles to return further delegation needs to the Orchestrator.

- Before dispatch, check active assignments. Any starting or in-progress assignment, including work given to a reused agent, occupies a slot; wait for a result before dispatching more when slots are full. Do not move ready work to the main session merely to reserve a slot. Honor lower client limits and keep dependency and workspace checks for parallel work.
- Reuse an agent from the same run when role, model tier, and context fit; reuse uses no creation allowance. When a creation cap is reached and no suitable agent can be reused, do the assignment in the main session with the role instructions and record the fallback. Complete required QA, review, and audit steps.
- For a write-enabled saved run, keep one creation log in `agency/runs/<run-id>/SUBAGENTS.md`. Include the run's mode and primary source or scope, record the role, task, and pending status before each spawn, and update the result and agent ID. Count successful creations and pending attempts; release a pending entry only if the client confirms no agent was created. Keep finished entries.
- Read the log before further dispatch for that run ID. `Plan`, `Run`, `Resume`, later PLANs, and preview revisions share any explicit creation cap. For older runs without a log, recover counts from routing records and client history only when a cap applies; an unknown count does not block uncapped delegation. Confirm prior assignments stopped before editing overlapping files.
- Standalone or read-only assignments follow the same concurrent limit and session tracking. Keep them read-only and do not update a saved run's creation log. With a cap and unknown history, use an existing agent or the main session; without a cap, delegate and report the route.

<a id="main-session-for-small-tickets"></a>

## Role delegation for small tickets

Delegate applicable role work by default, including a clear, small direct ticket. Assign Planner for intake and ticket or PLAN preparation, QA for test planning and final verification, and the relevant implementation role for the edit. Do not use ticket size, one implementation owner, or known checks as a reason to skip a specialist. Apply the existing Code Reviewer and Security Audit triggers; they are not automatic for every small ticket. A request for the [Codex QA pilot](model-routing.md#codex-qa-reasoning-pilot) authorizes that QA route when it qualifies.

Before each dispatch, announce the role, tier, and reason. Use a configured named agent when available, then a suitable generic agent with the role file. Use the main session only for an explicit single-session request, an effective limit of `0`, or unavailable delegation routes. Explain and record each fallback, apply the role instructions and required skills, and label main-session QA `single-session QA` in the preview. On resume, reassess older main-session fallback decisions before assigning remaining work. Keep verified evidence that still applies.

## Record token usage

At the end of a write-enabled Agency action, record completed usage measurements already available for that work in [agency/TOKEN-USAGE.md](TOKEN-USAGE.md), using its daily format, attribution rules, and log time zone. Match measurements to role assignments through the run record or client thread. Keep read-only actions read-only. If the client exposes usage only after the response or outside the session, record it later with `Record token usage <report or path>`.

For `Record token usage`, update only the log. From structured reports, read the usage fields and the metadata needed to identify the measurement. If the report has no attributable, completed measurement, identify the missing data and leave the log as is. If the log is missing, create it from [agency/TOKEN-USAGE.md](TOKEN-USAGE.md) and preserve existing entries when adding a measurement or date section.

## SimpleEnglish for English deliverables

[Technical Writer](roles/TECHNICAL-WRITER.md) applies the [bundled SimpleEnglish skill](skills/simple-english/SKILL.md) by default to English documentation, including single-session runs. For other roles, apply it in the main session or include the skill path and intended deliverable in the brief when clearer English helps the reader. Apply Plain mode by default and Strict mode only when explicitly requested. Preserve technical terms, commands, identifiers, exact quotes, requirement certainty, the required output format, and project terminology.

## 1. Intake

1. Read the current request, project instructions, and available inputs. Apply per-run overrides to `agency/PROJECT.md`. Ignore blank or `N/A` values. For a continuing run, use its recorded mode, sources, and decisions unless the user explicitly revises the scope. A ticket, task text, external link, or existing plan can be the only input. Find the relevant code and tests for implementation context when available. Use the [Explorer route](model-routing.md#read-only-exploration) when a scoped search would help.
2. Record source references and the scope in English. Preserve original quotes and source material. If a tracker link is unavailable, use an equivalent description supplied by the user or ask for the missing text when necessary. For an incomplete ticket, use the repository for established conventions and current behavior. Record reversible assumptions. Ask a focused question only when unresolved ambiguity materially affects scope, expected behavior, a contract, compatibility, or a required check. Mark the affected item `BLOCKED` and proceed with independent in-scope work where possible.
3. Respect an explicit `direct` or `backlog` selection. In `auto`, choose direct for one reviewable outcome, even when it touches multiple code areas. Choose backlog for several independently reviewable outcomes. If the user supplies an existing plan, reuse its requirements, tasks, and dependencies where applicable. Derive missing criteria or checks from the input and repo evidence.
4. Use `agency-plan` to prepare the chosen format. Apply [model routing](model-routing.md#model-routing) and delegate Planner by default, including for a small direct ticket. Write the record using the matching template in `agency/templates/`.

| Mode | Run record under `agency/runs/<run-id>/` | Review item ID |
| --- | --- | --- |
| Direct | `TICKET.md` holds scope, status, criteria, checks, implementation, and QA. Add steps inside that record if several owners are needed. | `TICKET`. Keep the external ticket ID in the source field. |
| Backlog | `BACKLOG.md` lists PLANs in order, with their dependencies. Create `plans/PLAN-001.md` and `tasks/PLAN-001-T01.md` when preparing a selected PLAN. | A stable ID such as `PLAN-001`. |

The Orchestrator owns run documents. Preserve existing IDs, history, and verified results when updating queued scope. For an active item with a revised scope, update the work record, revisit affected criteria and checks, and invalidate stale evidence before rerunning.

## 2. Prepare one review item

- For backlog runs, select the named or first eligible PLAN after its dependencies are `APPROVED` and scope blockers resolved, and record it as the active PLAN. Prepare its scope, acceptance criteria (AC), and implementation tasks with one owner per task using the Planner routing from intake.
- For direct runs, use the ticket as the implementation brief when one owner can complete it. For work spanning layers, assign ordered steps inside `TICKET.md`.
- Assign [DevOps](roles/DEVOPS.md) to CI/CD, build or packaging automation, infrastructure, deployment configuration, or operational observability changes, and record role ownership and dependencies for mixed changes.
- Check documentation impact. When documentation is a deliverable or the planned change makes existing documentation inaccurate, record the in-scope paths or sections and required changes in the ticket or PLAN, add an observable AC, assign [Technical Writer](roles/TECHNICAL-WRITER.md), and schedule verification after the relevant implementation or source is available. Record documentation excluded from scope as a limitation.
- For shared files or contracts, identify one owner per file and settle the interface, errors, access rules, and compatibility before dependent work.
- Identify whether the user requested a security audit or the planned change affects a trust boundary, access control, secrets, sensitive data, or deployment permissions. When either applies, record the reason and review scope in `TICKET.md` or the selected PLAN and include observable security requirements in the AC.
- Save the scope and criteria, then apply [model routing](model-routing.md#model-routing) for QA test planning. Have QA use `agency-verify` to map each AC to a scenario, setup or fixture, expected result, and repeatable check; mark checks required or optional and reuse a test plan when scope and setup still match. For a direct `Plan` request, stop here with the item `QUEUED` if ready.
- When execution begins, keep a baseline of affected code and existing local changes (Git HEAD plus local edits, or relevant file state), then set the item to `IN_PROGRESS`.

## 3. Implement and verify

Apply [model routing](model-routing.md#model-routing) to assignments in this stage, including implementation, QA verification, and follow-up reviews or audits. Use the [small-ticket delegation rules](#role-delegation-for-small-tickets) when the scope is bounded.

1. Before Backend, Frontend, or DevOps implementation edits, confirm `agency/skills/ponytail/SKILL.md` is readable. The bundled file is required, including in single-session mode. Apply Ponytail in `full` mode by default and pass any explicit mode override in the brief. If unreadable, set the item to `BLOCKED` before edits and report the path; resume once restored.
2. Use a [scoped role brief](#role-briefs-and-tool-output) for each implementation assignment. Use `TICKET.md` as the source for direct work. Run sequentially by default. Parallel work requires satisfied dependencies, disjoint write scopes, and a workspace that supports it. For deployment changes, record the [DevOps handoff](roles/DEVOPS.md) in the ticket or task and include it in the QA and any code review briefs.
3. Inspect the integrated changes. Route them to [Code Reviewer](roles/CODE-REVIEWER.md) when the user requests a review or the change materially affects a shared contract, a data migration, or design across modules. Give the reviewer the baseline, scope, relevant criteria and contracts, and a commit or relevant file hashes for the reviewed version. Send findings that break agreed requirements or contracts to the assigned owner and review the affected fixes before final QA and any security audit.
4. Route QA against the criteria and actual workspace state. Record commands or reproduction steps and observed results. For several tasks, verify the integrated outcome and reuse current task evidence when it covers the same behavior. When a check command creates cache or temporary files that did not exist before the run, such as `.jest-tmp/`, `__pycache__/`, or `.pytest_cache/`, remove them after the checks or configure the tool's cache location outside the repository. Never remove caches that pre-existed or belong to the project's own tooling configuration.
5. Before preview, apply the planned security audit triggers to the actual changes. If an audit is newly needed or scope changed, update the work record and revisit affected criteria and checks, then run new or changed required checks. Give Security Audit the scope, project constraints, and version under review (commit or file hashes, including added files and deletion markers). Use [the role brief](roles/SECURITY-AUDIT.md) for delegated and single-session reviews.
6. Send failures and regressions back to the assigned owner, then rerun the affected checks. Send security findings that invalidate required criteria or checks back through the same process. If a required check cannot run, try a check that provides equivalent evidence. Record the gap as a blocker if required evidence is still missing.
7. Before a preview, reconfirm Code Reviewer and security audit triggers on the final changes. Route newly applicable reviews and recheck scope when a fix changes reviewed files, dependencies, configuration, or scope. Reuse earlier evidence for unaffected areas after confirming its inputs match. Mark a finding fixed only after follow-up review or audit confirms it, route follow-up findings to remediation, and rerun affected checks. Record reviewed scope, version references, findings, remediation status, and coverage limits in the preview.
8. Create a preview once each required AC has adequate evidence, each applicable review covers the relevant changes at the previewed version, and, in backlog mode, all implementation tasks are `VERIFIED`. Record missing required review or audit evidence as a blocker.

Use named specialists when configured and supported. Otherwise, give a generic subagent the corresponding file from `agency/roles/` and the task brief. If delegation is unavailable, perform the roles sequentially in the main session. Record `single-session QA` when QA runs in the main session. For chat without workspace access, provide draft changes or review steps and request the needed execution evidence. Mark checks as `NOT_RUN` until there is an actual result.

### Model routing

Read [model routing](model-routing.md) before assigning roles. It defines the client model-family ceilings, the Standard and Advanced role tiers, effort limits, agent names, route records, [read-only exploration](model-routing.md#read-only-exploration), and the [Codex QA reasoning pilot](model-routing.md#codex-qa-reasoning-pilot). Keep the maximum effort at `medium`, with `low` for Standard and `medium` for Advanced.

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

## Uninstall an existing installation

Use this section when the user asks to uninstall AI Agency, for example `Uninstall AI Agency` or `Uninstall AI Agency from this project`. It is a maintenance action, not a run. It removes the installed template files and leaves the project otherwise unchanged.

- Safety first. Never change project code, configuration, dependencies, the Git index, or commits. Remove only template-owned paths and the installed AI Agency ignore block. Report an ambiguous path and ask before deleting it.
- Read `agency/INSTALLATION.json` first. It lists every template-owned installed path. If it is missing or unreadable, fall back to the known installed set — `agency/`, `.agents/`, the template instruction files, and the assistant integration directories — and report the uncertainty.
- Archive before deleting. Create `ai-agency-archive/` at the project root and move into it, keeping each original relative path:
  - `agency/runs/` in full, including `delegation-usage.jsonl`
  - `agency/TOKEN-USAGE.md` and `agency/PROJECT.md`
  - every installed file whose current content differs from its recorded baseline in the manifest (a local adaptation)
  - `agency/INSTALLATION.json` itself
  Leave the archive folder visible at the root. Do not add it to `.gitignore` unless the user asks.
- Remove the remaining installed files: each manifest path, then the template-owned directories `agency/`, `.agents/`, and the installed `.claude/agents/`, `.claude/skills/`, `.codex/agents/`, and `.gemini/agents/`. For a shared `.gemini/settings.json`, remove only the Agency `modelConfigs.customOverrides` entries; delete the file only when Agency created it and nothing else remains.
- Preserve project-owned instructions. In a project-owned `AGENTS.md`, `CLAUDE.md`, or `GEMINI.md`, remove only the Agency lines that installation added. Never delete a project-owned instruction file. Template-owned `CLAUDE.md` and `GEMINI.md` files recorded in the manifest are removed.
- Remove the block between `# BEGIN AI Agency` and `# END AI Agency` from the project `.gitignore`. Keep the rest of the file unchanged.
- Offer leftover cleanup. List cache or temporary directories that Agency checks plausibly created, such as `.jest-tmp/`, `__pycache__/`, `.pytest_cache/`, or `.ruff_cache/`, with evidence that they are untracked and newer than the installation. Remove only what the user approves. Never remove a cache that predates the installation or belongs to project tooling by configuration.
- Verify and report. Confirm no manifest path remains, the ignore block is gone, and the archive holds the moved documents. Report what was removed, archived, preserved, and left for a decision.

## State and recovery

- The source of truth is the status field in `TICKET.md` for direct runs and the PLAN row in `BACKLOG.md` for backlog runs. Review states are `QUEUED`, `IN_PROGRESS`, `BLOCKED`, `AWAITING_HUMAN`, and `APPROVED`. Keep at most one active PLAN per run. A PLAN blocked before selection can return to `QUEUED` once unblocked. A blocked active item resumes at its last incomplete stage.
- For separate backlog task files, use `READY`, `IN_PROGRESS`, `CHANGES_REQUESTED`, `BLOCKED`, and `VERIFIED`. Schedule dependent tasks after prerequisite work is verified or the prerequisite is demonstrated available. Keep dependencies acyclic.
- Write status, evidence, and decisions as they become available. On resume, check the records against the workspace. Preserve unrelated edits and completed in-scope work. Recover missing state from evidence where possible. Explicit user decisions are the basis for an approved state.
- Use one active Orchestrator session per run. Use separate checkouts or schedule overlapping work sequentially when multiple runs edit the same code.
