---
name: list-unfinished-elements-apart
type: feature
capability: read-specifications-on-documentation-site
data-not-applicable: pages of the generated documentation site; no stored data
created: '2026-12-22'
created-in-version: unreleased
last-changed: '2026-12-22'
last-changed-in-version: unreleased
origin:
  changes:
  - list-unfinished-elements-apart-on-the-status-page
  - show-pending-elements-first-on-the-status-page
  epics:
  - see-what-is-left-to-build
  stories:
  - developer-sees-the-partially-implemented-elements
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/documentation_site_tables.py::render_status_view
  - backend/veloiq_framework/documentation_workflow/index_code_markers_for_specifications.py::_implementation_of_element
implementation-status: implemented
implemented-in-version: unreleased
---
# features/list-unfinished-elements-apart Specification

## Purpose

Show the developer what is left to build, apart from what is built, on the implementation status page.

## Requirements

### Requirement: One table for each implementation status
The implementation status page SHALL show, under the summary, one table with its own heading for each of these, in this order: the elements of pending changes, the partially implemented elements, the planned elements, and the implemented elements. A table that would have no element SHALL NOT be shown.

#### Scenario: A partially implemented element
- **WHEN** an element is partially implemented
- **THEN** it is listed under the heading of the partially implemented elements and not among the implemented ones

#### Scenario: Nothing planned
- **WHEN** no element is planned
- **THEN** the page shows no table of planned elements

### Requirement: Name what is missing
The table of the partially implemented elements SHALL state for each element how many of its requirements, or of its features for a capability, are implemented, and SHALL name the ones that are not.

#### Scenario: A feature
- **WHEN** a feature has 4 requirements and one of them has no code marker
- **THEN** its row says that 3 of 4 requirements are implemented and names the missing requirement

#### Scenario: A capability
- **WHEN** a capability has a feature that is partially implemented
- **THEN** its row names that feature
