---
name: navigate-documentation-site-pages
type: features
capability: read-specifications-on-documentation-site
stories:
- reader-returns-to-top-and-moves-between-pages
data-not-applicable: layout of the generated documentation site; no stored data
---
## Purpose

A back to top button and links to the previous and next page.

## ADDED Requirements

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
