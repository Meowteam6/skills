---
name: verify-change
description: Prove a code change works by driving the real app the way a user would and saving evidence (screenshot, ARIA snapshot, command output). Use before saying a task is done, before opening a PR, or when asked to verify.
---

# verify-change

Adapted from the ideas in pstack's create-verification-skill and principle-prove-it-works (MIT, (c) 2026 Lauren Tan): https://github.com/cursor/plugins/tree/main/pstack . Read those for the full versions.

Compiling, or passing unit tests alone, is not proof. Prove the change on the real app through the real user path.

## Project commands (fill these in once, then keep them true)
- Launch: <command that starts the app with a disposable data dir, e.g. DATA_DIR=/tmp/verify-$RUN_ID npm run dev>
- Ready when: <a log line or a URL that returns 200 and shows the app, not just an open port>
- Doctor: <read-only check: right build, right port, started by this run>
- Teardown: <stop only the processes this run started>

## Steps
1. Find the feature in docs/features/README.md. Use its entry points and "Driving it" steps. If it is not mapped, add it first with the feature-map skill.
2. Launch from a clean data dir and wait until the app is usable. Never drive an instance you did not start.
3. Run the doctor check. If it fails, stop and report; do not drive a wrong build.
4. Drive the feature through its real user path: node scripts/verify.mjs <url> "<button name>" artifacts/<feature-id>. Prefer roles and accessible names over CSS selectors or coordinates.
5. Capture the action and the resulting state: proof.png, the ARIA snapshot, and for side effects (file written, row inserted) a second read-only view of the stored value.
6. Tear down what you started. Keep artifacts/.
7. Report: feature id, entry point used, commands run, evidence paths, and anything you could not reach. Never report a skipped entry point as verified through a different one.
