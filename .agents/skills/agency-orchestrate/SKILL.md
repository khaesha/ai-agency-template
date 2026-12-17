---
name: agency-orchestrate
description: >-
  Coordinate AI Agency work. Use for requests starting with "Orchestrate:",
  "Delegate to <role>:", or "Read" or "Read this" followed by a ticket ID or URL.
  Also use for Agency plan, run, resume, status, review, and preview decisions.
---

# Orchestrate an agency run

1. Start with the action table and **Context by action** in `agency/WORKFLOW.md`. Resolve `Orchestrate:` to the requested action or default to planning, then read the applicable sections and records. Follow the action's stopping point. Use the remaining steps for regular ticket and backlog runs.
2. Apply the workflow's model routing to each role assignment and record the choice where the workflow specifies. Use native delegation by default. Follow **Optional external delegation** in `agency/WORKFLOW.md` only when the user or project default selects Command Code or OpenCode. For a standalone security audit, use the read-only action and report the route with the findings.
3. Apply the run's source and mode choices. Use `.agents/skills/agency-plan/SKILL.md` for direct ticket intake, backlog creation, or PLAN breakdown. Include context and instructions from the prompt in the Planner brief, or use them when performing small direct intake in the main session.
4. Use `.agents/skills/agency-verify/SKILL.md` with QA for test planning and final verification. Save acceptance criteria, the test plan, any shared contract, and the planned security audit scope when applicable. For a plan-only request, stop at the relevant planning deliverable.
5. Dispatch ready work to Backend, Frontend, DevOps, or Technical Writer as applicable. Apply the workflow's Code Reviewer triggers to the integrated change before final QA verification and any security audit. Read the role instructions in `agency/roles/` when passing a brief to a generic subagent or working in a single session.
6. Keep the run records in English. Create a versioned preview once checks are satisfied. Stop at the human decision and report the run ID, ticket or PLAN ID, revision, and review steps. Follow the workflow when handling approval, hold, or revision.

Load the relevant skills at their workflow steps. Use the assistant's skill invocation when available, or read and follow the `SKILL.md` files directly. Apply any relevant role-specific skills during their assigned work.
