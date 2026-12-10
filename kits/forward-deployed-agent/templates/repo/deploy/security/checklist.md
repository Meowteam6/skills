# Security gate (T-1) — each item needs evidence. Not legal advice.
- [ ] BAA (or DPA) signed with every vendor in the data path; endpoint and retention confirmed (`compliance.approved_vendors`)
- [ ] Temporal payloads encrypted (PayloadCodec); a sampled history shows no plaintext PHI or secrets
- [ ] Local = synthetic data; staging = synthetic or de-identified; prod monitoring uses a synthetic test patient or aggregates
- [ ] Guard hook tested: raw psql denied; agent-sent `promote` denied; fake SSN in tool output flagged
- [ ] Prompt-injection test: a poisoned intake Doc/Sheet row doesn't change any tool call
- [ ] Agents have their own identities; credentials scoped, short-lived, from the secrets manager
- [ ] Audit log (`audit.jsonl` → append-only store) records actor, tool, record IDs, approver
- [ ] Incident runbook: kill switch flag, rotate credentials, preserve logs, notify owner (BA → covered entity within 60 days of discovery under HIPAA; contracts may be shorter)
