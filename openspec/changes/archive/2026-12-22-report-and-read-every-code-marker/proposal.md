## Why

`veloiq docs spec index-code` reads a code marker only when a function, class or component starts within the next seven lines. Any other code marker is dropped without a message, so a requirement that is built shows as not implemented. In the IQVigilant repository 46 of 512 code markers were dropped this way.

## What Changes

- A code marker is read above a multi-line decorator, above a TypeScript `interface`, `type` or `enum`, inside the body of a definition, above a module-level assignment, and in a stack of any length.
- A code marker that still cannot be attached to code is reported with its source file and line number.

## Capabilities

### New Capabilities

- `capabilities/compute-implementation-status-from-code`: the implementation status matches the code markers
- `features/read-a-code-marker-wherever-it-is-written`: where a code marker is read
- `features/report-a-code-marker-that-cannot-be-read`: no code marker is dropped silently

### Modified Capabilities

- None

## Impact

- `backend/veloiq_framework/documentation_workflow/index_code_markers_for_specifications.py`, its tests, `docs/documentation-workflow.md` and `CHANGELOG.md`.
- Code markers that were dropped start to count in every repository. A code marker placed on a requirement that is not met would then show it as implemented, so each repository reviews its newly read code markers. In IQVigilant the code marker of the requirement "Clickable values" is one such case.
