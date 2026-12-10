"""Stage 7: continuous UAT + drift, run by a Temporal Schedule.
python -m deploy.workflow.monitor acme   # creates/updates the hourly schedule"""
import asyncio
import sys
from datetime import timedelta

from temporalio import workflow
from temporalio.common import RetryPolicy

with workflow.unsafe.imports_passed_through():
    from deploy.workflow.activities import drift_check, notify_owner, run_uat
    from deploy.workflow.shared import TASK_QUEUE, Escalation


@workflow.defn
class UATMonitor:
    @workflow.run
    async def run(self, customer: str) -> dict:
        opts = dict(start_to_close_timeout=timedelta(minutes=20), retry_policy=RetryPolicy(maximum_attempts=2))
        uat = await workflow.execute_activity(run_uat, args=[customer, "prod"], **opts)
        drift = await workflow.execute_activity(drift_check, args=[customer, "prod"], **opts)
        if not uat["passed"] or not drift["ok"]:
            await workflow.execute_activity(
                notify_owner, Escalation(customer, "monitor", "eng", f"UAT passed={uat['passed']} drift={drift['drift']:.3%}; debug agent opened"),
                **opts)
        return {"uat": uat, "drift": drift}


async def create_schedule(customer: str, address: str = "localhost:7233") -> None:
    from temporalio.client import (Client, Schedule, ScheduleActionStartWorkflow,
                                   ScheduleIntervalSpec, ScheduleSpec)
    client = await Client.connect(address)
    await client.create_schedule(
        f"uat-{customer}-hourly",
        Schedule(
            action=ScheduleActionStartWorkflow(UATMonitor.run, customer, id=f"uat-{customer}", task_queue=TASK_QUEUE),
            spec=ScheduleSpec(intervals=[ScheduleIntervalSpec(every=timedelta(hours=1))]),
        ),
    )


if __name__ == "__main__":
    asyncio.run(create_schedule(sys.argv[1]))
