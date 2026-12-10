"""R3: Tenant is active
Given tenant created. When we read tenant status. Then status is active.
Signed off by human:lee@acme. Generated from the requirements sheet; edit the sheet, not this file."""
import pytest

from deploy.uat.checks.library import tenant_active

ENVS = ['local', 'staging']


def test_r3(env, customer):
    if env not in ENVS:
        pytest.skip(f"R3 does not run in {env}")
    tenant_active(customer, env, **{})
