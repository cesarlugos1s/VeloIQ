## MODIFIED Requirements

### Requirement: One table for each implementation status
The implementation status page SHALL show, under the summary, one table with its own heading for each of these, in this order: the elements of pending changes, the partially implemented elements, the planned elements, and the implemented elements. A table that would have no element SHALL NOT be shown.

#### Scenario: A partially implemented element
- **WHEN** an element is partially implemented
- **THEN** it is listed under the heading of the partially implemented elements and not among the implemented ones

#### Scenario: Nothing planned
- **WHEN** no element is planned
- **THEN** the page shows no table of planned elements
