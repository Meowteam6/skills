#!/usr/bin/env bash
# Stage 1 script: deterministic, idempotent, prints one JSON line. Replace the body with your SSO API call.
set -euo pipefail
customer="$1"; env="${2:-local}"
"${PYTHON:-python3}" -m deploy.tools.cli query --view sso_status --customer "$customer" --env "$env" \
  | "${PYTHON:-python3}" -c 'import json,sys; r=json.load(sys.stdin)[0]; print(json.dumps({"sso": r["sso"]}))'
