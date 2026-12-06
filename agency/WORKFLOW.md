# AI Agency workflow

## Actions

These are natural-language instructions to the assistant. Start by reading `agency/PROJECT.md` and checking whether the run already exists.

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

Use the role name or name stem from [model routing](#model-routing) and the context after `Delegate to <role>:`. The context can start on the same line or a later line. Ask for the role or task if it is missing or ambiguous. Read the corresponding role file and resolve any referenced ticket or plan. Include the scope, deliverable, relevant criteria, applicable checks, and any authorized writable areas in the brief. Use the existing model routing and fallback rules, including the main-session fallback when subagents are unavailable. Allow edits only as requested and within the role's responsibilities.

For a task tied to an existing run, use its criteria and dependencies and record the route and evidence in the relevant work record. For changes within that run, follow its readiness, verification, and preview rules. If the item is awaiting a human decision, handle that decision before making changes. For standalone tasks, report the route and result in the response. A delegation request authorizes the specified assignment. Starting or advancing the rest of the workflow still follows the usual run and human decision rules.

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

1. Read the current request, project instructions, and available inputs. Apply per-run overrides to `agency/PROJECT.md`. Ignore blank or `N/A` values. For a continuing run, use its recorded mode, sources, and decisions unless the user explicitly revises the scope. A ticket, task text, external link, or existing plan can be the only input. Find the relevant code and tests for implementation context when available.
2. Record source references and the scope in English. Preserve original quotes and source material. If a tracker link is unavailable, use an equivalent description supplied by the user or ask for the missing text when necessary. For an incomplete ticket, use the repository for established conventions and current behavior. Record reversible assumptions. Ask a focused question only when unresolved ambiguity materially affects scope, expected behavior, a contract, compatibility, or a required check. Mark the affected item `BLOCKED` and proceed with independent in-scope work where possible.
3. Respect an explicit `direct` or `backlog` selection. In `auto`, choose direct for one reviewable outcome, even when it touches multiple code areas. Choose backlog for several independently reviewable outcomes. If the user supplies an existing plan, reuse its requirements, tasks, and dependencies where applicable. Derive missing criteria or checks from the input and repo evidence.
4. Apply [model routing](#model-routing) when delegating planning to the Planner. Use `agency-plan` to prepare the chosen format. For a small direct ticket, the Orchestrator can do this step in the main session using the same skill. Write the record using the matching template in `agency/templates/`.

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

Apply [model routing](#model-routing) to assignments in this stage, including QA verification and follow-up reviews or audits.

1. Before assigning implementation edits to Backend, Frontend, or DevOps, check that `agency/skills/ponytail/SKILL.md` is readable in the workspace. The bundled file is required, including in single-session mode. Apply Ponytail in `full` mode by default and pass any explicit user mode override in the role brief. If the file cannot be read, set the review item to `BLOCKED` before the affected edits and report the path. Resume implementation once the file is restored and readable.
2. Give each implementation role the ticket or task path, scope, writable areas, applicable criteria, contracts, and checks. For direct work with one owner, pass `TICKET.md` as the brief. Run sequentially by default. Parallel work requires satisfied dependencies, disjoint write scopes, and a workspace that supports it. For deployment changes, record the [DevOps handoff](roles/DEVOPS.md) in the ticket or task and include it in the QA and any code review briefs.
3. Inspect the integrated changes. Route them to [Code Reviewer](roles/CODE-REVIEWER.md) when the user requests a review or the change materially affects a shared contract, a data migration, or design across modules. Give the reviewer the baseline, scope, relevant criteria and contracts, and a commit or relevant file hashes for the reviewed version. Send findings that break agreed requirements or contracts to the assigned owner and review the affected fixes before final QA and any security audit.
4. Route QA against the criteria and actual workspace state. Record commands or reproduction steps and observed results. For several tasks, verify the integrated outcome and reuse current task evidence when it covers the same behavior.
5. Before preview, apply the security audit triggers from planning to the actual changes. If an audit is newly needed or its scope has changed, update the work record and revisit affected criteria and QA checks. Run any new or changed required checks. Give Security Audit the scope, relevant project constraints, and the version to review. Use a commit that contains the exact reviewed content or hashes of the relevant files, including added files and markers for deletions. Use [the role brief](roles/SECURITY-AUDIT.md) for delegated and single-session reviews.
6. Send failures and regressions back to the assigned owner, then rerun the affected checks. Send security findings that invalidate required criteria or checks back through the same process. If a required check cannot run, try a check that provides equivalent evidence. Record the gap as a blocker if required evidence is still missing.
7. Before creating a preview, apply the Code Reviewer and security audit triggers to the final changes. Route any newly applicable review and recheck the affected scope when a fix or other edit changes reviewed files, relevant dependencies or configuration, or expands the review scope. Reuse earlier evidence for unaffected areas after confirming its inputs still match. Mark a finding fixed only when the follow-up review or audit confirms it. Route follow-up findings back through the applicable remediation step and rerun affected checks. Record the reviewed scope, version references, findings, remediation status, and coverage limits in the preview.
8. Create a preview once each required AC has adequate evidence, each applicable review covers the relevant changes at the previewed version, and, in backlog mode, all implementation tasks are `VERIFIED`. Record missing required review or audit evidence as a blocker.

Use named specialists when configured and supported. Otherwise, give a generic subagent the corresponding file from `agency/roles/` and the task brief. If delegation is unavailable, perform the roles sequentially in the main session. Record `single-session QA` when QA runs in the main session. For chat without workspace access, provide draft changes or review steps and request the needed execution evidence. Mark checks as `NOT_RUN` until there is an actual result.

### Model routing

The Orchestrator uses the model selected for the main session. Choose the tier for each assignment using its brief, repository findings, and current phase. Apply the existing role triggers before choosing a model. Assess QA test planning and verification separately, including any retest whose scope or complexity changes.

| Role (agent name stem) | Standard | Advanced |
| --- | --- | --- |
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

Start the selected named agent with its configured model. If the variant or its model is unavailable, use the generic-agent or main-session fallback above. For an Advanced assignment, use a generic subagent only if an equivalent model can be selected. Otherwise, use the main session.

Tell a Standard agent to pause and return its work and evidence if it uncovers an Advanced condition. Reassess the scope and hand the remaining work to the Advanced variant with the findings, outstanding checks, and current diff if there are edits. Follow the existing scope and verification rules before continuing. A routine fix or retest following a known failing check can stay with its current agent.

Record each route with the role, phase or task, tier, selected agent, and a short reason. Include a fallback or escalation and its reason when it occurs. Record the effective model only when the client confirms it.

- Use `TICKET.md` for direct runs. In backlog mode, use `BACKLOG.md` for initial planning, the selected PLAN for its planning and item-level verification or review, and the task file for task-level assignments.
- Record the choice before dispatch when its record exists or when creating a new record from planning. Record a small ticket planned by the Orchestrator as main-session planning. Report standalone audit routing in the response and keep the workspace read only.
- On resume, reuse an applicable decision and append changes with their reason. For older records without routing entries, choose and record the route when the next assignment is ready.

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
