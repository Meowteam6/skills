"""R2: Nightly sync is complete
Given source synced in last 24h. When we compare row counts. Then destination is within 1% of source.
Signed off by human:lee@acme. Generated from the requirements sheet; edit the sheet, not this file."""
import pytest

from deploy.uat.checks.library import row_count_within

ENVS = ['local', 'staging', 'canary', 'prod']
pytestmark = pytest.mark.prod_safe


def test_r2(env, customer):
    if env not in ENVS:
        pytest.skip(f"R2 does not run in {env}")
    row_count_within(customer, env, **{'tolerance': 0.01})
