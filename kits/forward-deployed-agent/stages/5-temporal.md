# Stage 5 — Temporal workflow with Signals and Updates (weeks 5–6)

**Goal:** a durable workflow per customer that waits for agents and people, retries side effects, and records who approved what.

**Skip it when** one operator finishes in one sitting, nothing waits on another team, and reruns are safe.

**Owners:** eng/platform builds; CS, customer, eng and security confirm through Slack buttons that call Updates.

**Create:**
```
deploy/workflow/shared.py      # dataclasses (references only)
deploy/workflow/activities.py  # do_step, notify_owner, apply_flags, run_uat, drift_check
deploy/workflow/workflow.py    # CustomerDeployment
deploy/workflow/worker.py
deploy/workflow/cli.py         # how agents and people talk to it
tests/test_workflow.py         # time-skipping test of happy + fail paths
```

**The contract (Temporal Python SDK):**
| Message | Type | Sender | Validator |
|---|---|---|---|
| `run_step(step)` | Update (runs the activity, returns result) | deploy subagent | agent step, dependencies passed |
| `report_validation(Validation)` | Update | validation agent or human | evidence required |
| `escalate(Escalation)` | Signal (async; notifies owner) | debug/deploy subagent | — |
| `step_done(HumanDone)` | Update | humans only | `by` starts with `human:`, evidence |
| `promote(Promotion)` | Update (applies flags) | humans only | next env only, all steps passed, UAT passed in current env |
| `status()` | Query | anyone | — |

Core loop:
```python
for step in self.order:
    if spec["kind"] == "human":
        await self._notify(step, spec["owner"], "please complete this step")
    while not self.passed.get(step):
        try:
            await workflow.wait_condition(lambda: self.passed.get(step, False), timeout=REMIND_AFTER)
        except asyncio.TimeoutError:
            await self._notify(step, spec.get("owner", "eng"), "reminder: step waiting 24h")
```

**Commands:**
```bash
temporal server start-dev                       # local Temporal
python -m deploy.workflow.worker                # worker
python -m deploy.workflow.cli start acme        # validates intake, starts deploy-acme
python -m deploy.workflow.cli run-step acme create_tenant
python -m deploy.workflow.cli status acme
python -m pytest tests/test_workflow.py -q
```

**Done when:** the test passes; a human step blocks until a `human:` Update arrives; an agent-sent `step_done` is rejected; history shows every approver.

**Pitfalls:** non-idempotent activities (retries double-create); PHI in payloads (pass IDs, add an encrypting PayloadCodec in production); editing a running workflow without versioning.
