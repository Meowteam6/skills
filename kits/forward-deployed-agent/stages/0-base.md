# Stage 0 — Base layer: devkit + deterministic sensitive tools (week 1)

**Goal:** an agent can do every sensitive action only through typed, audited, idempotent tools in a sandbox.

**Owners:** eng builds; security reviews the tool list and deny rules.

**Create:**
```
AGENTS.md                      # hard rules (copy templates/repo/AGENTS.md)
CLAUDE.md                      # "@AGENTS.md"
.claude/settings.json          # hooks + permission denies
.claude/hooks/guard.py         # PreToolUse deny list, PostToolUse PHI detector
deploy/tools/sensitive.py      # create_tenant, db_readonly_query, rotate_secret, set_flag
deploy/tools/phi.py            # deterministic redaction
deploy/tools/cli.py            # one CLI for scripts and the skill
tests/test_tools_and_guard.py
```

**Steps:**
1. Copy the files above from `templates/repo/`.
2. Replace the `_backend_*` fakes in `sensitive.py` with your APIs. Keep the shape: typed args, `actor`, idempotency key, `_audit`, redacted output, `_require_approval` for canary/prod.
3. Put every credential behind your secrets manager; tools fetch it per call with a scoped, short-lived token. The agent sees only `vault://` references.
4. Extend `ALLOWED_VIEWS` with read views that exclude PHI columns.
5. Run the agent in a sandbox (devcontainer, cloud VM or devbox) with an egress allowlist: model endpoint, secrets manager, package mirror.

**Commands:**
```bash
pip install -r requirements.txt
python -m pytest tests/test_tools_and_guard.py -q
echo '{"hook_event_name":"PreToolUse","tool_input":{"command":"psql -h prod"}}' | python .claude/hooks/guard.py
```

**Done when:** tests pass; the hook denies `psql`, `kubectl`, `cat .env` and agent-sent `promote`; every tool call writes an audit line; a prod write without `human:` approval raises.

**Move on when:** the tools cover every sensitive action in your current manual runbook.

**Pitfalls:** tools that return raw rows (redact inside the tool); a "temporary" admin credential for the agent; hooks as the only redaction (they detect, tools redact).
