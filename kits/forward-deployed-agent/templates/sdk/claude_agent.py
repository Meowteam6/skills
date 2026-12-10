"""Phase 2 with the Claude Agent SDK: the same SKILL.md, now run from your code.
pip install claude-agent-sdk  (needs the Claude Code CLI and an API key to run)"""
import asyncio

from claude_agent_sdk import AgentDefinition, ClaudeAgentOptions, HookMatcher, query


async def guard(input_data, tool_use_id, context):
    """Deny raw DB access; the agent must use the audited tool."""
    if "psql" in input_data["tool_input"].get("command", ""):
        return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                       "permissionDecisionReason": "use db_readonly_query"}}
    return {}


OPTIONS = ClaudeAgentOptions(
    setting_sources=["project"], skills=["customer-deployment"],  # loads .claude/skills/customer-deployment/SKILL.md
    allowed_tools=["Skill", "Read", "Bash", "mcp__deploy-tools__create_tenant"],
    agents={"validation": AgentDefinition(description="Read-only checks after each step.",
                                          prompt="Run the UAT checks and report pass or fail with evidence.",
                                          tools=["Read", "Bash"])},
    hooks={"PreToolUse": [HookMatcher(matcher="Bash", hooks=[guard])]},
    max_turns=40, max_budget_usd=5.0,
)


async def main(customer: str) -> None:
    async for message in query(prompt=f"Deploy {customer}", options=OPTIONS):
        print(message)


if __name__ == "__main__":
    asyncio.run(main("acme"))
