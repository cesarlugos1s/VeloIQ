---
name: search-documentation-site-from-disk
type: features
capability: read-specifications-on-documentation-site
stories:
- reader-searches-site-opened-from-disk
data-not-applicable: layout of the generated documentation site; no stored data
---
## Purpose

The search box works when the site is opened from disk, with no internet access.

## ADDED Requirements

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
