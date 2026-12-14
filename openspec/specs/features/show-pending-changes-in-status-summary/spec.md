---
name: show-pending-changes-in-status-summary
type: feature
capability: trace-specification-changes-by-release
data-not-applicable: documentation site; no stored data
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
  - reader-sees-pending-changes-in-the-status-summary
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_story_names_listing_element
  - backend/veloiq_framework/documentation_workflow/documentation_site_tables.py::render_status_view
implementation-status: implemented
implemented-in-version: unreleased
---
# features/show-pending-changes-in-status-summary Specification

## Purpose

The status summary of the documentation site counts the elements of Pending Changes and the pending table shows their epics, so that a change that is written but not applied is visibly pending.

## Requirements

### Requirement: Count pending elements in the status summary
The summary at the top of the page implementation-status-by-epic SHALL list the number of pending elements next to the Implemented, Partial and Planned counts, and SHALL NOT say that no element has a status when only pending elements exist.

#### Scenario: Only a Pending Change exists
- **WHEN** a repository has a Pending Change and no Applied Change
- **THEN** the summary shows the count of pending elements and the page does not say that no element has a status

### Requirement: Show the epics of every pending element
The pending table SHALL show, in the Epic cell of a pending capability or entity definition, the epics of the stories whose list of specification elements names it, when the element has no `stories` front matter.

#### Scenario: Pending capability
- **WHEN** a Pending Change adds a capability
- **THEN** the Epic cell of its row names the epics of the stories of that change
