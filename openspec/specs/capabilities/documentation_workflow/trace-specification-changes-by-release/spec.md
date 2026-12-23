---
name: trace-specification-changes-by-release
type: capability
created: '2026-12-13'
created-in-version: unreleased
last-changed: '2026-12-13'
last-changed-in-version: unreleased
origin:
  changes:
  - trace-specification-changes-from-proposal-to-release
  epics: []
  stories: []
implementation-status: partial
features-implemented: 1
features-total: 4
features-missing:
- document-where-each-change-is-tracked
- ship-specification-workflow-with-new-applications
- stamp-applied-changes-as-unreleased
---
# capabilities/documentation_workflow/trace-specification-changes-by-release Specification

## Purpose

Every specification change of the VeloIQ framework, an extension package or a host application is traceable from its proposal, through its application, to the Product Version that releases it.

## Requirements

### Requirement: Trace every change by Product Version
Each specification change SHALL be recorded as a Pending Change until it is applied, SHALL then be recorded under `unreleased` until the product is tagged, and SHALL never be recorded under a Product Version that was released before the change was applied.

#### Scenario: A change is proposed and applied after a release
- **WHEN** an author applies a change after the latest git tag
- **THEN** the change is recorded under `unreleased`, not under that git tag
