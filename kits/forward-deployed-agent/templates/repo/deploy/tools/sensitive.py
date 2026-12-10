"""Deterministic sensitive tools (Stage 0). Agents call these; they never get raw credentials.

Every call: typed inputs, idempotency key, audit line, redacted output.
The `_backend` functions are local fakes so the repo runs end to end; replace them with your APIs."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import time
from typing import Any

from deploy.tools.phi import redact_row

ENVS = ("local", "staging", "canary", "prod")
ALLOWED_VIEWS = {"tenant_summary", "sync_counts", "sso_status"}  # views without PHI columns


def _state() -> pathlib.Path:
    p = pathlib.Path(os.environ.get("DEPLOY_STATE_DIR", ".deploy-state"))
    p.mkdir(parents=True, exist_ok=True)
    return p


def _audit(actor: str, tool: str, args: dict, result: str, approved_by: str | None = None) -> None:
    line = {"ts": time.time(), "actor": actor, "tool": tool, "args": args, "result": result, "approved_by": approved_by}
    with open(_state() / "audit.jsonl", "a") as f:  # ship to an append-only store in prod
        f.write(json.dumps(line) + "\n")


def _idempotent(key: str, fn) -> dict:
    path = _state() / "idem" / f"{hashlib.sha256(key.encode()).hexdigest()[:16]}.json"
    path.parent.mkdir(exist_ok=True)
    if path.exists():
        return json.loads(path.read_text())
    out = fn()
    path.write_text(json.dumps(out))
    return out


def _check_env(env: str) -> None:
    if env not in ENVS:
        raise ValueError(f"unknown env {env}")


def _require_approval(env: str, approved_by: str | None) -> None:
    if env in ("canary", "prod") and not (approved_by or "").startswith("human:"):
        raise PermissionError(f"{env} writes need approved_by='human:<name>'")


# ---- tools -----------------------------------------------------------------
def create_tenant(customer: str, region: str, env: str, actor: str) -> dict:
    _check_env(env)
    key = f"create_tenant:{customer}:{env}"
    out = _idempotent(key, lambda: {"tenant_id": f"t_{customer}_{env}", "region": region})
    _audit(actor, "create_tenant", {"customer": customer, "env": env}, "ok")
    return out


def db_readonly_query(view: str, customer: str, env: str, actor: str) -> list[dict[str, Any]]:
    _check_env(env)
    if view not in ALLOWED_VIEWS:
        _audit(actor, "db_readonly_query", {"view": view}, "denied")
        raise PermissionError(f"view {view} not allowed; allowed: {sorted(ALLOWED_VIEWS)}")
    rows = _backend_query(view, customer, env)
    _audit(actor, "db_readonly_query", {"view": view, "customer": customer, "env": env}, f"{len(rows)} rows")
    return [redact_row(r) for r in rows]


def rotate_secret(secret_ref: str, env: str, actor: str, approved_by: str | None = None) -> dict:
    _check_env(env)
    if not secret_ref.startswith("vault://"):
        raise ValueError("secret_ref must be a vault:// reference")
    _require_approval(env, approved_by)
    version = _backend_rotate(secret_ref, env)
    _audit(actor, "rotate_secret", {"secret_ref": secret_ref, "env": env}, f"v{version}", approved_by)
    return {"secret_ref": secret_ref, "version": version}  # never the value


def set_flag(flag: str, env: str, value: bool, actor: str, approved_by: str | None = None) -> dict:
    _check_env(env)
    _require_approval(env, approved_by)
    flags_file = _state() / f"flags-{env}.json"
    flags = json.loads(flags_file.read_text()) if flags_file.exists() else {}
    flags[flag] = value
    flags_file.write_text(json.dumps(flags))
    _audit(actor, "set_flag", {"flag": flag, "env": env, "value": value}, "ok", approved_by)
    return {"flag": flag, "env": env, "value": value}


# ---- local fakes: replace with your systems ---------------------------------
def _backend_query(view: str, customer: str, env: str) -> list[dict]:
    if view == "sync_counts":
        return [{"source_rows": 1000, "dest_rows": 998, "customer": customer}]
    if view == "sso_status":
        return [{"sso": "ok", "admin_email": "admin@example.com"}]
    return [{"tenant_id": f"t_{customer}_{env}", "status": "active"}]


def _backend_rotate(secret_ref: str, env: str) -> int:
    f = _state() / "secret-versions.json"
    versions = json.loads(f.read_text()) if f.exists() else {}
    versions[f"{env}:{secret_ref}"] = versions.get(f"{env}:{secret_ref}", 0) + 1
    f.write_text(json.dumps(versions))
    return versions[f"{env}:{secret_ref}"]
