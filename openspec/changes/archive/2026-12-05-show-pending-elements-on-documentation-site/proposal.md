## Why

The documentation site creates no pages for the specification elements of a change that is not applied. A project whose first change is pending, such as IQVigilant today, shows no capabilities, features or business rules, so they cannot be reviewed on the site before approval.

## What Changes

- Every specification element of a pending change has a page, marked as pending.
- The menu lists those elements under their element type and under their change.

## Capabilities

### New Capabilities

- `features/show-elements-of-pending-changes`: pages for the elements of pending changes

### Modified Capabilities

- none

## Impact

The documentation site builder in `veloiq_framework/documentation_workflow`, its tests, `docs/documentation-workflow.md` and the changelog. No specification file changes. Extension packages and host applications get it on their next site build.
