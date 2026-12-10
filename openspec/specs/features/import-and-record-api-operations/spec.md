---
name: import-and-record-api-operations
type: feature
capability: shared-connection-and-operation-registry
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
implemented-by:
  functions:
  - backend/veloiq_framework/shared_connection_registry/connection_registry_store.py::add_operation
  - backend/veloiq_framework/shared_connection_registry/openapi_operation_import.py::list_operations_of_description
implementation-status: implemented
implemented-in-version: unreleased
requirements-marked-by-hand: 1
marked-by-hand-in: []
---
# features/import-and-record-api-operations Specification

## Purpose

Record operations by importing an OpenAPI description or by hand.

## Requirements

### Requirement: Operation import
The system SHALL import operations from an OpenAPI description given as an address or an uploaded file, listing all its operations for the administrator to choose from, and SHALL allow operations to be added by hand with method, path and parameter and output schema.
Data: Operation.name, Operation.method, Operation.path, Operation.parameters_schema, Operation.response_schema, Operation.source, Operation.description
Relation: Connection > connection_has_operation > Operation

#### Scenario: Operation import
- **WHEN** an OpenAPI file is imported
- **THEN** its operations are recorded under the connection

### Requirement: Fallback to URL discovery
The system SHALL treat an address that is not an OpenAPI description as the URL of a single endpoint and discover the operation from it.
Data: Operation.source

#### Scenario: Fallback
- **WHEN** an administrator gives an address that is not an OpenAPI description
- **THEN** the operation is discovered from that URL and shown for review
