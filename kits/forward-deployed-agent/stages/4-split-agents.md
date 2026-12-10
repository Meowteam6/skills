# Stage 4 — Split the forward deployed agent into a central agent + deploy / validation / debug subagents (week 4)

**Goal:** independent checking and smaller contexts, with only one agent allowed to change things.

**Owners:** eng.

**Create:**
```
.claude/agents/deploy.md   # the only writer; deploy tools + Bash/Edit
.claude/agents/validation.md   # read-only; runs checks; writes findings JSON
.claude/agents/debug.md        # read-only; proposes fix + owner
runs/<customer>/findings/      # how subagents pass work (files, not chat)
```
Subagent format (Claude Code): Markdown with frontmatter `name`, `description`, `tools`, then the system prompt.

**Steps:**
1. Copy the three agents. Give validation and debug no write tools.
2. The main session is the central agent: it follows the skill, delegates "check step X" to validation and "why did X fail" to debug.
3. Debug writes `findings/<step>-fix.md` (cause, evidence, change, verify, owner); the deploy subagent applies; validation re-checks. Max 2 loops, then escalate.

**Done when:** a seeded failure goes validation → debug → fix → pass, or → escalation with the right owner.

**Move on when:** waits on people span sessions, or you need multi-party sign-off and audit (→ Stage 5).

**Pitfalls:** two writers; subagents chatting long transcripts instead of writing findings; adding more agents without a new signal.
