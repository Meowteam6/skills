# Forward deployed agent — rules for every agent in this repo

## What this repo does
Takes each customer from scoping to post-launch, one at a time: intake → tenant → SSO → data → UAT → promotion → monitoring.

## Hard rules
- Sensitive actions ONLY through `deploy/tools` (CLI `python -m deploy.tools.cli ...` or the `deploy-tools` MCP server). Never run psql, kubectl, cloud or secrets CLIs directly.
- Never print, store or paste secrets. Credentials are `vault://` references.
- Never put PHI in prompts, commits, `runs/`, test fixtures or workflow payloads. Use record IDs. Tools return redacted data.
- Approvals (`approve`, `promote`, `done`) come from humans. Agents never send them.
- Only the deploy subagent writes changes. Validation and debug agents read, run checks and report to `runs/<customer>/findings/`.
- If a step's "expect" fails twice, stop and escalate: `python -m deploy.workflow.cli escalate <customer> <step> --owner <cs|eng|customer> --reason "..."`.

## Where things are
- Step-by-step runbook: `.claude/skills/customer-deployment/SKILL.md`
- Customer config: `deploy/intake/<customer>.yaml` (validate: `python -m deploy.intake.validate deploy/intake/<customer>.yaml`)
- Run log: `runs/<customer>/log.md`
