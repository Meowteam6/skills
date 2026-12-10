"""Deterministic side effects. Replace the bodies with your real APIs."""
from temporalio import activity


@activity.defn
async def create_tenant(customer: str, region: str) -> str:
    """Create (or return the existing) tenant for a customer. Idempotent."""
    return f"t_{customer}_{region}"


@activity.defn
async def configure_sso(tenant_id: str) -> str:
    """Configure SSO for the tenant. Returns 'sso: ok' or raises."""
    return "sso: ok"


@activity.defn
async def promote(tenant_id: str, env: str, approved_by: str) -> str:
    """Flip the tenant's flags for env. Only called after a human approval."""
    return f"{tenant_id} live in {env} (approved by {approved_by})"
