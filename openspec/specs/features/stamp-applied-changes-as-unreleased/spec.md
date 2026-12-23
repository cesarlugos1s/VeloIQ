---
name: stamp-applied-changes-as-unreleased
type: feature
capability: trace-specification-changes-by-release
data-not-applicable: documentation tooling; no stored data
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
  - author-applies-a-change-as-unreleased
implemented-by:
  functions:
  - backend/veloiq_framework/cli/docs.py::_resolve_product_version
implementation-status: partial
requirements-implemented: 1
requirements-total: 2
requirements-missing:
- Stamp the named Product Version
---
# features/stamp-applied-changes-as-unreleased Specification

## Purpose

Applying a change stamps `unreleased` unless the author names a Product Version, so that the tool never picks a released Product Version by itself.

## Requirements

### Requirement: Stamp unreleased by default
`veloiq docs change apply` and `veloiq docs spec generate-data-model` SHALL stamp `unreleased` in the front matter and in `openspec/CHANGELOG.md` when `--product-version` is not given. They SHALL NOT read the git tags to choose the Product Version.

#### Scenario: Latest tag is already released
- **WHEN** an author applies a change without `--product-version` and the latest git tag is `v0.9.10`
- **THEN** the front matter and the changelog entry say `unreleased`

### Requirement: Stamp the named Product Version
The commands SHALL stamp the Product Version that the author names with `--product-version`.

#### Scenario: Named Product Version
- **WHEN** an author applies a change with `--product-version 1.4.0`
- **THEN** the front matter and the changelog entry say `1.4.0`
