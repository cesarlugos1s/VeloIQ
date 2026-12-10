---
name: Operation
type: entity-definitions
stories:
- developer-reads-the-registry-specification-in-the-framework
---
## Purpose

One call that can be made on a connection.

## ADDED Requirements

### Requirement: Entity definition
The system SHALL keep Operation with the fields and relations defined in definition.md, with the source also allowing operations recorded by discovery from a URL.

#### Scenario: Operation discovered from a URL
- **WHEN** an operation is discovered from a URL and saved
- **THEN** its source is url_discovery

#### Scenario: Entity is stored
- **WHEN** a Operation is saved
- **THEN** it has the fields and relations of its definition
