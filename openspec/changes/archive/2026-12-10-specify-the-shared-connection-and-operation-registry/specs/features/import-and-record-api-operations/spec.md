---
name: import-and-record-api-operations
type: features
capability: shared-connection-and-operation-registry
stories:
- developer-reads-the-registry-specification-in-the-framework
---
## Purpose

Record operations by importing an OpenAPI description or by hand.

## ADDED Requirements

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
