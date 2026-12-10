---
name: ConnectionSecret
type: entity-definitions
stories:
- developer-reads-the-registry-specification-in-the-framework
---
## Purpose

A credential of a connection, stored encrypted and shown masked.

## ADDED Requirements

### Requirement: Entity definition
The system SHALL keep ConnectionSecret with the fields and relations defined in its definition.

#### Scenario: Entity is stored
- **WHEN** a ConnectionSecret is saved
- **THEN** it has the fields and relations of its definition
