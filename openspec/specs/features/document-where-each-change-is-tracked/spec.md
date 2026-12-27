---
name: document-where-each-change-is-tracked
type: feature
capability: trace-specification-changes-by-release
data-not-applicable: documentation text; no stored data
created: '2026-12-13'
created-in-version: unreleased
last-changed: '2026-12-13'
last-changed-in-version: unreleased
origin:
  changes:
  - trace-specification-changes-from-proposal-to-release
  epics:
  - authors-trace-each-change-from-proposal-to-release
  stories:
  - author-finds-where-each-change-is-tracked
implementation-status: implemented
implemented-in-version: unreleased
requirements-marked-by-hand: 2
marked-by-hand-in:
- docs/common-specification-workflow.md
---
# features/document-where-each-change-is-tracked Specification

## Purpose

The common specification workflow tells an author and a code assistant which Product Version a new change takes and where a change is tracked at each stage.

## Requirements

### Requirement: State the Product Version of a new change
`docs/common-specification-workflow.md` SHALL state that a new change is applied without `--product-version`, so it is recorded under `unreleased`, and that a Product Version is named only when the author asks for it. Its instructions for `/docs-apply` SHALL say the same.

#### Scenario: Assistant applies a change
- **WHEN** a code assistant reads the workflow before applying a change
- **THEN** it applies the change without `--product-version` unless the author named one

### Requirement: State where each stage of a change is tracked
The workflow SHALL state, for a Pending Change and for an Applied Change, the folder that holds it, the files that record it, whether it has an implementation status, the commands that refresh the status views (the index script and the site build), and where a requirement implemented in another repository is listed.

#### Scenario: Pending Change
- **WHEN** an author reads where a change that is written but not applied is tracked
- **THEN** the workflow says that it is under `openspec/changes/`, is listed as pending on the documentation site, and has no implementation status until it is applied
