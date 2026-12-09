---
name: feature-map
description: Create or update docs/features/, a site map of the app's user-facing features that gives people and agents shared names and exact ways to drive and prove each one. Use when adding a feature, when verify-change finds an unmapped feature, or when a request says things like "the thing in the left sidebar".
---

# feature-map

A feature map is a site map of the app's features from the user's point of view, so people and agents share names for things. The file shape is adapted from pstack's create-verification-skill example (MIT, (c) 2026 Lauren Tan): https://github.com/cursor/plugins/tree/main/pstack/skills/create-verification-skill

## Layout
- docs/features/README.md : baseline preconditions, driving conventions, proof standards, and an index linking every feature file.
- docs/features/<feature>.md : one file per user-facing feature.

## Each feature file
An H1 title and one paragraph on the user-visible behavior, then exactly these H2 sections in this order:
1. Sub-features : short ids, one line each.
2. How to get to it (user POV) : every entry point (button, keyboard shortcut, CLI command, URL).
3. Driving it with <harness> : preconditions, then one bullet per user action with the exact command and the observable result.
4. Gotchas : traps that waste or invalidate a verification run.

## Rules
- User words only: names a person would say. No implementation details.
- Prefer roles, accessible names and stable ids over CSS selectors or coordinates.
- Every feature ends with proof: what to capture and what it must show.
- Start with the top 3 to 5 features, then grow. If a journey fails because seed data is missing, record that in Gotchas. Never weaken the journey to make it pass.
