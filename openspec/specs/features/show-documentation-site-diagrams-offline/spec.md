---
name: show-documentation-site-diagrams-offline
type: feature
capability: read-specifications-on-documentation-site
data-not-applicable: scripts of the generated documentation site; no stored data
created: '2026-12-05'
created-in-version: v0.9.10
last-changed: '2026-12-05'
last-changed-in-version: v0.9.10
origin:
  changes:
  - bundle-documentation-site-diagram-library
  epics:
  - read-diagrams-without-internet
  stories:
  - reader-sees-diagrams-offline
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_diagram_script_line
implementation-status: implemented
implemented-in-version: unreleased
---
# features/show-documentation-site-diagrams-offline Specification

## Purpose

Draw the diagrams of the documentation site without internet access.

## Requirements

### Requirement: Bundled diagram library
A built site that has a diagram SHALL include the diagram library, at a fixed version and with its licence, and SHALL load nothing from the network to draw it. A site without diagrams SHALL NOT include the library.

#### Scenario: Offline diagram
- **WHEN** a page with a diagram is opened from disk without internet access
- **THEN** the diagram is drawn

#### Scenario: Search on a page with a diagram
- **WHEN** the reader searches from that page
- **THEN** the results are listed
