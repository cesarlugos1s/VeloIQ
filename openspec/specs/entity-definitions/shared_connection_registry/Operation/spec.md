---
name: Operation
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
# entity-definitions/shared_connection_registry/Operation Specification

## Purpose

One call that can be made on a connection.

## Requirements

### Requirement: Entity definition
The system SHALL keep Operation with the fields and relations defined in definition.md, with the source also allowing operations recorded by discovery from a URL.

#### Scenario: Operation discovered from a URL
- **WHEN** an operation is discovered from a URL and saved
- **THEN** its source is url_discovery

#### Scenario: Entity is stored
- **WHEN** a Operation is saved
- **THEN** it has the fields and relations of its definition
