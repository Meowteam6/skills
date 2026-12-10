# Stage 2 — Standardize: tools, MCP, skills, hooks, evals (weeks 2–3)

**Goal:** repeated scripts become typed tools any agent can call; rules become hooks; past failures become tests.

**Owners:** eng.

| Piece | Use when | Here |
|---|---|---|
| Script | Step repeats, no judgment | `deploy/scripts/` |
| Tool | Agent needs validated inputs | `deploy/tools/sensitive.py` |
| MCP server | Several agents/clients share tools | `deploy/mcp/server.py` + `.mcp.json` |
| Skill | How-to for one job | `.claude/skills/customer-deployment/` |
| Hook / guardrail | Prod, secrets, customer data | `.claude/hooks/guard.py` |
| Eval / test | Prompt, tool or model changes | `tests/`, `deploy/uat/` |

**Steps:**
1. Expose the tools over MCP (MCP Python SDK v2 `MCPServer`; v1 used `FastMCP`):
```python
from mcp.server.mcpserver import MCPServer
mcp = MCPServer("deploy-tools")

@mcp.tool()
def db_readonly_query(view: str, customer: str) -> list[dict]:
    """Read an allowlisted, PHI-free view. Output is redacted."""
    return sensitive.db_readonly_query(view, customer, ENV, ACTOR)
```
2. Register it in `.mcp.json`; tools show up as `mcp__deploy-tools__<name>`.
3. Add one test per past failure from `runs/*/log.md`.
4. Add Sheets/Docs MCP servers (read-only) for intake and requirements.

**Commands:** `python -m pytest -q` · `claude mcp list` (check `deploy-tools` connects)

**Done when:** no step calls a raw command; every past failure has a test; the MCP server lists its tools.

**Move on when:** customers need the same facts in many steps (→ Stage 3), or one context is doing build + check + debug (→ Stage 4).

**Pitfalls:** exposing write tools to every agent (curate per agent); MCP servers that return unredacted data.
