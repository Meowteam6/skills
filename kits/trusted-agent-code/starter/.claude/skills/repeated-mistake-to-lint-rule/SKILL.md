---
name: repeated-mistake-to-lint-rule
description: Turn a mistake the agent keeps making into a check the repo enforces, instead of another line of instructions. Use when the operator corrects you, when the same review comment shows up twice, or when asked to make a mistake impossible.
---

# repeated-mistake-to-lint-rule

Adapted from the ideas in pstack's correct, no-prose and principle-encode-lessons-in-structure (MIT, (c) 2026 Lauren Tan): https://github.com/cursor/plugins/tree/main/pstack . Read those for the full versions. Order of operations: lint rule first, then clean up old examples, then verification.

Assume every contributor is an agent that sees only the files it opened and copies the nearest example. Make a change that looks right from one file right for the whole repo.

## Steps
1. Name the mistake class and find evidence: past commits, reverts, review comments, comments that explain a workaround. A class counts once it has happened twice.
2. Fix it at the highest level that works:
   a. Architecture: one owner per piece of state, one supported way per task, wrong imports fail, old ways and dead code deleted.
   b. Types: make the bad state impossible to write.
   c. Lint or CI check whose error message names the file, function or hook to use instead. If the pattern is already common, fail only on new occurrences.
   d. Test the behavior, not the implementation.
   e. Docs or AGENTS.md last, and only for judgment calls. Nothing fails when an agent skips them.
3. Prove the check fails on a real past instance (use git history), then passes on the fix. Run the same command locally and in CI.
4. Clean up old instances so the next agent cannot copy them.
5. Exceptions go on the offending line with a reason, an expiry date and a human approver.
6. Add one row to the rules table in AGENTS.md: rule, enforced by. If the rule was already there and nothing enforced it, that was a repeat: fix it one level higher in the same change.

## Reply
For each class: the evidence, the level you picked, and why a higher level did not work.
