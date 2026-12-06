## Why

On long pages a reader has to scroll back by hand, and reading elements one after another needs a trip to the menu each time.

## What Changes

- A back to top button and links to the previous and next page.

## Capabilities

### New Capabilities

- `features/navigate-documentation-site-pages`: A back to top button and links to the previous and next page.

### Modified Capabilities

- `capabilities/read-specifications-on-documentation-site`: reader moves between pages

## Impact

The documentation site builder in `veloiq_framework/documentation_workflow`, its tests, `docs/documentation-workflow.md` and the changelog. The capability is created by `collapse-documentation-site-panels`, which is applied first.
