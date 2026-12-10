"""How agents and people talk to the workflow.
  python -m deploy.workflow.cli start acme                      # eng
  python -m deploy.workflow.cli run-step acme create_tenant     # deploy subagent (waits for result)
  python -m deploy.workflow.cli report acme create_tenant --passed --evidence run-42   # validation agent
  python -m deploy.workflow.cli escalate acme configure_sso --owner customer --reason "IdP user missing"  # debug agent
  python -m deploy.workflow.cli done acme sso_admin_user --by human:lee --evidence https://...  # humans (hook blocks agents)
  python -m deploy.workflow.cli promote acme staging --approver human:sam                      # humans
  python -m deploy.workflow.cli status acme"""
import argparse
import asyncio
import json
import os
import pathlib

import yaml
from temporalio.client import Client
from temporalio.common import WorkflowIDConflictPolicy

from deploy.intake.validate import validate
from deploy.workflow.shared import TASK_QUEUE, Escalation, HumanDone, Promotion, Validation
from deploy.workflow.workflow import CustomerDeployment


async def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["start", "run-step", "report", "escalate", "done", "promote", "status"])
    p.add_argument("customer")
    p.add_argument("target", nargs="?")
    p.add_argument("--passed", action="store_true")
    p.add_argument("--evidence", default="")
    p.add_argument("--owner", default="eng")
    p.add_argument("--reason", default="")
    p.add_argument("--by", default=os.environ.get("DEPLOY_ACTOR", "agent:validation"))
    p.add_argument("--approver", default="")
    a = p.parse_args()

    client = await Client.connect(os.environ.get("TEMPORAL_ADDRESS", "localhost:7233"))
    wf_id = f"deploy-{a.customer}"
    if a.cmd == "start":
        intake = yaml.safe_load(pathlib.Path(f"deploy/intake/{a.customer}.yaml").read_text())
        validate(intake)  # never start on a bad intake
        await client.start_workflow(CustomerDeployment.run, intake, id=wf_id, task_queue=TASK_QUEUE,
                                    id_conflict_policy=WorkflowIDConflictPolicy.USE_EXISTING)
        print(f"started {wf_id}")
        return
    h = client.get_workflow_handle_for(CustomerDeployment.run, wf_id)
    if a.cmd == "run-step":
        out = await h.execute_update(CustomerDeployment.run_step, a.target)
    elif a.cmd == "report":
        out = await h.execute_update(CustomerDeployment.report_validation, Validation(a.target, a.passed, a.evidence, a.by))
    elif a.cmd == "escalate":
        await h.signal(CustomerDeployment.escalate, Escalation(a.customer, a.target, a.owner, a.reason))
        out = "escalated"
    elif a.cmd == "done":
        out = await h.execute_update(CustomerDeployment.step_done, HumanDone(a.target, a.by, a.evidence))
    elif a.cmd == "promote":
        out = await h.execute_update(CustomerDeployment.promote, Promotion(a.target, a.approver))
    else:
        out = await h.query(CustomerDeployment.status)
    print(json.dumps(out, default=lambda o: o.__dict__))


if __name__ == "__main__":
    asyncio.run(main())
