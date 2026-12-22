---
name: compute-implementation-status-from-code
type: capabilities
stories:
- developer-writes-a-marker-where-the-requirement-is
- developer-is-told-of-a-marker-that-cannot-be-read
---
## Purpose

Compute the implementation status of each specification element from the code markers, so that the status matches what the developer wrote in the code.

## ADDED Requirements

### Requirement: Every code marker counts or is reported
The system SHALL, for every code marker in a scanned source file, either count the code marker for the specification element and requirement it names or report why it cannot.

#### Scenario: No silent loss
- **WHEN** a source file holds a code marker
- **THEN** the code marker is in the implementation status or in the reported problems
