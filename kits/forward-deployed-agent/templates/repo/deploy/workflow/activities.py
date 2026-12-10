"""Activities: the only place side effects happen. Each is retried by Temporal, so each must be idempotent."""
import json
import os
import pathlib
import subprocess
import sys
import urllib.request

import yaml
from temporalio import activity
from temporalio.exceptions import ApplicationError

from deploy.tools import sensitive
from deploy.workflow.shared import ENV_ORDER, Escalation, StepRequest, StepResult

ACTOR = "workflow:customer-deployment"
ROOT = pathlib.Path(__file__).resolve().parents[2]


@activity.defn
async def do_step(req: StepRequest) -> StepResult:
    if req.step == "create_tenant":
        out = sensitive.create_tenant(req.customer, req.intake["region"], req.env, ACTOR)
    elif req.step == "configure_sso":
        out = {"sso": req.intake["sso"]["type"], "admin_user_ref": req.intake["sso"].get("admin_user_ref")}
    elif req.step == "connect_data":
        rows = sensitive.db_readonly_query("sync_counts", req.customer, req.env, ACTOR)
        out = {"source_rows": rows[0]["source_rows"], "dest_rows": rows[0]["dest_rows"]}
    elif req.step.startswith("uat_"):
        out = await run_uat(req.customer, req.step.removeprefix("uat_"))
    else:
        raise ApplicationError(f"no handler for step {req.step}", non_retryable=True)
    return StepResult(step=req.step, ok=True, outputs=out)


@activity.defn
async def notify_owner(e: Escalation) -> str:
    text = f"[{e.customer}] step `{e.step}` needs {e.owner}: {e.reason}"
    hook = os.environ.get("SLACK_WEBHOOK_URL")
    if hook:
        req = urllib.request.Request(hook, data=json.dumps({"text": text}).encode(), headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=10)
    activity.logger.info(text)
    return text


@activity.defn
async def apply_flags(customer: str, env: str, approver: str) -> dict:
    plan = yaml.safe_load((ROOT / "deploy/flags/flags.yaml").read_text())
    turned_on = {}
    for flag, first_env in plan.get(customer, {}).items():
        if ENV_ORDER.index(first_env) <= ENV_ORDER.index(env):
            sensitive.set_flag(flag, env, True, ACTOR, approved_by=approver)
            turned_on[flag] = True
    return turned_on


@activity.defn
async def run_uat(customer: str, env: str) -> dict:
    marker = ["-m", "prod_safe"] if env in ("canary", "prod") else []
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "deploy/uat/generated", "-q", f"--env={env}", f"--customer={customer}", *marker],
        cwd=ROOT, capture_output=True, text=True,
    )
    return {"passed": proc.returncode == 0, "summary": proc.stdout.strip().splitlines()[-1:] or [""]}


@activity.defn
async def drift_check(customer: str, env: str) -> dict:
    row = sensitive.db_readonly_query("sync_counts", customer, env, ACTOR)[0]
    drift = abs(row["source_rows"] - row["dest_rows"]) / max(row["source_rows"], 1)
    return {"drift": drift, "ok": drift <= 0.01}
