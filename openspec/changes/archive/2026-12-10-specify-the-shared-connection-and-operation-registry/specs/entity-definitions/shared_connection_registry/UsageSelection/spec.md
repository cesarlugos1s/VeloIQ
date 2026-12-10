---
name: UsageSelection
type: entity-definitions
stories:
- developer-reads-the-registry-specification-in-the-framework
---
## Purpose

Whether a shared item is enabled for a usage.

## ADDED Requirements

### Requirement: Entity definition
The system SHALL keep UsageSelection with the fields and relations defined in its definition.

#### Scenario: Entity is stored
- **WHEN** a UsageSelection is saved
- **THEN** it has the fields and relations of its definition
