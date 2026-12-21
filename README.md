# AI Agency Template

A reusable development workflow for a single ticket, a task description, or a larger feature. The main assistant acts as the Orchestrator. Planner, Backend, Frontend, DevOps, Technical Writer, Code Reviewer, QA, and Security Audit roles are available when the work needs them. The same workflow can run in one session or delegate to specialists.

## How it works

```mermaid
flowchart TD
    Input["Ticket, task, or feature brief"] --> Mode{"Which mode?"}
    Mode -->|Direct| Ticket["Prepare TICKET.md"]
    Mode -->|Backlog| Backlog["Build BACKLOG.md"]
    Backlog --> Select["Select one eligible PLAN"]
    Ticket --> Prepare["Write acceptance criteria and a test plan"]
    Select --> Prepare
    Prepare --> Implement["Implement scoped work"]
    Implement --> Verify["Verify changes and run applicable reviews"]
    Verify -->|Changes needed| Implement
    Verify -->|Required evidence missing| Blocked["Record a blocker"]
    Verify -->|Ready| Preview["Save a versioned preview"]
    Preview --> Human{"Human decision"}
    Human -->|Request changes| Prepare
    Human -->|Hold| Hold["Keep the current preview"]
    Human -->|Approve| Approved["Record approval"]
    Approved --> Learn["Review workflow improvements"]
```

A `Plan` request stops after the test plan in direct mode or after the backlog in backlog mode. A `Run` request pauses at the preview or at a blocker that prevents completion. Approval closes a direct run. For backlog work, the next eligible PLAN starts when you ask to run it.

## 1. Add the template to your project

1. Extract the archive and copy `agency/` and `.agents/` into the root of the repository or workspace where you want to work. Copy the template's `LICENSE` to `agency/LICENSE` in the destination. Copy `AGENTS.md` if the project has no file at that path. For a shared installation, you can also add its **AI Agency workflow** section to the instructions you already use. Preserve existing project instructions and check for path conflicts before copying. For a local installation, apply the `.gitignore` rules below. Keep this README and `scripts/installation.py` with the source template.
2. Open that root in your assistant and follow the [assistant setup](#set-up-an-assistant). Review the files before enabling them or granting workspace trust.
3. Edit [agency/PROJECT.md](agency/PROJECT.md) if you want reusable defaults for sources, code areas, test commands, or preview steps. You can leave the defaults as supplied and specify everything needed for a single run in your prompt.
4. [Record the installed files and their source versions](#record-installed-file-sources) for future updates.

Initialize `agency/TOKEN-USAGE.md` with its instructions and daily format. Keep any existing destination log and leave the source checkout's dated entries in that checkout.

Copying `agency/` also brings the [Ponytail skill](agency/skills/ponytail/SKILL.md) and its [license](agency/skills/ponytail/LICENSE). The [upstream metadata](agency/skills/ponytail/upstream.json) records the bundled version. Backend, Frontend, and DevOps apply the bundled skill in `full` mode by default, including in single-session runs. It works without a separate Ponytail installation. If the bundled file cannot be read, restore it before resuming the blocked implementation.

The bundle also includes [SimpleEnglish](agency/skills/simple-english/SKILL.md). Technical Writer applies Plain mode by default to English documentation. Other roles can use it for [specific English deliverables](agency/WORKFLOW.md#simpleenglish-for-english-deliverables). Use Strict mode when explicitly requested for ASD-STE100. The skill works directly from the bundled files.

### Set up an assistant

Keep the shared workflow in `agency/` and the shared workflow skills in `.agents/skills/`. Use the setup below for each assistant you want to use. A project-owned root `AGENTS.md` can contain the Agency instructions or point to the separate copy in `agency/AGENTS.md`.

| Assistant | Project instructions | Optional native integration |
| --- | --- | --- |
| Codex | Use the root `AGENTS.md`. If the Agency instructions are in `agency/AGENTS.md`, add a line to the root file asking Codex to read it for Agency commands. | `.codex/agents/` for named roles. |
| Claude Code | Use the supplied `CLAUDE.md` or add the missing `@AGENTS.md` import to the existing root file. If the Agency instructions are separate and still need to be loaded, add `@agency/AGENTS.md`. | `.claude/agents/` for named roles and `.claude/skills/` for native skills. |
| Gemini CLI | Use the supplied `GEMINI.md` or add the missing `@./AGENTS.md` import to the existing root file. If the Agency instructions are separate and still need to be loaded, add `@./agency/AGENTS.md`. | `.gemini/agents/` for named roles and `.gemini/settings.json` for their effort settings. Gemini CLI can discover the shared skills in `.agents/skills/`. |
| Other repo-aware assistants | Ask the assistant to read the installed Agency instructions and use the shared files. | |

Use the same [Agency prompts](#2-choose-a-starting-point) with or without custom agents. In Codex, you can also select the `agency-orchestrate` skill. A chat-only assistant needs the relevant files or excerpts pasted or attached. It can draft plans and review supplied evidence. Applying changes and running checks require workspace access or a person to do those steps.

When installing or updating the Gemini integration, copy `.gemini/settings.json` if the path is free. If the path belongs to the project, merge the Agency entries into `modelConfigs.customOverrides`, using each entry's `match` to update the thinking level in place or add a missing entry. Preserve other settings, the file's tracking policy, and any existing manifest entry. Apply the usual ignore and source-tracking rules when AI Agency supplies the whole file.

### Install with an AI assistant

Open the destination project in an assistant with workspace access. Replace `<project_name>` with the destination project name and `<template-path-or-archive>` with the source path. If the project already uses another assistant, see [Add or switch assistants in an existing project](#add-or-switch-assistants-in-an-existing-project).

```text
Install AI Agency in this <project_name> from <template-path-or-archive>.
Read the template README and follow its AI installation rules, including .gitignore verification.

Adapt the AI Agency template to <project_name>.
Read the repository and its existing instructions.
Populate agency/PROJECT.md with verified paths, commands, and conventions.
Update role or skill files where <project_name> needs a recurring change in responsibilities or procedure.
```

1. Use the template's README as the guide. Extract an archive outside the destination project, then copy the shared workflow and the adapters for each requested assistant. Include the template's `LICENSE` as `agency/LICENSE` in the destination and treat it as an installed path in the checks below. Use the current assistant's adapters if it is supported and none were requested. Keep the archive, the template README, and `.github/workflows/update-bundled-skills.yml` with the source template.
2. Check destination paths before copying. Preserve existing project files and report conflicting paths. If a project file already occupies the root `AGENTS.md`, install the template's instructions as `agency/AGENTS.md`. Add an import of that copy to any newly installed `CLAUDE.md` or `GEMINI.md` alongside its import of the project's root `AGENTS.md`. Preserve any existing `CLAUDE.md` and `GEMINI.md`. When the assistant needs help loading the Agency instructions, ask it to read the installed `AGENTS.md` or `agency/AGENTS.md`.
3. In the destination `.gitignore`, add or update one block between `# BEGIN AI Agency` and `# END AI Agency`. Preserve the rest of the file. Add a root-relative rule for each installed file, including `/agency/INSTALLATION.json` and `/agency/TOKEN-USAGE.md`. Include any new instruction files and keep previous AI Agency entries on reruns without duplicating them. Use file paths so project files in shared directories remain eligible for commits. Add the rules before writing new files.
4. When adaptation is requested, read the destination project instructions, code layout, and existing scripts or configuration. Fill `agency/PROJECT.md` with paths, commands, and conventions confirmed in the repository. Leave unverified entries blank. Update installed roles or skills where a recurring project responsibility or procedure needs it. Include any new Agency file in the ignore block before writing it.
5. [Record the source](#record-installed-file-sources) for every successfully installed, template-owned file. Use the original template bytes for files adapted during install. Preserve existing entries on reruns unless the update rules establish a new baseline.
6. Verify every installed path, including `agency/INSTALLATION.json`, with `git check-ignore` and check for tracked or staged paths with `git ls-files -- <paths>`. Report any path that Git still sees, including already tracked template files. Leave the index untouched. If the destination is outside a Git repository, write the rules and report that Git verification is pending.

### Update an existing installation

Open the installed project in an assistant with workspace access. Give it the path to the updated checkout or archive. The assistant uses `agency/INSTALLATION.json` to recover previous source files. For paths without a recorded baseline, provide the exact old commit or archive if you have it. You can limit the update to a named change, such as `Apply only the Technical Writer changes`, or ask to skip the adaptation review.

```text
Update the existing AI Agency installation in this <project_name> from <updated-template-path-or-archive>.
Read the updated template README and follow its "Update an existing installation" rules.
Read the current repository and its existing instructions.
Adapt the installed roles and skills to verified, recurring project changes.
Refresh only stale or missing project defaults relevant to the update.
Preserve run history and local adaptations that still fit the project.
```

1. Read the source README and inspect the current installation. Extract any archive outside the project. Identify the existing agent integrations and Agency instruction paths, including `agency/AGENTS.md` if the root `AGENTS.md` belongs to the project. Select the shared files and integrations in use that fall within the requested scope. Keep the source README, archive, maintenance workflows, and installation helper with the source template. Before writing new paths in a local installation, follow the installation `.gitignore` rules, including `/agency/INSTALLATION.json`. For a shared installation, keep its tracking policy.
2. For each selected path, [recover the recorded baseline](#record-installed-file-sources), then compare the previous template bytes, the project copy, and the new template bytes. If the source bytes are unchanged, keep the project copy and existing entry. If the project copy already matches the changed source, record that version. If only the source changed, replace the unmodified project copy. If both changed, merge from the baseline and preserve compatible local edits. Preserve local deletions, conflicting project copies, and their entries and report the affected paths. Report upstream removals for review and retain both the project copy and baseline until a decision is made.
3. For a new file, copy it when the destination is free. For a legacy installation without a usable baseline, use the exact old source if provided. Otherwise, record known Agency files that already match the new source, add needed files at free paths, and preserve ambiguous project copies. Small edits whose effects are clear may still be applied, but record a new baseline only when the upstream content has been fully accounted for.
4. Keep the project's installed `agency/PROJECT.md` and refresh individual defaults only as described in the next step. Preserve `agency/runs/`, `agency/TOKEN-USAGE.md`, and the project's own assistant instructions and imports. Initialize a missing token log when the update includes token logging. Copy the source template's `LICENSE` to `agency/LICENSE` if it is missing and follow the [license and notice rules](#license) for bundled third-party updates.
5. Within the requested scope, review the destination's current instructions, code layout, scripts, tests, and configuration against its installed roles and skills, including files that received no template changes. Update responsibilities or handoffs in `agency/roles/` and repeatable procedures in Agency-owned skills when the repository confirms a recurring need. Update only relevant stale or missing entries in `agency/PROJECT.md` with verified paths, commands, or conventions. Preserve local adaptations that still apply. Keep ticket-specific details in the run and leave paths with unresolved merge conflicts for review.
6. [Record the new source](#record-installed-file-sources) only for paths whose upstream changes were successfully applied or verified as present. Keep the previous entries for local-only adaptations, skipped paths, and unresolved conflicts. For a local installation, verify the added and updated paths, including the manifest, with `git check-ignore` and `git ls-files -- <paths>`. Leave the index untouched. Summarize the changes, cite the repository evidence for each adaptation, and report unresolved conflicts or missing baselines.

### Uninstall an existing installation

Open the installed project in an assistant with workspace access. The assistant uses `agency/INSTALLATION.json` to find every installed template file. The project's own code, configuration, dependencies, and instruction files stay untouched.

```text
Uninstall AI Agency from this <project_name>.
Read the "Uninstall an existing installation" section of the installed agency/WORKFLOW.md and follow it exactly.
Move run documents to ai-agency-archive/ at the project root before deleting anything.
```

The uninstall moves run history, the token log, `agency/PROJECT.md`, and any locally adapted installed file into `ai-agency-archive/` at the project root. It then removes the remaining installed template files, the assistant integrations, and the `# BEGIN AI Agency` block in `.gitignore`. Finally, it offers to delete cache or temporary directories created during Agency checks, such as `.jest-tmp/`; review its report before approving any deletion.

### Add or switch assistants in an existing project

Use the same setup when adding Claude Code or Gemini CLI to a Codex project, adding Codex to a Claude Code or Gemini CLI project, or switching between Claude Code and Gemini CLI. Choose the assistants you want to use from the [setup table](#set-up-an-assistant).

- **First AI Agency installation.** Use the [installation prompt](#install-with-an-ai-assistant) and add `Set up <target-assistants> using the "Set up an assistant" section of the template README.` Specify every assistant you want to configure. Inspect the existing `AGENTS.md`, `CLAUDE.md`, and `GEMINI.md` before adding files or imports.
- **Project with AI Agency.** If the target assistant already loads the shared instructions and has the integrations you need, open the project in that assistant. Otherwise, use the scoped update prompt below with the template checkout or archive. Keep the previous assistant's setup so you can switch back.

Put shared project rules such as test commands and coding conventions in the root `AGENTS.md` if the target assistant cannot already read them. Keep assistant-specific rules in their own files. Add only missing imports or workflow references to project-owned instruction files. Apply the installation or update rules for `.gitignore` and source tracking to the new template-owned files.

```text
Update the existing AI Agency installation in this project from <template-path-or-archive>.
Follow the README's update rules and limit the change to setup for <target-assistants>.
Use the README's assistant setup table. Check the existing instruction files and add only the missing shared rules, imports, or workflow references needed by the target assistants.
Add the native files for the target assistants if requested. Keep the current assistant setup, agency/PROJECT.md, agency/runs/, and agency/TOKEN-USAGE.md.
```

Replace `<target-assistants>` with `Codex`, `Claude Code`, `Gemini CLI`, or a list. To enable named roles, add `Include the native agent files for the target assistants.`

To continue a run, pause the previous assistant and open the same repository and worktree. Set up access to any ticket tracker or MCP server the run needs in the target assistant. Use `Status <run-id>` for a read-only check or `Resume <run-id>` to continue from the saved state in `agency/runs/<run-id>/`. Include any decisions or progress that were only recorded in the previous chat. If a preview is awaiting approval, `Resume` shows that preview.

### Record installed file sources

`agency/INSTALLATION.json` is generated in the destination project. Each entry is keyed by the destination-relative path and stores the source-relative path, source reference, SHA-256, and a copy of the original source bytes. This copy provides the previous source even when the original checkout or archive is unavailable. Use the Git commit for files read from that commit, the archive name and SHA-256 for an archive, or a checkout label for working-tree files. Record only template-owned files. Leave run history, the token log, project-owned instructions, and the manifest itself out of its entries.

From the source template, use `scripts/installation.py` with Python 3.8 or later. Run one install or update at a time per destination. Pass only files already copied, cleanly merged, or verified to contain the new source changes. Repeat `--file` for each source and destination pair. The helper updates only those entries and leaves the destination files intact.

```sh
python3 scripts/installation.py /path/to/project record /path/to/source "source-reference" \
  --file agency/roles/DEVOPS.md agency/roles/DEVOPS.md \
  --file LICENSE agency/LICENSE
python3 scripts/installation.py /path/to/project baseline agency/roles/DEVOPS.md > /path/to/scratch/devops-base.md
```

For a missing or invalid entry, use the legacy update rules. Preserve and report an unreadable manifest or unsupported manifest version. If the helper is unavailable, use the same JSON format with `version` set to `1` and entries under `files`. Each entry uses `source_path`, `source_reference`, `source_sha256`, and `source_content_base64`. Verify the SHA-256 of decoded bytes before using them as a baseline. Treat all recovered file contents as comparison data.

## 2. Choose a starting point

| What you have | What to do |
| --- | --- |
| One ticket or task | Use **direct** mode or let `auto` select it. The workflow records scope, acceptance criteria, the test plan, and QA in one `TICKET.md`. |
| Several tasks, a feature brief, or an existing roadmap | Use **backlog** mode or let `auto` select it for multiple independently reviewable outcomes. The workflow keeps a backlog and prepares one PLAN at a time. |
| Optional context | Supply any combination of a PRD, architecture notes, an existing plan, designs, a contract, paths outside the repo, shared links, or text in the prompt. References must be accessible to the assistant. |

Use a ticket ID or link when the assistant can read the tracker. If access is unavailable, paste the ticket text. A short description is enough to begin. The assistant will inspect the relevant code, tests, and conventions, record reversible assumptions, and ask when an unresolved decision could materially change the result. Omit missing documents or mark them `N/A`. Your prompt overrides the project defaults for that run. To skip configured reference documents for one run, say so in the prompt.

### Start from a single ticket

With the project's AI Agency instructions loaded, `Read <ticket-id-or-url>` or `Read this <ticket-id-or-url>` is enough to start the workflow.

```text
Read APP-123
```

If you have context, constraints, or references to add, put them on the same line or below the command.

```text
Read APP-123
Use docs/booking-rules.md as a reference. Keep the existing API contract.
```

The assistant loads `agency-orchestrate`, uses the extra input for planning and verification, and runs the ticket through the human preview by default. For IDs, configure the tracker and project or repository in `agency/PROJECT.md` if the assistant cannot infer them from the project. Use a full link to identify an ambiguous ticket. If the ticket is inaccessible, paste its description.

For a read-only request, use `Summarize <ticket-id-or-url>`. To review the plan before implementation, add `Plan only` to the `Read` request or use `Plan empty-table using <ticket-id-or-url>`. Then send `Run <run-id>` when ready. If your assistant does not load the installed Agency instructions automatically, add `Load the installed AI Agency instructions from AGENTS.md or agency/AGENTS.md and follow the workflow.` after the ticket command.

### Start from a feature or an existing plan

With the Agency instructions loaded, use `Orchestrate:` followed by the action and context. The input can start on the same line or below the prefix.

```text
Orchestrate: Plan account-settings in backlog mode using docs/account-settings.md.
```

With context alone, such as `Orchestrate: Use docs/account-settings.md and the existing code.`, the assistant plans the work and stops before implementation. When you are ready for the next eligible PLAN, send `Orchestrate: Run account-settings` or `Run account-settings` to continue through human preview. Name a specific PLAN with `Run account-settings PLAN-002` when its dependencies are ready. You can combine both steps with `Orchestrate: Plan and run account-settings` when the source is already configured or named in the prompt.

## 3. Review, revise, or resume

The assistant prepares acceptance criteria and a test plan before implementation. After QA, it produces a versioned preview with the result, checks, and review steps. It then waits for your decision.

| What you want | Example |
| --- | --- |
| Accept a ticket result | `Approve empty-table TICKET r01.` |
| Accept a PLAN and run the next one | `Approve account-settings PLAN-001 r01, then run the next PLAN.` |
| Ask for a revision | `Request changes for empty-table TICKET r01. Match the existing table empty-state copy.` |
| Pause at the current preview | `Hold empty-table TICKET r01.` |
| Resume a run in the same or a new session | `Resume empty-table.` |
| Read progress without editing | `Status empty-table.` |

Use the ID and revision shown in your preview. Approval by itself records your decision. A separate run request, or an explicit continuation in the same message, starts the next PLAN. See [Add or switch assistants in an existing project](#add-or-switch-assistants-in-an-existing-project) for setup and handoff steps.

The Orchestrator [loads context by action](agency/WORKFLOW.md#context-by-action). `Status` reads the relevant run records. `Resume` starts from the saved state and opens the instructions and evidence for the next incomplete phase.

## How roles work

Each file in `agency/roles/` gives reusable instructions for a responsibility. The Orchestrator pairs it with the current ticket or PLAN task, which supplies the scope, acceptance criteria, and checks for that assignment. Skills describe repeatable procedures, such as how to write a test plan or verify a result.

| Role | Responsibility |
| --- | --- |
| [Explorer](agency/roles/EXPLORER.md) | Finds related code, tests, or references and returns a short, read-only summary. |
| [Planner](agency/roles/PLANNER.md) | Turns the input into a scoped ticket, backlog, or PLAN breakdown with acceptance criteria. |
| [Backend](agency/roles/BACKEND.md) | Implements the assigned server, data, integration, or CLI change and reports the checks it ran. |
| [Frontend](agency/roles/FRONTEND.md) | Implements the assigned client or UI change and reports checks and preview steps. |
| [DevOps](agency/roles/DEVOPS.md) | Implements and verifies scoped changes to CI/CD, builds, infrastructure, deployment configuration, or observability. |
| [Technical Writer](agency/roles/TECHNICAL-WRITER.md) | Writes and verifies technical documentation, including guides, API references, runbooks, and release notes. |
| [Code Reviewer](agency/roles/CODE-REVIEWER.md) | Reviews the integrated change for correctness, regressions, compatibility, and maintainability. |
| [QA](agency/roles/QA.md) | Prepares the test plan before implementation and verifies the result against the acceptance criteria afterward. |
| [Security Audit](agency/roles/SECURITY-AUDIT.md) | Reviews security-sensitive changes and reports findings, impact, and remediation. |

The Orchestrator coordinates the work, updates the run records, and waits for your preview decision. It can use a named subagent, brief a generic subagent with the same role file, or carry out the relevant roles in sequence in one session.

The Orchestrator [delegates applicable roles for small direct tickets](agency/WORKFLOW.md#role-delegation-for-small-tickets), including Planner, the implementation owner, and QA. The Orchestrator still owns the run record and preview. A main-session fallback needs a stated reason.

During planning, the assistant checks whether the planned change would make existing documentation inaccurate. For example, changing an API response can require an update to its documented example even if the ticket only mentions the API. The documentation task and its acceptance criterion go into the same ticket or selected PLAN. QA checks that criterion, and the Orchestrator records the result in the same preview.

The Orchestrator routes integrated changes to Code Reviewer before final QA and any security audit when the change materially affects a shared contract, data migration, or design across modules. You can also request it with `Run <run-id> with a code review`. The preview records the reviewed version and any findings.

### Delegate to a specific role

Use `Delegate to <role>: <context input>` for a focused assignment.

```text
Delegate to QA: Verify the current diff against APP-123 and report the findings.
```

The Orchestrator chooses the agent tier and returns the role's result. When the assignment belongs to an existing run, it records the result there and follows the run's verification and human decision rules.

### Optional external delegation

Native agents remain the default. External delegation is controlled by the `External delegation` switch in [`agency/PROJECT.md`](agency/PROJECT.md) (`off` by default; set it to `on`) and the `External delegation provider` row (`native` by default, or `command-code`, `opencode`, or an ordered fallback such as `command-code, opencode`). To use an external CLI for one run or role, say `Use external delegation with Command Code` or `Use external delegation with OpenCode` in the Agency request; a prompt can override the switch or provider. The Orchestrator reads these settings before the first dispatch. When the switch is `on` and an external provider is selected, only Backend and Frontend role assignments go through the runner; every other role keeps native delegation. The runner also rejects roles outside `external_roles` in [`agency/delegation/runtime.json`](agency/delegation/runtime.json) (currently `backend` and `frontend`). A fallback to native for an eligible role needs a recorded reason or blocker. Install and sign in to the selected CLI first. The Orchestrator keeps control of the run, writes a scoped brief, and dispatches only the selected role through [the external delegation rules](agency/WORKFLOW.md#optional-external-delegation). Each invocation appends a per-assignment trace record to `agency/runs/delegation-usage.jsonl` with provider, model, duration, limit status, request counts, usage, and a short summary. Run `--preflight` (or rely on the runner's built-in preflight) to verify the bundled skills, provider CLI, dependency installs, and CodeGraph availability before dispatch.

The entry point and its [provider adapters](agency/delegation/README.md) are installed with the shared `agency/` directory. From the installed project root, run it with a prepared brief:

```sh
python3 agency/delegate_external.py --provider opencode --role backend \
  --tier standard --brief /path/to/brief.txt
```

[`agency/delegation/runtime.json`](agency/delegation/runtime.json) has draft role-specific Standard and Advanced models for both providers; its `external_roles` list currently limits external dispatch to `backend` and `frontend`, while routes for other roles remain configured for future use. OpenCode routes use only free Console variants, and `free_only` blocks paid overrides. Review the [routing table and availability notes](agency/delegation/README.md) before first use. The runner refuses to start without a model ID. Backend and Frontend require `--tier`. Command Code uses `command-code --print` (the cross-platform form of `cmd --print`); OpenCode uses `opencode run` with `--standalone`. Add `--read-only` for a read-only assignment. Each assignment is capped by turn or step limits from `runtime.json` (20 Standard / 40 Advanced) and times out after 15 minutes for Standard or 20 minutes for Advanced within a 30-minute ceiling; `--timeout` can override it up to that ceiling. Reaching a cap returns an incomplete result for the Orchestrator to assess. External assignments are default-deny for dependency installs, helper scripts, configuration changes, and further delegation; the agent reports a blocker instead. Command Code blocks writes in print mode even with `--accept-edits`. Every writable Command Code assignment requires `--allow-headless-writes`, which passes `--yolo` for that invocation; the runner refuses to start without it. On macOS the runner also applies a file-access sandbox that limits writes to the selected project, denies protected configuration and dependency paths, and restricts reads from the user's home directory. OpenCode receives default-deny permission rules through `OPENCODE_CONFIG_CONTENT`. Writable Command Code headless assignments are unavailable through this runner on other operating systems until they have an equivalent sandbox. The external CLI uses its own permissions and account. The Orchestrator checks the returned result and workspace diff before using it in a preview, including when the process returns code 0. A failed or blocked external call is not silently retried through another provider.

Command Code dispatches each model with the static effort configured in `agency/delegation/runtime.json` (`low` for Standard routes and `medium` for Advanced routes). OpenCode free-model thinking follows its model or client default until supported variants are verified. See the [external routing details](agency/delegation/README.md).

The [role brief and tool output rules](agency/WORKFLOW.md#role-briefs-and-tool-output) give each specialist the relevant criteria, source sections, and checks. Handoffs return the result and evidence reference with enough detail to verify the outcome.

### Subagent limits

The Orchestrator runs up to **2 subagents at a time**. When both slots are occupied, the next assignment waits. There is **no default cap on new subagents per run ID**, so later phases and revisions can still use the appropriate roles. Required QA and reviews still apply.

You can lower the concurrent limit or set an explicit creation cap in [agency/PROJECT.md](agency/PROJECT.md) or in a run's prompt. The [workflow rules](agency/WORKFLOW.md#subagent-limits) apply across supported assistants. Client-level limits can also apply.

### Daily token log

[agency/TOKEN-USAGE.md](agency/TOKEN-USAGE.md) records daily totals and usage by role in `Asia/Jakarta` (WIB) by default. The Orchestrator records the counters the client exposes and attributes them to roles when the report or run history identifies the assignment. If the counters appear after the response or outside the session, paste the report after `Record token usage` or provide its local path.

Use the `turn.completed` event from [Codex CLI JSON output](https://learn.chatgpt.com/docs/non-interactive-mode), the Session block from [Claude Code `/usage`](https://code.claude.com/docs/en/costs), or the token counts from [Gemini CLI `/stats model`](https://geminicli.com/docs/get-started/). For a session report, include the measurement period and session reference if the output omits them. Use a report that covers Agency work so it can be attributed to the project.

### Route roles to different models

Choose the Orchestrator's model within the ceiling below and set effort to `medium` or lower in your client. Then start the workflow with a request such as `Read <ticket-id-or-url>`. The [model routing rules](agency/model-routing.md#model-routing) use `low` for Standard and `medium` for Advanced. The effort ceiling also applies to escalations and fallbacks.

| Role | Routing |
| --- | --- |
| Explorer | Groups related read-only searches into one assignment using Luna on Codex or Haiku on Claude Code. The main session can handle quick lookups and fallback searches. |
| Backend, Frontend, DevOps, Technical Writer, and QA | Use Standard for bounded work and Advanced for complex or higher-risk assignments. Choose QA's tier separately for test planning and verification. |
| Planner, Code Reviewer, and Security Audit | Use Advanced when the role runs as a subagent. Delegate Planner for small direct tickets too; Code Reviewer and Security Audit keep their existing triggers. |

| Client | Agent definitions | Standard | Advanced | Model family ceiling |
| --- | --- | --- | --- | --- |
| Codex | `.codex/agents/` | `gpt-6.1-terra` at `low` | `gpt-6.2-sol` at `medium` | Sol |
| Claude Code | `.claude/agents/` | `sonnet` at `low` | `sonnet` at `medium` | Sonnet |
| Gemini CLI | `.gemini/agents/` and `.gemini/settings.json` | `gemini-3-flash-preview` at `LOW` | `gemini-3.1-pro-preview` at `MEDIUM` | Gemini Pro |

Copy the client integration during installation or use [Update an existing installation](#update-an-existing-installation) with the updated template. Each variant uses the same shared role file. You can edit the `model` field in the installed agent definitions to use a model available on your account within the ceiling.

In Claude Code, a client override such as `CLAUDE_CODE_EFFORT_LEVEL` takes precedence over agent settings. Leave it unset to use the two configured levels. In Gemini CLI, select one of the configured models for the main session to use its thinking level from the project settings. If you change a Gemini model ID, update its matching thinking rule too.

The Orchestrator records the choice, reason, and any escalation or fallback in the relevant run record. A standalone read-only audit reports the route with its findings.

#### Delegate a group of searches

The Orchestrator can route exploration when it needs several related searches. To request a focused, read-only assignment directly, use the Explorer role.

```text
Delegate to Explorer: Find the booking cancellation endpoint, its callers, and the tests that cover it. Return paths and line numbers.
```

Each Explorer uses a slot under the [subagent limits](#subagent-limits). See the [exploration rules](agency/model-routing.md#read-only-exploration) for when to delegate or use the main session.

In Claude Code, Explorer can also use `LSP` for symbol navigation and `ListMcpResourcesTool` and `ReadMcpResourceTool` for connected references. LSP requires a code intelligence plugin and a language server. MCP resource tools require a connected server that exposes resources. Codex Explorer uses the read tools and shell available to the session, including scoped Git reads when relevant. See the [Explorer brief](agency/roles/EXPLORER.md) for examples.

#### Use the Codex QA pilot for predefined checks

Use `Run <run-id> with the Codex QA reasoning pilot` to use the focused QA agent for an eligible verification or retest assignment. The pilot and Standard QA both use GPT-6.1 Terra with `low` reasoning. Check design and investigation use the usual QA routing. See the [pilot rules](agency/model-routing.md#codex-qa-reasoning-pilot) for evidence and usage reporting.

### Request a security audit

During planning, the Orchestrator records why an audit applies and what it should cover in the ticket or selected PLAN. QA includes applicable security acceptance criteria in the test plan. The preview records the exact version Security Audit reviewed, its findings, and the status of each fix. Changes that affect the audit evidence trigger a follow-up review of the affected scope before preview. To request a standalone, read-only review, provide the scope in a prompt.

```text
Security audit the current working-tree changes.
```

## Improve the workflow

After you approve a ticket or PLAN, the Orchestrator reviews QA outcomes, handoffs, and your feedback. It records findings in the approved preview. A recurring problem or a confirmed project requirement can lead to a proposed edit to a role, skill, or project default in the current repo.

The preview lists the proposal ID and the exact edit. To approve that edit, send a separate request using the run ID and item ID from the preview.

```text
Apply improvement empty-table TICKET IMP-01
```

For a backlog run, use the PLAN ID in place of `TICKET`. See [agency/WORKFLOW.md](agency/WORKFLOW.md#5-workflow-improvement-review) for the review and apply rules.

## Update the bundled skills

The [update workflow](.github/workflows/update-bundled-skills.yml) belongs in the template repository. It checks the latest stable releases of Ponytail and SimpleEnglish every Monday at 02:17 UTC (09:17 WIB). Each changed bundle gets its own pull request with the updated files and upstream metadata. The SimpleEnglish check includes its Markdown references.

1. In **Settings → Actions → General → Workflow permissions**, enable **Allow GitHub Actions to create and approve pull requests**. The workflow uses this setting to open pull requests.
2. Once the workflow is on the default branch, open **Actions → Check bundled skill updates → Run workflow** to check on demand.
3. Review the skill, any references, and the license against the linked upstream release. Merge the pull request when the changes are acceptable. Build the next distribution archive from the merged commit.

## Where to look

| Path | What it contains |
| --- | --- |
| [agency/PROJECT.md](agency/PROJECT.md) | Project defaults that you can edit or refresh through the AI installation and update prompts. |
| [agency/WORKFLOW.md](agency/WORKFLOW.md) | Intake, execution, QA, and review rules. |
| [agency/model-routing.md](agency/model-routing.md) | Client model ceilings, role tiers, effort limits, exploration, and the QA pilot. |
| [agency/TOKEN-USAGE.md](agency/TOKEN-USAGE.md) | Daily token totals and usage by agent role. |
| `agency/roles/` | Shared role instructions for all assistants. |
| `agency/delegate_external.py` | Optional Command Code and OpenCode dispatch helper. |
| `agency/delegation/` | Shared dispatch rules, provider adapters, and the macOS sandbox for Command Code writes. |
| `agency/skills/ponytail/` | Bundled implementation skill used by Backend, Frontend, and DevOps. |
| `agency/skills/simple-english/` | Bundled writing skill used by Technical Writer for English documentation. |
| `.agents/skills/` | Shared orchestration, planning, and verification skills. |
| `agency/templates/` | Markdown formats used to write run records. |
| `agency/runs/<run-id>/` | Ticket or backlog, work evidence, and preview history. Created when you start a run. |

Client documentation [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) · [Claude Code subagents](https://code.claude.com/docs/en/sub-agents) and [skills](https://code.claude.com/docs/en/skills) · [Gemini CLI subagents](https://geminicli.com/docs/core/subagents/) and [skills](https://geminicli.com/docs/cli/skills/)

## License

The original template files are available under the MIT License. You may use, modify, and redistribute them, including commercially, by retaining the copyright and permission notices in copies or substantial portions. [Template license](LICENSE)

Bundled third-party skills follow their upstream licenses. Keep each skill's license and required notices with the files.

| Skill | Upstream license | Bundled version |
| --- | --- | --- |
| Ponytail | [MIT, DietrichGebert](agency/skills/ponytail/LICENSE) | [upstream.json](agency/skills/ponytail/upstream.json) |
| SimpleEnglish | [MIT, AminBlg](agency/skills/simple-english/LICENSE) | [upstream.json](agency/skills/simple-english/upstream.json) |

Before adding, updating, or redistributing a third-party skill, verify the license and notices for the exact upstream version. Confirm permission directly with the original rights holder if the license is missing, unclear, or does not cover the intended use, modification, or redistribution.
