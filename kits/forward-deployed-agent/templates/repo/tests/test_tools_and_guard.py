import json
import subprocess
import sys

import pytest

from deploy.tools import sensitive
from deploy.tools.phi import redact_row


@pytest.fixture(autouse=True)
def state(tmp_path, monkeypatch):
    monkeypatch.setenv("DEPLOY_STATE_DIR", str(tmp_path))
    return tmp_path


def test_create_tenant_is_idempotent_and_audited(state):
    a = sensitive.create_tenant("acme", "us", "local", "agent:deploy")
    b = sensitive.create_tenant("acme", "us", "local", "agent:deploy")
    assert a == b
    lines = (state / "audit.jsonl").read_text().splitlines()
    assert len(lines) == 2 and json.loads(lines[0])["actor"] == "agent:deploy"


def test_query_denies_non_allowlisted_view():
    with pytest.raises(PermissionError):
        sensitive.db_readonly_query("patients", "acme", "local", "agent:x")


def test_query_output_is_redacted():
    rows = sensitive.db_readonly_query("sso_status", "acme", "local", "agent:x")
    assert rows[0]["admin_email"] == "[EMAIL]"
    assert redact_row({"note": "call 555-123-4567"})["note"] == "call [PHONE]"


def test_prod_writes_need_human_approval():
    with pytest.raises(PermissionError):
        sensitive.rotate_secret("vault://x", "prod", "agent:deploy")
    assert sensitive.rotate_secret("vault://x", "prod", "agent:deploy", "human:sam")["version"] == 1


def hook(event):
    return subprocess.run([sys.executable, ".claude/hooks/guard.py"], input=json.dumps(event), capture_output=True, text=True)


@pytest.mark.parametrize("cmd", ["psql -h prod", "kubectl get pods", "cat .env",
                                 "python -m deploy.workflow.cli promote acme prod --approver human:me"])
def test_guard_denies(cmd):
    out = hook({"hook_event_name": "PreToolUse", "tool_input": {"command": cmd}})
    assert json.loads(out.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"


def test_guard_allows_normal_command():
    out = hook({"hook_event_name": "PreToolUse", "tool_input": {"command": "python -m deploy.tools.cli query --view sync_counts --customer acme"}})
    assert out.returncode == 0 and out.stdout == ""


def test_guard_flags_phi_in_output():
    out = hook({"hook_event_name": "PostToolUse", "tool_response": "ssn 123-45-6789"})
    assert out.returncode == 2 and "123-45-6789" not in out.stderr
