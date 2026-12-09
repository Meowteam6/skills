# AGENTS.md

Short on purpose. If a check can enforce a rule, the check enforces it and the rule is not written here.

## Commands
- npm run verify (or your package manager equivalent) : lint + typecheck + tests + dependency boundaries. Run before every PR. CI runs the same command.
- node scripts/verify.mjs <url> <button-name> artifacts/<feature-id> : drive the real app and save proof.png
- Skills: verify-change, repeated-mistake-to-lint-rule, feature-map

## Rules and what enforces them
| Rule | Enforced by |
| No useEffect or timers in product code | eslint.config.js (no-restricted-syntax) |
| Renderer code never imports main-process code | .dependency-cruiser.cjs (no-renderer-to-main) |
| No comments except tool directives | eslint-rules/no-comments.js |
| Every user-facing feature has a map entry | docs/features/ (feature-map skill) |

## Judgment calls (nothing fails if you skip these, keep this list short)
- Prefer deleting code to adding abstractions.
- If a request is ambiguous about user-visible behavior, restate it in your own words before building.

## When the operator corrects you
Do not add a line to this file. Run the repeated-mistake-to-lint-rule skill so the mistake becomes impossible, then add one row to the table above.

## Before you say done
Run the verify-change skill. Report the evidence paths, not just "it works".
