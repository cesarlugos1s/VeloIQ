---
name: report-a-code-marker-that-cannot-be-read
type: feature
capability: compute-implementation-status-from-code
data-not-applicable: source files and specification files; no stored data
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
  - developer-is-told-of-a-marker-that-cannot-be-read
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/index_code_markers_for_specifications.py::scan_code_markers
implementation-status: implemented
implemented-in-version: unreleased
---
# features/report-a-code-marker-that-cannot-be-read Specification

## Purpose

Tell the developer about a code marker that the implementation status does not count.

## Requirements

### Requirement: Report a code marker that is attached to nothing
The system SHALL report each code marker that it cannot attach to code, with the source file, the line number and the text of the code marker, in the output of `veloiq docs spec index-code` and of `veloiq docs spec check`.

#### Scenario: Code marker at the end of a file
- **WHEN** a code marker is the last line of a source file
- **THEN** `veloiq docs spec index-code` reports the source file and the line number

#### Scenario: Check fails
- **WHEN** a source file holds a code marker that is attached to nothing
- **THEN** `veloiq docs spec check` lists it as a problem
