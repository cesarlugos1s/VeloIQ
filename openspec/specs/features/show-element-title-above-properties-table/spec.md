---
name: show-element-title-above-properties-table
type: feature
capability: read-specifications-on-documentation-site
data-not-applicable: layout of the generated documentation site; no stored data
created: '2026-12-05'
created-in-version: v0.9.10
last-changed: '2026-12-05'
last-changed-in-version: v0.9.10
origin:
  changes:
  - show-documentation-site-titles-above-properties
  epics:
  - read-pages-with-one-layout
  stories:
  - reader-finds-title-at-top-of-page
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_split_leading_title
implementation-status: implemented
implemented-in-version: unreleased
---
# features/show-element-title-above-properties-table Specification

## Purpose

Show the title of a specification element above its properties table.

## Requirements

### Requirement: Title above the properties table
Each page of a specification element, of every element type, SHALL show the title of the element's specification once, above the properties table and below the name bar. The wording of the title SHALL NOT change. A specification that has no title SHALL have the element name as the title of its page.

#### Scenario: Feature page
- **WHEN** a reader opens the page of a feature
- **THEN** the title is above the properties table and is not repeated below it
