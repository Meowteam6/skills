**Cause:** IdP admin user exists but isn't in the `app-admins` group, so SSO login returns 403.
**Evidence:** run-110, check R1 (`sso_ok`) failed with `SSO status is denied`.
**Fix:** customer adds the admin user to `app-admins` in their IdP. Not ours to change.
**Owner:** customer. **Verify:** `pytest deploy/uat/generated -k r1 --env=local`.
