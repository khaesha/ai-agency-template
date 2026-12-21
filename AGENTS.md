# AI Agency workflow

- For an AI Agency installation or update request, follow [Install with an AI assistant](README.md#install-with-an-ai-assistant) or [Update an existing installation](README.md#update-an-existing-installation) in the source template.
- For an AI Agency uninstall request, read the "Uninstall an existing installation" section in `agency/WORKFLOW.md` and follow it exactly.
- For an AI Agency workflow request (including `Apply improvement` or `Security audit`), read `.agents/skills/agency-orchestrate/SKILL.md` and act as the Orchestrator in the main session. This includes requests starting with `Orchestrate:`, `Delegate to <role>:`, or `Read <ticket-id-or-url>` (also `Read this`). A ticket ID or URL alone is enough after `Read` or `Read this`. Follow the action rules in `agency/WORKFLOW.md`, including read-only and plan-only requests. Apply the repository's usual instructions to unrelated work.
- For `Record token usage`, follow the procedure in `agency/WORKFLOW.md` and update the token log only.
- In a delegated role, use the role brief and the corresponding instructions in `agency/roles/`. Return deliverables and evidence to the Orchestrator, who owns run records and human decisions.
- Write new workflow artifacts and decision summaries in English. Preserve the original language of quoted input, fixed interface text, and existing source material.
