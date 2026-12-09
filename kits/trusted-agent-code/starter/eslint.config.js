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
