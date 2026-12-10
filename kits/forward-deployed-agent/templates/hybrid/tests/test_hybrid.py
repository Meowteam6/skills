import asyncio
import pathlib
import uuid

import pytest
from temporalio.client import WorkflowUpdateFailedError
from temporalio.openai_agents.testing import AgentEnvironment, ResponseBuilders, TestModel
from temporalio.testing import WorkflowEnvironment
from temporalio.worker import Worker

from fde.activities import configure_sso, create_tenant, promote
from fde.workflow import DeployCustomer

SKILL = pathlib.Path(".agents/skills/deploy-customer/SKILL.md").read_text().split("---", 2)[2]


@pytest.mark.asyncio
async def test_skill_sdk_temporal_hybrid():
    model = TestModel.returning_responses([
        ResponseBuilders.tool_call('{"customer": "acme", "region": "us"}', "create_tenant", call_id="c1", item_id="i1"),
        ResponseBuilders.tool_call('{"tenant_id": "t_acme_us"}', "configure_sso", call_id="c2", item_id="i2"),
        ResponseBuilders.output_message("READY t_acme_us"),
    ])
    async with AgentEnvironment(model=model) as agent_env:
        async with await WorkflowEnvironment.start_time_skipping() as env:
            client = agent_env.applied_on_client(env.client)
            async with Worker(client, task_queue="fde", workflows=[DeployCustomer],
                              activities=[create_tenant, configure_sso, promote]):
                h = await client.start_workflow(DeployCustomer.run, args=["acme", "us", SKILL],
                                                id=f"deploy-{uuid.uuid4()}", task_queue="fde")
                # wait until the agent part is done
                for _ in range(100):
                    if (await h.query(DeployCustomer.status))["tenant_id"]:
                        break
                    await asyncio.sleep(0.1)
                assert (await h.query(DeployCustomer.status))["tenant_id"] == "t_acme_us"
                with pytest.raises(WorkflowUpdateFailedError):
                    await h.execute_update(DeployCustomer.approve, "agent:fde")
                await h.execute_update(DeployCustomer.approve, "human:sam")
                assert await h.result() == "t_acme_us live in prod (approved by human:sam)"
