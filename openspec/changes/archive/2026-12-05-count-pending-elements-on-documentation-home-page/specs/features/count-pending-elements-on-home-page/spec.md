---
name: count-pending-elements-on-home-page
type: features
capability: read-specifications-on-documentation-site
stories:
- reader-sees-pending-counts
data-not-applicable: pages of the generated documentation site; no stored data
---
## Purpose

The home page also counts the new elements of pending changes, in their own column.

## ADDED Requirements

### Requirement: Pending count by element type
When a pending change adds elements, the home page table SHALL have a Pending column with the number of new pending elements of each type, and a row for a type that has only pending ones, with 0 applied elements. Pending elements SHALL NOT be counted as elements or in the implementation numbers. Without new pending elements the table SHALL be as before.

#### Scenario: Only pending elements
- **WHEN** a project has no applied element and a pending change that adds two business rules
- **THEN** the business rules row shows 0 elements and 2 pending
