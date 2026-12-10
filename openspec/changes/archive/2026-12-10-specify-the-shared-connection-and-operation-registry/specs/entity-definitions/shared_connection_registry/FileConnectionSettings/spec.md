---
name: FileConnectionSettings
type: entity-definitions
stories:
- developer-reads-the-registry-specification-in-the-framework
---
## Purpose

Settings of a file or SFTP folder connection.

## ADDED Requirements

### Requirement: Entity definition
The system SHALL keep FileConnectionSettings with the fields and relations defined in its definition.

#### Scenario: Entity is stored
- **WHEN** a FileConnectionSettings is saved
- **THEN** it has the fields and relations of its definition
