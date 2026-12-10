"""Phase 2 with the OpenAI Agents SDK: SKILL.md body as instructions, typed tools, a guardrail.
pip install openai-agents  (needs OPENAI_API_KEY to run)"""
import asyncio
import pathlib

from agents import Agent, GuardrailFunctionOutput, Runner, function_tool, input_guardrail

SKILL = pathlib.Path(".agents/skills/customer-deployment/SKILL.md").read_text().split("---", 2)[2]


@function_tool
def create_tenant(customer: str, region: str) -> str:
    """Create or return the tenant for a customer. Idempotent."""
    return f"t_{customer}_{region}"  # replace with your audited tool


@input_guardrail
async def no_phi(ctx, agent, user_input):
    return GuardrailFunctionOutput(output_info=None, tripwire_triggered="ssn" in str(user_input).lower())


agent = Agent(name="forward-deployed-agent", instructions=SKILL, tools=[create_tenant], input_guardrails=[no_phi])

if __name__ == "__main__":
    print(asyncio.run(Runner.run(agent, "Deploy acme in us", max_turns=30)).final_output)
