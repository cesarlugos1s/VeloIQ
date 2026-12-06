---
name: count-pending-elements-on-home-page
type: feature
capability: read-specifications-on-documentation-site
data-not-applicable: pages of the generated documentation site; no stored data
created: '2026-12-05'
created-in-version: v0.9.10
last-changed: '2026-12-05'
last-changed-in-version: v0.9.10
origin:
  changes:
  - count-pending-elements-on-documentation-home-page
  epics:
  - see-what-the-specification-holds
  stories:
  - reader-sees-pending-counts
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::stage_documentation_site
implementation-status: implemented
implemented-in-version: unreleased
---
# features/count-pending-elements-on-home-page Specification

## Purpose

The home page also counts the new elements of pending changes, in their own column.

## Requirements

### Requirement: Pending count by element type
When a pending change adds elements, the home page table SHALL have a Pending column with the number of new pending elements of each type, and a row for a type that has only pending ones, with 0 applied elements. Pending elements SHALL NOT be counted as elements or in the implementation numbers. Without new pending elements the table SHALL be as before.

#### Scenario: Only pending elements
- **WHEN** a project has no applied element and a pending change that adds two business rules
- **THEN** the business rules row shows 0 elements and 2 pending
