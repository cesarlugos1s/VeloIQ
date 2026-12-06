---
name: use-no-downloaded-fonts-on-documentation-site
type: feature
capability: read-specifications-on-documentation-site
data-not-applicable: documentation tooling; no stored data
created: '2026-12-05'
created-in-version: v0.9.10
last-changed: '2026-12-05'
last-changed-in-version: v0.9.10
origin:
  changes:
  - show-documentation-site-without-font-downloads
  epics:
  - document-software-without-internet
  stories:
  - reader-opens-site-offline
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_theme_configuration
implementation-status: implemented
implemented-in-version: unreleased
---
# features/use-no-downloaded-fonts-on-documentation-site Specification

## Purpose

The documentation site loads nothing from the network, including fonts.

## Requirements

### Requirement: No network request from any page
Opening a page of the documentation site, searching it and drawing its diagrams SHALL make no network request. The site SHALL use the fonts of the reader's system.

#### Scenario: Closed network
- **WHEN** a reader opens a page with no internet access
- **THEN** the page is complete and nothing is requested
