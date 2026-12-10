---
name: RestConnectionSettings
type: entity-definitions
stories:
- developer-reads-the-registry-specification-in-the-framework
---
## Purpose

Settings of a REST API connection.

## ADDED Requirements

### Requirement: Entity definition
The system SHALL keep RestConnectionSettings with the fields and relations defined in its definition.

#### Scenario: Entity is stored
- **WHEN** a RestConnectionSettings is saved
- **THEN** it has the fields and relations of its definition
