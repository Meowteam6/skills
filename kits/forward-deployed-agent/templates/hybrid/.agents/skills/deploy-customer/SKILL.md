---
name: deploy-customer
description: Deploy one customer from validated intake to a staging tenant. Use when asked to deploy, set up or continue deploying a named customer.
---

# Deploy a customer

1. Call `create_tenant` with the customer and region from the intake. Expect a `tenant_id`.
2. Call `configure_sso` with the tenant_id. Expect `sso: ok`. If it fails twice, stop and say who owns the fix.
3. Reply with one line: `READY <tenant_id>`. Never promote; a human approves promotion.
