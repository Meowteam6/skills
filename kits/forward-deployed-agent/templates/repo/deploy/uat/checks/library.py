"""Reusable UAT checks. Each takes (customer, env, **params) and raises AssertionError on failure.
They read through the deterministic tools, so tests never touch raw credentials or PHI."""
from deploy.tools import sensitive

ACTOR = "agent:validation"


def sso_ok(customer: str, env: str) -> None:
    row = sensitive.db_readonly_query("sso_status", customer, env, ACTOR)[0]
    assert row["sso"] == "ok", f"SSO status is {row['sso']}"


def row_count_within(customer: str, env: str, tolerance: float = 0.01) -> None:
    row = sensitive.db_readonly_query("sync_counts", customer, env, ACTOR)[0]
    src, dst = row["source_rows"], row["dest_rows"]
    assert abs(src - dst) <= tolerance * src, f"drift: source={src} dest={dst}"


def tenant_active(customer: str, env: str) -> None:
    row = sensitive.db_readonly_query("tenant_summary", customer, env, ACTOR)[0]
    assert row["status"] == "active", f"tenant status {row['status']}"


CHECKS = {"sso_ok": sso_ok, "row_count_within": row_count_within, "tenant_active": tenant_active}
