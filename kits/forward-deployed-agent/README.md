# forward-deployed-agent

**Build a forward deployed agent the way top teams do: start by mapping the process in one SKILL.md, turn repeatable steps into tested tools, then add an Agent SDK and durable workflows only when your map says you need them.**

A forward deployed agent does the forward deployed engineer's job for each customer: scoping intake, onboarding and integration, deployment, UAT, go-live and post-launch monitoring.

Article: ARTICLE_LINK

## Step one: map the process, then pick a phase
The skill interviews you about every step from scoping to monitoring, writes it into a SKILL.md map, marks each step repeatable, fuzzy or waits-on-someone, and places you in a phase:

1. **Map it in .md:** SKILL.md / AGENTS.md, run in Claude Code, Codex or Cursor.
2. **Make parts deterministic:** scripts, typed tools, MCP, guardrails, intake schema.
3. **Add an Agent SDK where it fits:** the same skills in a Claude Agent SDK or OpenAI Agents SDK loop (`templates/sdk/`).
4. **Add durable workflows last:** Temporal wraps the fleshed-out process. `templates/hybrid/` is a tested example: a SKILL.md procedure run by an OpenAI Agents SDK agent inside a Temporal workflow that waits for a human approval.

## What you get
- **Stage 0, base layer:** typed, audited, idempotent tools for sensitive actions (`create_tenant`, `db_readonly_query`, `rotate_secret`, `set_flag`). PHI redaction happens inside the tools, and a guard hook denies raw `psql`, `kubectl`, secrets CLIs and agent-sent approvals.
- **Stage 1, one step skill:** a step-by-step `customer-deployment` skill that calls scripts.
- **Stage 2, standardize:** the same tools exposed through an MCP server, plus tests.
- **Stage 3, intake schema:** a JSON Schema with field owners, conditional rules, a PHI/BAA rule and a step dependency graph.
- **Stage 4, subagents:** deploy (the only writer), validation (read-only) and debug (read-only).
- **Stage 5, Temporal workflow:** `run_step`, `report_validation`, `step_done` and `promote` are Updates with validators. `escalate` is a Signal and `status` is a Query. Reminder timers and retries are built in.
- **Stage 6, UAT and promotion:** a generator turns signed-off requirement rows into pytest tests, which run local → staging → canary → prod. Flags are applied per environment on promotion, and there's a security gate.
- **Stage 7, continuous checks:** an hourly Temporal Schedule runs UAT and drift checks in prod.

## Install
```bash
# Claude Code (project)
mkdir -p .claude/skills && cp -r forward-deployed-agent .claude/skills/
# Other agents that read .agents/skills (Codex, Cursor and others)
mkdir -p .agents/skills && cp -r forward-deployed-agent .agents/skills/

# Or clone the repo and copy from there
git clone https://github.com/Meowteam6/skills.git
mkdir -p .claude/skills && cp -r skills/forward-deployed-agent .claude/skills/
```
Then ask your agent: "Use the forward-deployed-agent skill to set up our forward deployed agent."

## Try the templates
```bash
cp -r forward-deployed-agent/templates/repo my-deploy-agent && cd my-deploy-agent
python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
python -m pytest -q                         # 17 tests, including the Temporal workflow (time-skipping test server)
python -m deploy.intake.validate deploy/intake/acme.example.yaml
python -m deploy.uat.generate deploy/uat/requirements.example.csv
```
Run it live:
```bash
temporal server start-dev &                  # Temporal CLI
python -m deploy.workflow.worker &
cp deploy/intake/acme.example.yaml deploy/intake/acme.yaml
python -m deploy.workflow.cli start acme
python -m deploy.workflow.cli run-step acme create_tenant
python -m deploy.workflow.cli status acme
```

## Stages, owners, done criteria
| Stage | Week | Owners | Done when | Move on when |
|---|---|---|---|---|
| 0 Base layer | 1 | Eng; security reviews | The hook denies raw access; every tool call is audited; prod writes need `human:` approval | Tools cover every sensitive step |
| 1 Step skill | 1–2 | Eng/FDE; CS reviews | One customer runs end to end from the table, with no improvised commands | Scripts repeat across 2–3 customers |
| 2 Standardize | 2–3 | Eng | No raw commands; every past failure has a test; the MCP server lists its tools | The same facts are needed in many steps |
| 3 Intake | 3 | CS + customer fill it; security fills compliance; eng owns the schema | Missing fields fail validation with their owner; the step order is correct | The agent grades its own work |
| 4 Split agents | 4 | Eng | A seeded failure goes validation → debug → fix, or escalates to the right owner | Waits span sessions; you need sign-offs |
| 5 Temporal | 5–6 | Eng/platform; CS, customer, eng and security approve | Human steps block until a `human:` Update arrives; agent approvals are rejected | Real environments are needed |
| 6 UAT + promotion | 6–7 | Customer signs off requirements; eng promotes; security signs the gate | Promotion is impossible without green UAT in the current env and a named approver | Go-live |
| 7 Monitoring | 8+ | Eng on call | A seeded drift alerts the owner within one interval | — |

## Layout
```
SKILL.md                 # instructions the agent follows
stages/0-7*.md           # per-stage guide: files, steps, commands, owners, done when, pitfalls
templates/repo/          # copy into your repo; runs as-is with local fakes
examples/acme/           # a filled intake, requirements sheet, generated tests, run log and debug finding
```

## Notes
- The `_backend_*` functions in `deploy/tools/sensitive.py` are local fakes. Replace them with your APIs.
- MCP Python SDK v2 uses `MCPServer`; v1 code used `FastMCP`.
- In production, add an encrypting PayloadCodec to the Temporal client so workflow history holds no plaintext.
- Not legal advice: check BAAs and retention terms with your vendors and counsel.
