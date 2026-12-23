---
name: shared-connection-and-operation-registry
type: capability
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
implementation-status: partial
features-implemented: 8
features-total: 9
features-missing:
- manage-connections-with-secrets-and-a-connection-test
---
# capabilities/shared_connection_registry/shared-connection-and-operation-registry Specification

## Purpose

Hold connections (endpoint, authentication, secrets) and operations (method, path, parameter and output schema) once in the VeloIQ Framework registry, shared by the hub and IQVigilant.

## Requirements

### Requirement: One registry for all usages
The system SHALL keep connections and operations in the VeloIQ Framework registry, and SHALL let the hub and IQVigilant reference them without copying.

#### Scenario: One registry for all usages
- **WHEN** a connection is used by a flow and by an agent tool
- **THEN** both reference the same record
