---
name: fold-secondary-element-properties
type: features
capability: read-specifications-on-documentation-site
stories:
- reader-starts-with-specification-text
data-not-applicable: layout of the generated documentation site; no stored data
---
## Purpose

The properties table keeps the rows that guide reading; the other rows are folded below it.

## ADDED Requirements

### Requirement: Fold secondary properties
The properties table SHALL show implementation, capability, journeys, epic, change, technical design, prerequisites and requires. Type, creation and last change dates and versions, origins and implementing code SHALL be in a folded block below it, closed by default. The line that opens the block SHALL name the properties inside, using their names in the table. A page with nothing to fold SHALL have no block.

#### Scenario: Feature page
- **WHEN** a reader opens an implemented feature
- **THEN** the implementation and capability rows are shown and the implementing functions are folded
