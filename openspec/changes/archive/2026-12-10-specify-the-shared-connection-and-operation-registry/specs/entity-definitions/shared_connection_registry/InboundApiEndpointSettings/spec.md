---
name: InboundApiEndpointSettings
type: entity-definitions
stories:
- developer-reads-the-registry-specification-in-the-framework
---
## Purpose

Settings of an incoming API endpoint.

## ADDED Requirements

### Requirement: Entity definition
The system SHALL keep InboundApiEndpointSettings with the fields and relations defined in its definition.

#### Scenario: Entity is stored
- **WHEN** a InboundApiEndpointSettings is saved
- **THEN** it has the fields and relations of its definition
