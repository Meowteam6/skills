"""Stage 5: one durable workflow per customer.

Agents and people talk to it:
  Update run_step         agent triggers a deterministic step and WAITS for the result
  Update report_validation validation agent reports pass/fail (with evidence)
  Signal escalate         debug agent couldn't fix it -> notify the owner
  Update step_done        a human finished/confirmed a step (CS, customer, eng, security)
  Update promote          a human promotes local -> staging -> canary -> prod (validator checks UAT)
  Query  status           live status for Slack or a dashboard
"""
import asyncio
from datetime import timedelta

from temporalio import workflow
from temporalio.common import RetryPolicy

with workflow.unsafe.imports_passed_through():
    from deploy.intake.validate import topo_order
    from deploy.workflow.activities import apply_flags, do_step, notify_owner
    from deploy.workflow.shared import (ENV_ORDER, Escalation, HumanDone, Promotion,
                                        StepRequest, StepResult, Validation)

RETRY = RetryPolicy(initial_interval=timedelta(seconds=5), backoff_coefficient=2.0, maximum_attempts=5)
REMIND_AFTER = timedelta(hours=24)


@workflow.defn
class CustomerDeployment:
    @workflow.init
    def __init__(self, intake: dict) -> None:
        self.intake = intake
        self.customer = intake["customer"]
        self.steps = intake["steps"]
        self.order = topo_order(self.steps)
        self.env = "local"
        self.passed: dict[str, bool] = {}
        self.validations: dict[str, dict] = {}
        self.blocked: dict[str, dict] = {}
        self.approvals: list[dict] = []

    @workflow.run
    async def run(self, intake: dict) -> dict:
        for step in self.order:
            spec = self.steps[step]
            if spec["kind"] == "human":
                await self._notify(step, spec["owner"], "please complete this step, then confirm it")
            while not self.passed.get(step):
                try:
                    await workflow.wait_condition(lambda: self.passed.get(step, False), timeout=REMIND_AFTER)
                except asyncio.TimeoutError:
                    await self._notify(step, spec.get("owner", "eng"), "reminder: step waiting 24h")
        await workflow.wait_condition(lambda: self.env == "prod")
        return {"customer": self.customer, "env": self.env, "approvals": self.approvals}

    async def _notify(self, step: str, owner: str, reason: str) -> None:
        await workflow.execute_activity(notify_owner, Escalation(self.customer, step, owner, reason),
                                        start_to_close_timeout=timedelta(seconds=30), retry_policy=RETRY)

    def _ready(self, step: str) -> bool:
        return all(self.passed.get(d) for d in self.steps[step]["depends_on"])

    # ---- agent triggers a step and waits for the result ----
    @workflow.update
    async def run_step(self, step: str) -> StepResult:
        return await workflow.execute_activity(
            do_step, StepRequest(self.customer, step, self.env, self.intake),
            start_to_close_timeout=timedelta(minutes=30), retry_policy=RETRY)

    @run_step.validator
    def _check_run_step(self, step: str) -> None:
        if step.startswith("uat_"):
            return
        if step not in self.steps or self.steps[step]["kind"] != "agent":
            raise ValueError(f"{step} is not an agent step")
        if not self._ready(step):
            raise ValueError(f"{step} is waiting on {self.steps[step]['depends_on']}")

    # ---- validation agent reports ----
    @workflow.update
    def report_validation(self, v: Validation) -> str:
        self.validations[v.step] = {"passed": v.passed, "evidence": v.evidence, "by": v.by}
        if v.passed:
            self.passed[v.step] = True
            self.blocked.pop(v.step, None)
            return "passed"
        return "failed: hand to the debug agent, then escalate if still failing"

    @report_validation.validator
    def _check_validation(self, v: Validation) -> None:
        if not v.evidence:
            raise ValueError("evidence required")
        if not (v.by.startswith("agent:validation") or v.by.startswith("human:")):
            raise ValueError("only the validation agent or a human may report validation")

    # ---- debug agent escalates ----
    @workflow.signal
    async def escalate(self, e: Escalation) -> None:
        self.blocked[e.step] = {"owner": e.owner, "reason": e.reason}
        await self._notify(e.step, e.owner, e.reason)

    # ---- humans confirm ----
    @workflow.update
    def step_done(self, d: HumanDone) -> str:
        self.passed[d.step] = True
        self.blocked.pop(d.step, None)
        self.approvals.append({"step": d.step, "by": d.by, "evidence": d.evidence})
        return "accepted"

    @step_done.validator
    def _check_step_done(self, d: HumanDone) -> None:
        if not d.by.startswith("human:"):
            raise ValueError("step_done must come from a human")
        if not d.evidence:
            raise ValueError("evidence required")

    @workflow.update
    async def promote(self, p: Promotion) -> str:
        flags = await workflow.execute_activity(apply_flags, args=[self.customer, p.target_env, p.approver],
                                                start_to_close_timeout=timedelta(minutes=5), retry_policy=RETRY)
        self.approvals.append({"promote": p.target_env, "by": p.approver, "flags": sorted(flags)})
        self.env = p.target_env
        return f"promoted to {p.target_env}; flags on: {sorted(flags)}"

    @promote.validator
    def _check_promote(self, p: Promotion) -> None:
        if not p.approver.startswith("human:"):
            raise ValueError("promotion needs a named human approver")
        if p.target_env not in ENV_ORDER or ENV_ORDER.index(p.target_env) != ENV_ORDER.index(self.env) + 1:
            raise ValueError(f"promote one env at a time (current: {self.env})")
        if not all(self.passed.get(s) for s in self.order):
            raise ValueError("all deployment steps must pass first")
        if not self.validations.get(f"uat_{self.env}", {}).get("passed"):
            raise ValueError(f"UAT must pass in {self.env} before promotion")

    @workflow.query
    def status(self) -> dict:
        return {"env": self.env, "passed": sorted(self.passed), "blocked": self.blocked,
                "next": [s for s in self.order if not self.passed.get(s)][:1]}
