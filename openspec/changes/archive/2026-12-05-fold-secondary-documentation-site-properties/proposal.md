## Why

The properties table fills the first screen of an element page, so the reader has to scroll before reaching the text of the specification.

## What Changes

- The properties table keeps the rows that guide reading; the other rows are folded below it.

## Capabilities

### New Capabilities

- `features/fold-secondary-element-properties`: The properties table keeps the rows that guide reading; the other rows are folded below it.

### Modified Capabilities

- `capabilities/read-specifications-on-documentation-site`: text before secondary properties

## Impact

The documentation site builder in `veloiq_framework/documentation_workflow`, its tests, `docs/documentation-workflow.md` and the changelog. The capability is created by `collapse-documentation-site-panels`, which is applied first.
