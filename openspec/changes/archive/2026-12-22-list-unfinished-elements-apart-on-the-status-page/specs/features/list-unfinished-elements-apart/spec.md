---
name: list-unfinished-elements-apart
type: features
capability: read-specifications-on-documentation-site
stories:
- developer-sees-the-partially-implemented-elements
data-not-applicable: pages of the generated documentation site; no stored data
---
## Purpose

Show the developer what is left to build, apart from what is built, on the implementation status page.

## ADDED Requirements

### Requirement: One table for each implementation status
The implementation status page SHALL show, under the summary, one table with its own heading for each of these, in this order: the partially implemented elements, the planned elements, the implemented elements, and the elements of pending changes. A table that would have no element SHALL NOT be shown.

#### Scenario: A partially implemented element
- **WHEN** an element is partially implemented
- **THEN** it is listed under the heading of the partially implemented elements and not among the implemented ones

#### Scenario: Nothing planned
- **WHEN** no element is planned
- **THEN** the page shows no table of planned elements

### Requirement: Name what is missing
The table of the partially implemented elements SHALL state for each element how many of its requirements, or of its features for a capability, are implemented, and SHALL name the ones that are not.

#### Scenario: A feature
- **WHEN** a feature has 4 requirements and one of them has no code marker
- **THEN** its row says that 3 of 4 requirements are implemented and names the missing requirement

#### Scenario: A capability
- **WHEN** a capability has a feature that is partially implemented
- **THEN** its row names that feature
