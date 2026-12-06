---
name: show-documentation-site-diagrams-offline
type: features
capability: read-specifications-on-documentation-site
stories:
- reader-sees-diagrams-offline
data-not-applicable: scripts of the generated documentation site; no stored data
---
## Purpose

Draw the diagrams of the documentation site without internet access.

## ADDED Requirements

### Requirement: Bundled diagram library
A built site that has a diagram SHALL include the diagram library, at a fixed version and with its licence, and SHALL load nothing from the network to draw it. A site without diagrams SHALL NOT include the library.

#### Scenario: Offline diagram
- **WHEN** a page with a diagram is opened from disk without internet access
- **THEN** the diagram is drawn

#### Scenario: Search on a page with a diagram
- **WHEN** the reader searches from that page
- **THEN** the results are listed
