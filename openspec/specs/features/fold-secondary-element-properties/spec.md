---
name: fold-secondary-element-properties
type: feature
capability: read-specifications-on-documentation-site
data-not-applicable: layout of the generated documentation site; no stored data
created: '2026-12-05'
created-in-version: v0.9.10
last-changed: '2026-12-05'
last-changed-in-version: v0.9.10
origin:
  changes:
  - fold-secondary-documentation-site-properties
  epics:
  - reach-specification-text-sooner
  stories:
  - reader-starts-with-specification-text
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_folded_properties
implementation-status: implemented
implemented-in-version: unreleased
---
# features/fold-secondary-element-properties Specification

## Purpose

The properties table keeps the rows that guide reading; the other rows are folded below it.

## Requirements

### Requirement: Fold secondary properties
The properties table SHALL show implementation, capability, journeys, epic, change, technical design, prerequisites and requires. Type, creation and last change dates and versions, origins and implementing code SHALL be in a folded block below it, closed by default. The line that opens the block SHALL name the properties inside, using their names in the table. A page with nothing to fold SHALL have no block.

#### Scenario: Feature page
- **WHEN** a reader opens an implemented feature
- **THEN** the implementation and capability rows are shown and the implementing functions are folded
