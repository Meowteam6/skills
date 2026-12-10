# Stage 1 — One AGENTS.md step skill calling scripts (weeks 1–2, customers 1–3)

**Goal:** an agent runs your real customer deployment steps (from scoping and intake to go-live), in order, with a stop condition per step.

**Owners:** eng or FDE writes it; CS reviews the steps against reality.

**Create:**
```
.claude/skills/customer-deployment/SKILL.md   # Mode A table: step | do | expect | if it fails
deploy/scripts/<step>.sh                   # one per repeatable step; prints one JSON line
runs/<customer>/log.md                     # every step: command, result, evidence
```

**Steps:**
1. Write your current manual steps into the Mode A table, in order. One row per step.
2. For each step done by hand twice, write a script (see `deploy/scripts/configure_sso.sh`): `set -euo pipefail`, idempotent, calls `deploy.tools.cli`, prints JSON.
3. Run it on a real (sandbox) customer: "Use the customer-deployment skill for acme."
4. Log every run. After each customer, update the table with what broke.

**Done when:** a full customer runs from the table with no improvised commands, and the log shows every step's evidence.

**Move on when:** the same scripts repeat across 2–3 customers, or the agent starts improvising commands.

**Pitfalls:** giant prose runbooks (keep a table); letting the agent edit a failing script to pass; no stop conditions.
