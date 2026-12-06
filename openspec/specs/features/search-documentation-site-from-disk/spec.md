---
name: search-documentation-site-from-disk
type: feature
capability: read-specifications-on-documentation-site
data-not-applicable: layout of the generated documentation site; no stored data
created: '2026-12-05'
created-in-version: v0.9.10
last-changed: '2026-12-05'
last-changed-in-version: v0.9.10
origin:
  changes:
  - search-documentation-site-opened-from-disk
  epics:
  - find-specifications-without-web-server
  stories:
  - reader-searches-site-opened-from-disk
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_search_configuration
implementation-status: implemented
implemented-in-version: unreleased
---
# features/search-documentation-site-from-disk Specification

## Purpose

The search box works when the site is opened from disk, with no internet access.

## Requirements

### Requirement: Search from disk
The documentation site SHALL offer search both when served by a web server and when opened from its files.

#### Scenario: Opened from disk
- **WHEN** the reader types a word of a requirement in a site opened from disk
- **THEN** the pages with that word are listed

### Requirement: No network access for search
Search SHALL load nothing from the network. Every script it needs SHALL be part of the built site, with its licence.

#### Scenario: Offline
- **WHEN** the site is opened without internet access
- **THEN** search works
