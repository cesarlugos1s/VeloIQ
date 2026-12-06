---
name: format-pending-change-notice
type: feature
capability: read-specifications-on-documentation-site
data-not-applicable: pages of the generated documentation site; no stored data
created: '2026-12-05'
created-in-version: v0.9.10
last-changed: '2026-12-05'
last-changed-in-version: v0.9.10
origin:
  changes:
  - format-documentation-site-pending-notice
  epics:
  - recognize-pending-specifications
  stories:
  - reader-sees-pending-notice
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::stage_documentation_site
implementation-status: implemented
implemented-in-version: unreleased
---
# features/format-pending-change-notice Specification

## Purpose

The pending notice is shown as a warning box.

## Requirements

### Requirement: Pending notice as a warning
The pages of a pending change that carry the pending notice SHALL show it as a warning box.

#### Scenario: Proposal
- **WHEN** a reader opens the proposal of a pending change
- **THEN** a warning box says the change is not applied
