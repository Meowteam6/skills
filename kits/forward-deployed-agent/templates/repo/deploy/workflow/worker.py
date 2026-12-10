"""python -m deploy.workflow.worker   (needs a Temporal server: `temporal server start-dev`)"""
import asyncio
import os

from temporalio.client import Client
from temporalio.worker import Worker

from deploy.workflow.activities import apply_flags, do_step, drift_check, notify_owner, run_uat
from deploy.workflow.monitor import UATMonitor
from deploy.workflow.shared import TASK_QUEUE
from deploy.workflow.workflow import CustomerDeployment


async def main() -> None:
    # Production: pass data_converter with an encrypting PayloadCodec so history holds no plaintext.
    client = await Client.connect(os.environ.get("TEMPORAL_ADDRESS", "localhost:7233"))
    await Worker(client, task_queue=TASK_QUEUE, workflows=[CustomerDeployment, UATMonitor],
                 activities=[do_step, notify_owner, apply_flags, run_uat, drift_check]).run()


if __name__ == "__main__":
    asyncio.run(main())
