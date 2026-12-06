## Why

The documentation site only has a light page, which is tiring in long reading sessions and differs from the application, which has light and dark modes.

## What Changes

- A light and dark switch in the site header, starting from the preference of the reader's system and remembered by the browser.

## Capabilities

### New Capabilities

- `features/switch-documentation-site-colour-mode`: A light and dark switch in the site header, starting from the preference of the reader's system and remembered by the browser.

### Modified Capabilities

- `capabilities/read-specifications-on-documentation-site`: reader chooses light or dark

## Impact

The documentation site builder in `veloiq_framework/documentation_workflow`, its tests, `docs/documentation-workflow.md` and the changelog. The capability is created by `collapse-documentation-site-panels`, which is applied first.
