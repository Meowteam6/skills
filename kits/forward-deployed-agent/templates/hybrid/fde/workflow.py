"""Hybrid: SKILL.md is the procedure, the Agents SDK runs the loop,
Temporal makes it durable and waits for a human before promotion."""
from datetime import timedelta

from temporalio import workflow

with workflow.unsafe.imports_passed_through():
    from agents import Agent, Runner
    from temporalio.openai_agents.workflow import activity_as_tool

    from fde.activities import configure_sso, create_tenant, promote

TOOL_TIMEOUT = timedelta(minutes=5)


@workflow.defn
class DeployCustomer:
    def __init__(self) -> None:
        self.approved_by: str | None = None
        self.tenant_id: str | None = None

    @workflow.run
    async def run(self, customer: str, region: str, skill: str) -> str:
        agent = Agent(
            name="forward-deployed-agent",
            instructions=skill,  # SKILL.md body, passed in so replay is deterministic
            tools=[
                activity_as_tool(create_tenant, start_to_close_timeout=TOOL_TIMEOUT),
                activity_as_tool(configure_sso, start_to_close_timeout=TOOL_TIMEOUT),
            ],
        )
        result = await Runner.run(agent, f"Deploy {customer} in {region}.")
        reply = str(result.final_output)
        if not reply.startswith("READY "):
            return f"ESCALATE: {reply}"
        self.tenant_id = reply.split()[1]

        # Durable wait: days are fine, workers can restart.
        await workflow.wait_condition(lambda: self.approved_by is not None, timeout=timedelta(days=7))
        return await workflow.execute_activity(
            promote, args=[self.tenant_id, "prod", self.approved_by], start_to_close_timeout=TOOL_TIMEOUT
        )

    @workflow.update
    async def approve(self, approver: str) -> str:
        self.approved_by = approver
        return "approved"

    @approve.validator
    def _only_humans(self, approver: str) -> None:
        if not approver.startswith("human:"):
            raise ValueError("only humans approve promotion")
        if self.tenant_id is None:
            raise ValueError("nothing to approve yet")

    @workflow.query
    def status(self) -> dict:
        return {"tenant_id": self.tenant_id, "approved_by": self.approved_by}
