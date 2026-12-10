#!/usr/bin/env python3
"""PreToolUse: deny improvised sensitive commands and agent-sent approvals.
PostToolUse: DETECT PHI-like data in tool output and flag it (redaction happens in deploy/tools/phi.py).
Reads the Claude Code hook JSON on stdin. PreToolUse denies via JSON permissionDecision; PostToolUse flags via exit 2."""
import json
import re
import sys

DENY = [
    (r"\b(psql|mysql|mongosh|redis-cli)\b", "use db_readonly_query (deploy/tools)"),
    (r"\bkubectl\b|\bhelm\b", "use the deploy tools, not the cluster CLI"),
    (r"secretsmanager|\bvault\s+(kv|read|write)|\bgcloud\s+secrets", "use rotate_secret; never read secrets"),
    (r"(cat|less|head|tail|grep)\b.*\.env\b", "never read .env files"),
    (r"deploy\.workflow\.cli\s+(approve|promote|done)\b", "approvals come from humans, not agents"),
    (r"169\.254\.169\.254|metadata\.google\.internal", "no cloud metadata access"),
]
PHI = {
    "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
    "mrn": r"\bMRN\W{0,3}\d{5,}\b",
    "dob": r"\b(?:dob|date of birth)\W{0,3}\d{1,4}[-/]\d{1,2}[-/]\d{1,4}\b",
    "email": r"\b[\w.+-]+@[\w-]+\.[a-z]{2,}\b",
    "phone": r"\b(?:\+1[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b",
}


def main() -> int:
    event = json.load(sys.stdin)
    phase = event.get("hook_event_name", "PreToolUse")
    if phase == "PreToolUse":
        cmd = (event.get("tool_input") or {}).get("command", "")
        for pattern, why in DENY:
            if re.search(pattern, cmd, re.I):
                print(json.dumps({"hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": f"Blocked by guard: {why}.",
                }}))
                return 0
        return 0
    out = json.dumps(event.get("tool_response", ""))
    hits = [name for name, pattern in PHI.items() if re.search(pattern, out, re.I)]
    if hits:
        # Report pattern names only, never the matched text.
        print(f"PHI-like data in tool output ({', '.join(hits)}). Do not repeat it; tell the owner.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
