---
name: Connection
type: entity-definitions
stories:
- developer-reads-the-registry-specification-in-the-framework
---
## Purpose

A saved link to one system.

## ADDED Requirements

### Requirement: Entity definition
The system SHALL keep Connection with the fields and relations defined in its definition.

#### Scenario: Entity is stored
- **WHEN** a Connection is saved
- **THEN** it has the fields and relations of its definition
