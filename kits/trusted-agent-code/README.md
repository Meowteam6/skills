# Ship agent code you can trust: the setup kit

**Set up a repo where the codebase blocks bad agent code and agents prove their own changes, so you review proof instead of diffs.**

## Where to put your effort

1. **Codebase design.** APIs, architecture and folders that make the mistake impossible.
2. **Static analysis.** Lint rules, types, compiler and tests that catch what the code still allows.
3. **Verification.** Run the app and check invariants: runtime, TLA+, Lean.
4. **Prose.** Rules, skills and AGENTS.md, only for judgment calls.
5. **Human review.** Review proof, not diffs.

**Wide is cheap** and checked every time. **Narrow is costly.** Fix problems at the widest layer that works.

## The rules
- **Turn every repeated correction into a check.** Don't add another line to AGENTS.md.
- **Fix it at the widest layer that works.** Architecture, then types, then lint, then tests, then docs.
- **Ban APIs that need nuance.** Agents misuse them, and every copy spreads.
- **Delete old workarounds.** Agents copy the nearest example in your repo.
- **Replace comments with lint messages.** Say what to fix, right when the rule breaks.
- **Make agents prove their work.** Drive the real app and save proof.png.
- **Spend tokens on verification.** Checking is where the trust comes from.

## Setups

*Code configs are illustrative examples, tested on small demo projects. Folder names are placeholders.*

### 1. When an agent repeats a mistake
1. **Add a lint rule.** Block new occurrences. If the pattern is already common, fail only on new ones.
2. **Prove the check works.** It must fail on a real past mistake, then pass on the fix. Same command locally and in CI.
3. **Clean up old instances.** So the next agent cannot copy them.
4. **Give the agent a way to verify.** Run the change and capture proof.
5. **Record it.** One row in the AGENTS.md rules table: rule, enforced by.

### 2. eslint.config.js: ban useEffect and timers, with fix-it messages
```js
import tseslint from "typescript-eslint";
import noComments from "./eslint-rules/no-comments.js";

const localPlugin = { rules: { "no-comments": noComments } };

export default tseslint.config(
  ...tseslint.configs.recommended,
  {
    files: ["src/**/*.{ts,tsx}"],
    plugins: { local: localPlugin },
    rules: { "local/no-comments": "error" },
  },
  {
    files: ["src/product/**/*.{ts,tsx}"],
    rules: {
      "no-restricted-syntax": [
        "error",
        {
          selector: "CallExpression[callee.name='useEffect']",
          message:
            "useEffect is banned in product code. Derive the value during render, handle it in the event handler, or use an approved hook from src/framework/hooks. If none fits, add one there instead of an effect here.",
        },
        {
          selector:
            "CallExpression[callee.name=/^(setTimeout|setInterval|requestAnimationFrame|requestIdleCallback)$/]",
          message:
            "Timers are banned in product code. A timer is patching over an ordering or ownership problem. Fix the root cause (state owner, event source), or use the scheduler helper in src/framework with a named reason.",
        },
      ],
    },
  },
);
```

### 3. eslint-rules/no-comments.js: no comments except tool directives
```js
// Local ESLint rule: ban comments except tool directives.
const ALLOWED = /^\s*(eslint-|@ts-|prettier-ignore|istanbul |c8 |#region|#endregion)/;

export default {
  meta: {
    type: "suggestion",
    schema: [],
    messages: {
      noComment:
        "Comments are banned here. If this explains a workaround, fix the root cause. If it states a rule, encode it as a type, lint rule, or test and delete the comment. If it is a real constraint, ask a human to approve an exception.",
    },
  },
  create(context) {
    const sourceCode = context.sourceCode;
    return {
      Program() {
        for (const comment of sourceCode.getAllComments()) {
          if (ALLOWED.test(comment.value)) continue;
          context.report({ loc: comment.loc, messageId: "noComment" });
        }
      },
    };
  },
};
```

### 4. .dependency-cruiser.cjs: keep main and renderer apart
Run: `npx depcruise src --config .dependency-cruiser.cjs`

```js
/** @type {import('dependency-cruiser').IConfiguration} */
module.exports = {
  forbidden: [
    {
      name: "no-renderer-to-main",
      comment:
        "Renderer code must never import main-process code (not even types). Put shared types in src/shared. Importing main code into the renderer causes long tasks and jank.",
      severity: "error",
      from: { path: "^src/electron-renderer" },
      to: { path: "^src/electron-main" },
    },
    {
      name: "no-main-to-renderer",
      comment:
        "Main-process code must never import renderer code. Put shared code in src/shared.",
      severity: "error",
      from: { path: "^src/electron-main" },
      to: { path: "^src/electron-renderer" },
    },
  ],
  options: {
    tsConfig: { fileName: "tsconfig.json" },
    doNotFollow: { path: "node_modules" },
  },
};
```

### 5. docs/features: a feature map
Index plus one file per feature, with four fixed sections.

```markdown
# Feature map

Baseline preconditions
- App runs at <url> with a disposable data directory.
- Seed data: <what must exist>.

Driving conventions
- Prefer roles and accessible names over CSS selectors.
- Restore seeded data after a mutation. Never delete proof artifacts.

Proof standards
- UI: an ARIA snapshot plus a screenshot (proof.png) that shows the app identity.
- CLI: command, stdout, stderr, exit code.

Features
- [Settings](./settings.md)
```

```markdown
# Settings

The user opens Settings from the left sidebar and sees the settings page.

## Sub-features
- settings-open : opens the settings page.

## How to get to it (user POV)
- Click the Settings button in the left sidebar.

## Driving it with scripts/verify.mjs
Preconditions: app is healthy at the baseline URL.
- Open Settings. Run node scripts/verify.mjs <url> "Settings" artifacts/settings-open. The ARIA snapshot contains a heading named Settings and proof.png shows the page.

## Gotchas
- The button name is matched exactly. Use the accessible name, not the icon.
```

### 6. scripts/verify.mjs: drive the app, save proof.png
```js
#!/usr/bin/env node
// Usage: node scripts/verify.mjs <url> <button-name> [out-dir]
// Clicks a named button in the running app, saves an ARIA snapshot and proof.png.
import { chromium } from "playwright";
import { mkdir, writeFile } from "node:fs/promises";

const [url, buttonName, outDir = "artifacts"] = process.argv.slice(2);
if (!url || !buttonName) {
  console.error("usage: verify.mjs <url> <button-name> [out-dir]");
  process.exit(2);
}

await mkdir(outDir, { recursive: true });
const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  await page.goto(url, { waitUntil: "networkidle" });
  await page.getByRole("button", { name: buttonName }).click();
  await writeFile(outDir + "/after.aria.txt", await page.locator("body").ariaSnapshot());
  await page.screenshot({ path: outDir + "/proof.png" });
  console.log(JSON.stringify({ ok: true, url: url, clicked: buttonName, proof: outDir + "/proof.png" }));
} catch (error) {
  console.error(JSON.stringify({ ok: false, error: String(error) }));
  process.exitCode = 1;
} finally {
  await browser.close();
}
```

## Starter kit

Copy each file from [starter/](starter/) to the same path in your repo. Skills go in `.claude/skills/` for Claude Code, `.cursor/skills/` for Cursor; the repo-root [skills/](../../skills/) folder works the same.

**Install the tools**
```bash
npm i -D eslint@9 typescript typescript-eslint dependency-cruiser playwright
npx playwright install chromium
mkdir -p eslint-rules scripts docs/features .claude/skills
# copy each file from starter/ to the same path in your repo
# (use .cursor/skills/ instead of .claude/skills/ if you use Cursor)
```

**package.json (scripts)**
```json
{
  "type": "module",
  "scripts": {
    "lint": "eslint src",
    "typecheck": "tsc --noEmit",
    "deps": "depcruise src --config .dependency-cruiser.cjs",
    "verify": "npm run lint && npm run typecheck && npm run deps && npm test"
  }
}
```

| File | What it does |
| --- | --- |
| [AGENTS.md](starter/AGENTS.md) | Short on purpose: commands, a rules table (rule, enforced by), and a few judgment calls. |
| [.claude/skills/verify-change/SKILL.md](starter/.claude/skills/verify-change/SKILL.md) | Prove a change on the real app through the real user path and save proof. |
| [.claude/skills/repeated-mistake-to-lint-rule/SKILL.md](starter/.claude/skills/repeated-mistake-to-lint-rule/SKILL.md) | Turn a repeated agent mistake into a check the repo enforces. |
| [.claude/skills/feature-map/SKILL.md](starter/.claude/skills/feature-map/SKILL.md) | Build docs/features/, a site map of features from the user's point of view. |
| [eslint.config.js](starter/eslint.config.js), [eslint-rules/no-comments.js](starter/eslint-rules/no-comments.js), [.dependency-cruiser.cjs](starter/.dependency-cruiser.cjs), [scripts/verify.mjs](starter/scripts/verify.mjs), [docs/features/](starter/docs/features/) | The checks and proof script from Setups 2–6. |

## Resources

| pstack skill | What it does |
| --- | --- |
| [correct](https://github.com/cursor/plugins/tree/main/pstack/skills/correct) | Find repeated agent mistakes and make each one impossible. |
| [create-verification-skill](https://github.com/cursor/plugins/tree/main/pstack/skills/create-verification-skill) | Generate a skill that drives your app and captures proof. |
| [feature-map](https://github.com/cursor/plugins/tree/main/pstack/skills/create-verification-skill/references/feature-map-example) | See the feature-map example bundled with create-verification-skill. |
| [no-comments](https://github.com/cursor/plugins/tree/main/pstack/skills/no-comments) | Delete comments that excuse workarounds, and encode real constraints. |
| [no-prose](https://github.com/cursor/plugins/tree/main/pstack/skills/no-prose) | Replace enforceable agent prose with code, types, lints and tests. |
| [principle-encode-lessons-in-structure](https://github.com/cursor/plugins/tree/main/pstack/skills/principle-encode-lessons-in-structure) | Turn a repeated instruction into a lint, flag, check or script. |
| [statechart](https://github.com/cursor/plugins/tree/main/pstack/skills/statechart) | Check a TLA+ model or Lean 4 proof and draw it as Mermaid. |
| [poteto-mode](https://github.com/cursor/plugins/tree/main/pstack/skills/poteto-mode) | The main entry point to pstack for rigorous work. |

Credit: ideas extracted from Lauren Tan's talk ["All code is slop except mine"](https://ai.engineer/talks/O_zcc6Xl12g-all-code-is-slop-except-mine) ([video](https://youtu.be/O_zcc6Xl12g)); upstream skills: [pstack](https://github.com/cursor/plugins/tree/main/pstack) (MIT).
