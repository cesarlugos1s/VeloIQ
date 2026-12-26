---
name: PersonalizationRevision
type: entity-definitions
stories:
- administrator-restores-a-personalization
---
## Purpose

One state of a Personalization Element, kept so that it can be compared and restored.

## ADDED Requirements

### Requirement: Entity definition
The system SHALL keep PersonalizationRevision with the fields and relations defined in definition.md.

#### Scenario: Entity is stored
- **WHEN** a PersonalizationRevision is saved
- **THEN** it has the fields and relations of its definition
