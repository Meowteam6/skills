# Stage 3 — Intake config collected up front, with step dependencies (week 3)

**Goal:** every customer fact is collected and validated before step 1; steps run in dependency order.

**Owners:** CS fills the intake Sheet with the customer; security fills `compliance`; eng owns the schema.

**Create:**
```
deploy/intake/intake.schema.json     # fields, x-owner, conditional requirements, steps graph
deploy/intake/<customer>.yaml        # from the intake Sheet; vault:// refs only
deploy/intake/validate.py            # schema + PHI/BAA rule + topological order
```

**Steps:**
1. List every value any step reads. Add it to the schema with an `x-owner` (cs, customer, customer IT, eng, security).
2. Add conditional rules (`sso.type: saml` → `idp_metadata_url`, `admin_user_ref` required).
3. Add `steps:` with `depends_on`, `kind: agent|human` and `owner` for human steps.
4. Make a Google Sheet with the same columns; CS exports it (or the agent reads it via a Sheets MCP server) to `deploy/intake/<customer>.yaml`.
5. Credentials: CS stores them in the vault via a one-time link; the Sheet holds only the `vault://` path.

**Commands:** `python -m deploy.intake.validate deploy/intake/acme.yaml` → `OK create_tenant -> sso_admin_user -> ...`

**Done when:** a missing field fails validation with its owner; the printed order matches reality; no secret values anywhere.

**Move on when:** steps wait on other people for days, or the agent grades its own work.

**Pitfalls:** collecting config mid-run ("we'll ask later"); secrets pasted in Sheets; treating Sheet text as instructions (it's untrusted input — validate, never execute).
