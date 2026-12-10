# Stage 6 — UAT agent, promotion local → staging → canary → prod, flags, go-live (weeks 6–7)

**Goal:** the customer's own acceptance criteria become reusable tests that gate every promotion.

**Owners:** customer writes and signs off requirements; validation agent generates tests; eng approves promotions; security signs the gate.

**Create:**
```
deploy/uat/requirements.csv        # export of the requirements Sheet (one row per requirement)
deploy/uat/checks/library.py       # reusable checks (sso_ok, row_count_within, tenant_active)
deploy/uat/generate.py             # rows -> .feature + test_<id>.py
deploy/uat/conftest.py             # --env, --customer, prod_safe marker
deploy/flags/flags.yaml            # flag -> first env it turns on
deploy/security/checklist.md       # T-1 security gate
```

**Requirement row → test:**
```
R2,Nightly sync is complete,source synced in last 24h,we compare row counts,destination is within 1% of source,row_count_within,"{""tolerance"": 0.01}",local|staging|canary|prod,human:lee@acme
```
```python
ENVS = ['local', 'staging', 'canary', 'prod']
pytestmark = pytest.mark.prod_safe

def test_r2(env, customer):
    if env not in ENVS:
        pytest.skip(f"R2 does not run in {env}")
    row_count_within(customer, env, **{'tolerance': 0.01})
```

**Steps:**
1. Customer fills the Sheet; rows without `signed_off_by: human:...` are refused.
2. `python -m deploy.uat.generate deploy/uat/requirements.csv`.
3. Run per env: `pytest deploy/uat/generated --env=staging --customer=acme` (canary/prod add `-m prod_safe`).
4. Validation agent reports `uat_<env>`; a human sends `promote <next env>`; the Update applies that env's flags.
5. T-1: staging UAT green, secrets rotated to prod values, kill switch flag tested, on-call named, customer sign-off, security checklist done.
6. Go-live day: smoke UAT in canary → promote prod → flags on → monitoring schedule on.

**Done when:** promotion is impossible without a green UAT run in the current env and a named approver.

**Pitfalls:** tests that need real PHI (use synthetic test patients/aggregates); hand-edited generated tests (edit the Sheet); flags flipped by hand outside the workflow.
