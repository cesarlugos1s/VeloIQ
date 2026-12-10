---
name: shared-connection-and-operation-registry
type: capabilities
stories:
- developer-reads-the-registry-specification-in-the-framework
---
## Purpose

Hold connections (endpoint, authentication, secrets) and operations (method, path, parameter and output schema) once in the VeloIQ Framework registry, shared by the hub and IQVigilant.

## ADDED Requirements

### Requirement: One registry for all usages
The system SHALL keep connections and operations in the VeloIQ Framework registry, and SHALL let the hub and IQVigilant reference them without copying.

#### Scenario: One registry for all usages
- **WHEN** a connection is used by a flow and by an agent tool
- **THEN** both reference the same record
