"""Payload types. References and statuses only: never PHI or secret values in workflow history."""
from dataclasses import dataclass, field

TASK_QUEUE = "deploy"
ENV_ORDER = ["local", "staging", "canary", "prod"]


@dataclass
class StepRequest:
    customer: str
    step: str
    env: str
    intake: dict


@dataclass
class StepResult:
    step: str
    ok: bool
    outputs: dict = field(default_factory=dict)


@dataclass
class Validation:
    step: str          # a step name, or uat_<env>
    passed: bool
    evidence: str      # link or run id, never PHI
    by: str            # agent:validation or human:<name>


@dataclass
class HumanDone:
    step: str
    by: str            # human:<name>  (Temporal records the client, not the person)
    evidence: str


@dataclass
class Escalation:
    customer: str
    step: str
    owner: str         # cs | customer | eng | security
    reason: str


@dataclass
class Promotion:
    target_env: str
    approver: str      # human:<name>
