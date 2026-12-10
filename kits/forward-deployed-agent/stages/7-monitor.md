# Stage 7 — Continuous UAT + drift monitoring (week 8 onward)

**Goal:** the same UAT suite keeps running in prod and failures route to the debug agent and a human.

**Owners:** eng on call; CS sees status for their customers.

**Create:** `deploy/workflow/monitor.py` (`UATMonitor` workflow + `create_schedule`).

**Steps:**
1. `python -m deploy.workflow.monitor acme` creates `uat-acme-hourly`, a Temporal Schedule (`ScheduleIntervalSpec(every=1h)`).
2. Each run: `run_uat(prod, prod_safe)` + `drift_check` (row counts within 1%). Failure → `notify_owner(eng)` and the debug agent opens findings.
3. Dashboard (from audit log + workflow Queries): pass rate per scenario per env, drift per source, open incidents, time to fix, last run.
4. Every incident gets a new requirement row → new test.

**Done when:** a seeded drift (dest 5% short) pages the owner within one interval.

**Pitfalls:** monitoring that reads real PHI rows; flaky checks nobody owns; no "last run" alert when the schedule itself stops.
