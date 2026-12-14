## Why

New specification changes keep being recorded under the wrong Product Version, and the status views leave readers unsure whether a change is pending. `veloiq docs change apply` without `--product-version` stamps the latest git tag, a Product Version that was already released, on work that is not released (for example, changes applied in December 2026 are listed under v0.9.10, tagged in August 2026). No written rule says that new work belongs to `unreleased`, and host applications created with `veloiq new` receive no specification workflow at all, so each assistant guesses. The status summary counts only applied elements, which makes a Pending Change look as if it were missing.

## What Changes

- `veloiq docs change apply` and `veloiq docs spec generate-data-model` stamp `unreleased` unless the author names a Product Version.
- The common specification workflow states the versioning rule and where each change is tracked from proposal to release.
- `veloiq new` copies the common specification workflow into each host application.
- The status summary of the documentation site counts the elements of Pending Changes next to Implemented, Partial and Planned, and shows the epic of every pending element.

## Capabilities

### New Capabilities

- `capabilities/trace-specification-changes-by-release`: Every specification change is traceable from its proposal, through its application, to the Product Version that releases it.
- `features/stamp-applied-changes-as-unreleased`: Applying a change stamps `unreleased` unless the author names a Product Version.
- `features/document-where-each-change-is-tracked`: The common specification workflow states the versioning rule and where a Pending Change and an Applied Change are tracked.
- `features/ship-specification-workflow-with-new-applications`: A new host application contains the specification workflow.
- `features/show-pending-changes-in-status-summary`: The status summary counts pending elements and shows the epic of each.

### Modified Capabilities

- none

## Impact

`cli/docs.py`, the documentation workflow of `veloiq_framework`, the scaffold of `veloiq new`, the documentation site build, `docs/common-specification-workflow.md`, `docs/documentation-workflow.md`, the `/docs-apply` command text, tests and `openspec/CHANGELOG.md`. The extension packages need no code change: their `docs/specification-workflow.md` already requires the common workflow.
