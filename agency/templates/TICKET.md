# <run-id> — <ticket title>

- Mode: direct
- Review item ID: TICKET
- Status: QUEUED
- Source: <ticket ID, link, pasted task, or supporting source>
- Current preview: <link or none>
- Requested outcome: <plain English summary>
- Scope and writable areas: <affected behavior and paths>
- Documentation impact (when applicable): <affected paths or sections and required changes>
- Security audit (when applicable): <reason and review scope>
- Owner: <Backend, Frontend, DevOps, Technical Writer, or multiple owners listed below>
- Assumptions or blockers: <reversible assumptions, missing information, or none>
- Baseline: <initial code state, captured before implementation>

## Acceptance criteria

| AC | Observable behavior | Source or assumption |
| --- | --- | --- |
| AC-01 | <condition and expected result> | <reference or assumption> |

## Implementation

<Use the ticket as the brief for one owner. If multiple owners are needed, list steps with their owner, scope, dependency, and applicable contract. Record changed files and checks here.>

- DevOps handoff (when deployment changes): <affected environments, validation evidence and gaps, rollout success check, and rollback or recovery trigger and steps>

## Model routing

Record each route before the phase begins. Use `main session` only with a fallback reason. Add rows for other owners, reviews, audits, or retests.

| Assignment | Tier | Agent and provider | Reason or fallback |
| --- | --- | --- | --- |
| Planner intake | <tier> | <agent and provider> | <reason or fallback> |
| QA test planning | <tier> | <agent and provider> | <reason or fallback> |
| Implementation: <owner> | <tier> | <agent and provider> | <reason or fallback> |
| QA final verification | <tier> | <agent and provider> | <reason or fallback> |

## Test plan

| AC | Scenario and setup | Expected result | How to verify | Required |
| --- | --- | --- | --- | --- |
| AC-01 | <scenario and fixture> | <result> | <command or steps> | Yes |

## QA and evidence

| AC | Result | Evidence and limitations |
| --- | --- | --- |
| AC-01 | <PASS, FAIL, or NOT_RUN> | <command, steps, or observed output> |

## History

- <timestamp and relevant status change or decision>
