---
name: show-element-title-above-properties-table
type: features
capability: read-specifications-on-documentation-site
stories:
- reader-finds-title-at-top-of-page
data-not-applicable: layout of the generated documentation site; no stored data
---
## Purpose

Show the title of a specification element above its properties table.

## ADDED Requirements

### Requirement: Title above the properties table
Each page of a specification element, of every element type, SHALL show the title of the element's specification once, above the properties table and below the name bar. The wording of the title SHALL NOT change. A specification that has no title SHALL have the element name as the title of its page.

#### Scenario: Feature page
- **WHEN** a reader opens the page of a feature
- **THEN** the title is above the properties table and is not repeated below it
