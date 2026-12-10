---
name: WebhookEndpointSettings
type: entity-definitions
stories:
- developer-reads-the-registry-specification-in-the-framework
---
## Purpose

Settings of an incoming or outgoing webhook.

## ADDED Requirements

### Requirement: Entity definition
The system SHALL keep WebhookEndpointSettings with the fields and relations defined in its definition.

#### Scenario: Entity is stored
- **WHEN** a WebhookEndpointSettings is saved
- **THEN** it has the fields and relations of its definition
