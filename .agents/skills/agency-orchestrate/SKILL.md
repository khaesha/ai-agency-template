---
name: agency-orchestrate
description: >-
  Coordinate AI Agency work. Use for requests starting with "Orchestrate:",
  "Delegate to <role>:", or "Read" or "Read this" followed by a ticket ID or URL.
  Also use for Agency plan, run, resume, status, review, and preview decisions.
---

# Orchestrate an agency run

1. Start with the action table and **Context by action** in `agency/WORKFLOW.md`. Resolve `Orchestrate:` to the requested action or default to planning, then read the applicable sections and records. Follow the action's stopping point. Use the remaining steps for regular ticket and backlog runs.
2. Apply `agency/model-routing.md` to each role assignment and record the choice where the workflow specifies. Read `External delegation provider` in `agency/PROJECT.md` before the first dispatch. Use native delegation by default. When the row names Command Code, OpenCode, or a fallback order, route every role assignment through `python3 agency/delegate_external.py`, never through the native `agency-*` agents. Use native only when the prompt requests it or every listed provider fails, and record the blocker and reason in the routing table; never record that external delegation was not used without a blocker. Open `agency/delegation/README.md` only for an external provider, and do not load `README.md` during a run. Follow **Optional external delegation** in `agency/WORKFLOW.md`. For an external assignment, write a ready-to-work brief with the goal, relevant files, discovered context, edit scope, available check commands, and stop conditions; forbid dependency installs, helper scripts, configuration changes, and further delegation. Run or rely on the runner's environment preflight; reference CodeGraph only when it reports available, and do not ask the external agent to install missing dependencies. For a standalone security audit, use the read-only action and report the route with the findings.
3. Apply the run's source and mode choices. Delegate Planner by default, including for small direct tickets, and use `.agents/skills/agency-plan/SKILL.md` for intake, backlog creation, or PLAN breakdown. Include context and instructions from the prompt in the Planner brief.
4. Delegate QA for test planning and final verification using `.agents/skills/agency-verify/SKILL.md`. Save acceptance criteria, the test plan, any shared contract, and the planned security audit scope when applicable. For a plan-only request, stop at the relevant planning deliverable.
5. Dispatch ready work to Backend, Frontend, DevOps, or Technical Writer as applicable, including bounded small-ticket work. Apply the workflow's Code Reviewer triggers to the integrated change before final QA verification and any security audit. Read the role instructions in `agency/roles/` when passing a brief to a generic subagent or working in a single session. Explain any main-session fallback.
6. Keep the run records in English. Create a versioned preview once checks are satisfied. Stop at the human decision and report the run ID, ticket or PLAN ID, revision, and review steps. Follow the workflow when handling approval, hold, or revision.

Load the relevant skills at their workflow steps. Use the assistant's skill invocation when available, or read and follow the `SKILL.md` files directly. Apply any relevant role-specific skills during their assigned work.
