---
name: navigate-documentation-site-pages
type: feature
capability: read-specifications-on-documentation-site
data-not-applicable: layout of the generated documentation site; no stored data
created: '2026-12-05'
created-in-version: v0.9.10
last-changed: '2026-12-05'
last-changed-in-version: v0.9.10
origin:
  changes:
  - add-documentation-site-page-navigation-controls
  epics:
  - move-through-long-specifications
  stories:
  - reader-returns-to-top-and-moves-between-pages
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_theme_configuration
implementation-status: implemented
implemented-in-version: unreleased
---
# features/navigate-documentation-site-pages Specification

## Purpose

A back to top button and links to the previous and next page.

## Requirements

### Requirement: Back to top
A page SHALL offer a button that returns to its top when the reader scrolls back up.

#### Scenario: Long page
- **WHEN** the reader scrolls down and then up
- **THEN** the button is shown

### Requirement: Previous and next page
Each page SHALL end with links to the previous and next page in menu order, where there is one.

#### Scenario: Middle page
- **WHEN** the reader reaches the end of a page
- **THEN** both links are shown
