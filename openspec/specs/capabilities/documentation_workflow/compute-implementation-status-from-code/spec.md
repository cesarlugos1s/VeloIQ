---
name: compute-implementation-status-from-code
type: capability
created: '2026-12-22'
created-in-version: unreleased
last-changed: '2026-12-22'
last-changed-in-version: unreleased
origin:
  changes:
  - report-and-read-every-code-marker
  epics:
  - trust-the-implementation-status
  stories:
  - developer-writes-a-marker-where-the-requirement-is
  - developer-is-told-of-a-marker-that-cannot-be-read
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/index_code_markers_for_specifications.py::_scan_file
implementation-status: implemented
implemented-in-version: unreleased
---
# capabilities/documentation_workflow/compute-implementation-status-from-code Specification

## Purpose

Compute the implementation status of each specification element from the code markers, so that the status matches what the developer wrote in the code.

## Requirements

### Requirement: Every code marker counts or is reported
The system SHALL, for every code marker in a scanned source file, either count the code marker for the specification element and requirement it names or report why it cannot.

#### Scenario: No silent loss
- **WHEN** a source file holds a code marker
- **THEN** the code marker is in the implementation status or in the reported problems
