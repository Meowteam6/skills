---
name: customer-deployment
description: Take one customer from scoping to live, step by step. Use when asked to onboard, set up, deploy or continue deploying a named customer.
---

# Deploy a customer

**Input:** `deploy/intake/<customer>.yaml`. Stop if `python -m deploy.intake.validate deploy/intake/<customer>.yaml` doesn't print `OK`; report the missing fields and their owners from the schema's `x-owner`.

**Rules:** follow AGENTS.md. Sensitive actions only via `deploy/tools` or the `deploy-tools` MCP server. Append each step's command, result and evidence to `runs/<customer>/log.md` (no secrets, no PHI).

## Mode A: no workflow yet (Stages 1–4)
Run the steps in the order `validate` prints. For each step:

| Step | Do | Expect | If it fails |
|---|---|---|---|
| create_tenant | `python -m deploy.tools.cli create-tenant --customer <c> --region <region> --env local` | JSON with `tenant_id` | Retry once, then stop |
| sso_admin_user (human) | Ask the customer contact to create the IdP admin user and store it at `sso.admin_user_ref` | They confirm | Wait; don't proceed |
| configure_sso | `deploy/scripts/configure_sso.sh <c> local` | `sso: ok` | Hand to the debug subagent |
| connect_data | `python -m deploy.tools.cli query --view sync_counts --customer <c> --env local` | `dest_rows` within 1% of `source_rows` | Hand to the debug subagent |
| uat_local | `python -m pytest deploy/uat/generated -q --env=local --customer=<c>` | all pass | Hand to the debug subagent |

## Mode B: workflow running (Stage 5+)
1. `python -m deploy.workflow.cli status <c>`; take the `next` step.
2. Agent step: `python -m deploy.workflow.cli run-step <c> <step>` and wait for the result.
3. Ask the **validation** subagent to check it. It reports with `python -m deploy.workflow.cli report <c> <step> --passed|--evidence <run id>`.
4. On fail: ask the **debug** subagent for a fix. Apply it (you are the only writer), re-run, re-validate. Max 2 attempts.
5. Still failing, or the step is human: `python -m deploy.workflow.cli escalate <c> <step> --owner <cs|customer|eng|security> --reason "<one line>"` and stop. The owner confirms in Slack; the workflow continues.
6. Never send `done` or `promote`; humans do.
