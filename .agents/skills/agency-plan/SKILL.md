---
name: agency-plan
description: Scope a single ticket or task, turn a feature brief or existing plan into a backlog, or prepare a selected PLAN with observable acceptance criteria, owners, and dependencies.
---

# Plan an agency work item

Read the available sources and relevant repository instructions. Use the requested phase and return the matching format from `agency/templates/`.

## Assignment rules

- Use one implementation owner per task where possible, stable task IDs within a PLAN, and stable AC IDs within each review item.
- Assign DevOps to changes in CI/CD, build or packaging automation, infrastructure, deployment configuration, or operational observability. For mixed changes, record which role owns each change and any dependencies.
- For shared files or contracts, identify one owner per file and settle the interface, errors, access rules, and compatibility before dependent work.
- Check documentation impact. When documentation is an explicit deliverable or the planned change would make existing documentation inaccurate, record the in-scope paths or sections and what must change in the same ticket or PLAN. Add an observable acceptance criterion, assign the work to Technical Writer, and schedule verification after the relevant implementation or authoritative source is available. Record documentation explicitly excluded from scope as a limitation.
- Identify whether the user requested a security audit or whether the planned change affects a trust boundary, access control, secrets, sensitive data, or deployment permissions. When either applies, record the reason and review scope in `TICKET.md` or the selected PLAN and include observable security requirements in the acceptance criteria.

## Direct ticket

1. Summarize the intended change and source. Inspect established behavior and conventions in the affected code and tests. Record assumptions that can be reversed and decisions that genuinely need an answer.
2. Write observable acceptance criteria with IDs such as `AC-01`. Describe normal and error cases where relevant. Give each criterion a source or assumption.
3. Assign one implementation owner where possible. List short ordered steps in the ticket for work that needs multiple owners. Use acceptance criteria and a test plan to prepare the ticket for execution.

## Backlog or PLAN breakdown

1. For a backlog, group changes into independently reviewable outcomes, with source references, dependencies, and a quick description of how to review each outcome. Reuse relevant work from any existing plan.
2. For a selected PLAN, write acceptance criteria and scope small implementation tasks with one owner each, AC references, writable areas, checks, and dependencies. Identify a single owner for each shared file.
3. Record relevant contracts, including interfaces, errors, access, or compatibility. Identify conflicts or gaps that change the work materially and show which PLAN or task they affect.
