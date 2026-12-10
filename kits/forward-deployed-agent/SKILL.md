---
name: forward-deployed-agent
description: "Sets up a forward deployed agent for your team, one stage at a time — an agent that does the forward deployed engineer's job for each customer (scoping intake, onboarding and integration, deployment, UAT, go-live, post-launch monitoring). It first maps your process and places you in a phase: map it in .md, make parts deterministic, add an Agent SDK where it fits, add durable workflows (Temporal) last. Covers deterministic sensitive tools, a step-by-step customer deployment skill, MCP tools and guardrail hooks, an intake schema, deploy/validation/debug subagents, a Temporal workflow with human approvals, UAT-gated promotion with feature flags, and continuous monitoring. Use when someone asks to build, set up, extend or audit a forward deployed agent (FDE agent)."
---

# Set up a forward deployed agent

You install a working forward deployed agent into the user's repo. A forward deployed agent takes each customer from scoping and intake through onboarding and integration, deployment, UAT, go-live and post-launch monitoring. Onboarding is one stage of its job. Install it **one stage at a time**. Never jump ahead: each stage has a "done when" test and a "move on when" signal. Templates in `templates/repo/` run as-is (tests included); adapt names and backends to the user's systems.

## Step 1: map the process, then place the team in a phase
There is no single right stack: durable workflows (Temporal), Agent SDK loops and SKILL.md skills each win for different orgs and steps. Start by mapping what your forward deployed engineer actually does.

1. **Interview (one message):** list every step from scoping and intake to post-launch monitoring, in order. For each step ask: who does it, what it needs, what "done" looks like, whether it is the same every time or needs judgment, and whether it waits on someone else (and for how long).
2. **Write the map** into `.claude/skills/customer-deployment/SKILL.md` (Mode A table: step | do | expect | if it fails) and mark each step `repeatable`, `fuzzy` or `waits on <who>`.
3. **Place the team in a phase** from what already exists:

| Phase | You're here if… | Move on when |
|---|---|---|
| 1 Map it in .md | Steps live in docs or people's heads | The same steps repeat across 2–3 customers |
| 2 Make parts deterministic | The .md works but the agent improvises commands, or sensitive steps are prose | You need control in code: subagents, per-change evals, many customers at once, or the agent ships to users |
| 3 Add an Agent SDK where it fits | Repeatable parts are tools; fuzzy parts need a loop you test and control | Steps wait on people for days, several approvers, or scheduled checks |
| 4 Add durable workflows | The process is fleshed out and stable | — |

Tell the user their phase and why, which steps are `repeatable` (candidates for tools), `fuzzy` (keep agentic) and `waits on` (later, durable).

## Step 2: build the phase (each phase keeps the last)
| Phase | Build | Templates |
|---|---|---|
| 1 | The SKILL.md map (readable from `.claude/skills/` and `.agents/skills/`), run in Claude Code, Codex or Cursor; a run log | `templates/repo/.claude/skills/`, stage 1 |
| 2 | Turn each `repeatable` step into a script or typed tool; expose tools over MCP; guard hook; intake schema | `templates/repo/deploy/tools`, `deploy/mcp`, `.claude/hooks`, `deploy/intake`, stages 0, 2, 3 |
| 3 | Run the same skills from an Agent SDK for the `fuzzy` steps: Claude Agent SDK (`setting_sources=["project"]`, `skills=[...]`) or OpenAI Agents SDK (SKILL.md body as `instructions`); validation and debug subagents | `templates/sdk/`, `templates/repo/.claude/agents/`, stage 4 |
| 4 | Wrap the process in a durable workflow: agent as a step, `waits on` steps as Signals/Updates, retries, schedules | `templates/hybrid/` (SKILL.md + OpenAI Agents SDK + Temporal, tested), `templates/repo/deploy/workflow/`, stages 5–7 |

## Step 3: run each stage inside the phase
For each stage in the current phase, open its guide and follow it exactly: copy the listed files from `templates/repo/`, adapt them, run its commands, check "done when".

| Stage | Guide | Main files |
|---|---|---|
| 0 Base layer | `stages/0-base.md` | AGENTS.md, .claude/settings.json, .claude/hooks/guard.py, deploy/tools/* |
| 1 Step skill | `stages/1-step-skill.md` | .claude/skills/customer-deployment/SKILL.md, deploy/scripts/* |
| 2 Standardize | `stages/2-standardize.md` | deploy/mcp/server.py, .mcp.json, tests/* |
| 3 Intake | `stages/3-intake.md` | deploy/intake/* |
| 4 Split agents | `stages/4-split-agents.md` | .claude/agents/* |
| 5 Temporal | `stages/5-temporal.md` | deploy/workflow/* |
| 6 UAT + promotion | `stages/6-uat-promotion.md` | deploy/uat/*, deploy/flags/flags.yaml, deploy/security/checklist.md |
| 7 Monitoring | `stages/7-monitor.md` | deploy/workflow/monitor.py |

## Rules while you set it up
- Never give the agent a raw credential; every sensitive action is a tool with an audit line and idempotency key.
- Never put secrets or PHI in files you generate, prompts, logs or workflow payloads. Use `vault://` refs and record IDs.
- Keep the one-writer rule: only the deploy subagent changes things.
- Approvals (`done`, `promote`) are human-only; keep the hook rule that blocks agents from sending them.
- Run `python -m pytest -q` after every stage. Don't report a stage done with failing tests.
- Ask before creating repos, pushing, or changing shared infrastructure.

## Step 4: report
End with: the stage completed, tests run and results, what the user must fill in by hand (backends, Sheet columns, Slack webhook), and the signal to watch before the next stage.
