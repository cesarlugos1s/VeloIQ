---
name: use-no-downloaded-fonts-on-documentation-site
type: features
capability: read-specifications-on-documentation-site
stories:
- reader-opens-site-offline
data-not-applicable: documentation tooling; no stored data
---
## Purpose

The documentation site loads nothing from the network, including fonts.

## ADDED Requirements

### Requirement: No network request from any page
Opening a page of the documentation site, searching it and drawing its diagrams SHALL make no network request. The site SHALL use the fonts of the reader's system.

#### Scenario: Closed network
- **WHEN** a reader opens a page with no internet access
- **THEN** the page is complete and nothing is requested
