"""R1: Admin can sign in with SSO
Given tenant exists. When admin signs in through the IdP. Then they land on the dashboard as admin.
Signed off by human:lee@acme. Generated from the requirements sheet; edit the sheet, not this file."""
import pytest

from deploy.uat.checks.library import sso_ok

ENVS = ['local', 'staging', 'canary', 'prod']
pytestmark = pytest.mark.prod_safe


def test_r1(env, customer):
    if env not in ENVS:
        pytest.skip(f"R1 does not run in {env}")
    sso_ok(customer, env, **{})
