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
