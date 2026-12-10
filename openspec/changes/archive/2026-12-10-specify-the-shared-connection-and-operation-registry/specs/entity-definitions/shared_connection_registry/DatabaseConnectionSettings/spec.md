---
name: DatabaseConnectionSettings
type: entity-definitions
stories:
- developer-reads-the-registry-specification-in-the-framework
---
## Purpose

Settings of a database connection.

## ADDED Requirements

### Requirement: Entity definition
The system SHALL keep DatabaseConnectionSettings with the fields and relations defined in its definition.

#### Scenario: Entity is stored
- **WHEN** a DatabaseConnectionSettings is saved
- **THEN** it has the fields and relations of its definition
