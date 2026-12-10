"""Runs the whole workflow against Temporal's time-skipping test server (downloaded on first run)."""
import pathlib
import uuid

import pytest
import yaml
from temporalio import activity
from temporalio.client import WorkflowUpdateFailedError
from temporalio.testing import WorkflowEnvironment
from temporalio.worker import Worker

from deploy.workflow.activities import apply_flags, do_step, notify_owner
from deploy.workflow.shared import Escalation, HumanDone, Promotion, Validation
from deploy.workflow.workflow import CustomerDeployment

INTAKE = yaml.safe_load(pathlib.Path("deploy/intake/acme.example.yaml").read_text())
NOTES: list[str] = []


@activity.defn(name="notify_owner")
async def fake_notify(e: Escalation) -> str:
    NOTES.append(f"{e.step}:{e.owner}")
    return "ok"


@pytest.mark.asyncio
async def test_happy_and_fail_paths(tmp_path, monkeypatch):
    monkeypatch.setenv("DEPLOY_STATE_DIR", str(tmp_path))
    async with await WorkflowEnvironment.start_time_skipping() as env:
        async with Worker(env.client, task_queue="t", workflows=[CustomerDeployment],
                          activities=[do_step, fake_notify, apply_flags]):
            h = await env.client.start_workflow(CustomerDeployment.run, INTAKE, id=f"deploy-acme-{uuid.uuid4()}", task_queue="t")
            ok = lambda s: Validation(s, True, "run-1", "agent:validation")

            # Dependencies are enforced: configure_sso waits on the human step
            with pytest.raises(WorkflowUpdateFailedError):
                await h.execute_update(CustomerDeployment.run_step, "configure_sso")

            r = await h.execute_update(CustomerDeployment.run_step, "create_tenant")
            assert r.outputs["tenant_id"] == "t_acme_local"
            await h.execute_update(CustomerDeployment.report_validation, ok("create_tenant"))

            # Agents can't fake human confirmations
            with pytest.raises(WorkflowUpdateFailedError):
                await h.execute_update(CustomerDeployment.step_done, HumanDone("sso_admin_user", "agent:deploy", "x"))
            await h.execute_update(CustomerDeployment.step_done, HumanDone("sso_admin_user", "human:lee", "https://ticket/1"))

            for s in ["configure_sso", "connect_data"]:
                await h.execute_update(CustomerDeployment.run_step, s)
            # fail path: validation fails, the agent escalates, then it passes
            res = await h.execute_update(CustomerDeployment.report_validation, Validation("configure_sso", False, "run-2", "agent:validation"))
            assert res.startswith("failed")
            await h.execute_update(CustomerDeployment.report_validation, ok("configure_sso"))
            await h.execute_update(CustomerDeployment.report_validation, ok("connect_data"))
            await h.execute_update(CustomerDeployment.report_validation, ok("uat_local"))

            # Promotion needs UAT in the current env
            await h.execute_update(CustomerDeployment.promote, Promotion("staging", "human:sam"))
            with pytest.raises(WorkflowUpdateFailedError):
                await h.execute_update(CustomerDeployment.promote, Promotion("canary", "human:sam"))
            for env_name, nxt in [("staging", "canary"), ("canary", "prod")]:
                await h.execute_update(CustomerDeployment.report_validation, ok(f"uat_{env_name}"))
                await h.execute_update(CustomerDeployment.promote, Promotion(nxt, "human:sam"))

            result = await h.result()
            assert result["env"] == "prod"
            assert (tmp_path / "flags-prod.json").exists()
            assert "sso_admin_user:customer" in NOTES
