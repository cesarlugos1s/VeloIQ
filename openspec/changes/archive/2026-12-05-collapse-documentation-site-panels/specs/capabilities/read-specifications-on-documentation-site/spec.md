---
name: read-specifications-on-documentation-site
type: capabilities
stories:
- reader-collapses-side-panels
---
## Purpose

Let people read the specifications comfortably on the generated documentation site.

## ADDED Requirements

### Requirement: Reader controls the reading width
The documentation site SHALL let a reader give the specification text the room taken by the side panels, and take it back.

#### Scenario: Reading a wide table
- **WHEN** a reader hides the side panels of a page with a wide table
- **THEN** the table is shown with more width
