---
name: ConnectionSecret
type: entity-definition
created: '2026-12-10'
created-in-version: v0.9.10
last-changed: '2026-12-10'
last-changed-in-version: v0.9.10
origin:
  changes:
  - specify-the-shared-connection-and-operation-registry
  epics:
  - specify-the-registry-where-it-is-built
  stories:
  - developer-reads-the-registry-specification-in-the-framework
implementation-status: implemented
implemented-in-version: unreleased
requirements-marked-by-hand: 1
marked-by-hand-in: []
---
# entity-definitions/shared_connection_registry/ConnectionSecret Specification

## Purpose

A credential of a connection, stored encrypted and shown masked.

## Requirements

### Requirement: Entity definition
The system SHALL keep ConnectionSecret with the fields and relations defined in its definition.

#### Scenario: Entity is stored
- **WHEN** a ConnectionSecret is saved
- **THEN** it has the fields and relations of its definition
