---
name: test-an-operation-from-the-registry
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
  - backend/veloiq_framework/shared_connection_registry/connection_registry_router.py::record_response_schema
  - backend/veloiq_framework/shared_connection_registry/connection_registry_router.py::test_operation
  - backend/veloiq_framework/shared_connection_registry/operation_test_call.py::run_operation_test
implementation-status: implemented
implemented-in-version: unreleased
requirements-marked-by-hand: 1
marked-by-hand-in: []
---
# features/test-an-operation-from-the-registry Specification

## Purpose

Let an administrator run an operation from the registry with sample parameter values and see the response. Both IQVigilant and the hub use it.

## Requirements

### Requirement: Operation test
The system SHALL let an administrator run an operation with the connection's authentication and sample values for its parameters, and SHALL show the status and the response.
Data: Operation.method, Operation.path, Operation.parameters_schema, Operation.response_schema
Relation: Connection > connection_has_operation > Operation

#### Scenario: Testing a read operation
- **WHEN** an administrator runs a GET operation with sample values
- **THEN** the status and the response are shown

### Requirement: Confirmation for write operations
The system SHALL ask the administrator to confirm before sending a test with the method POST, PUT, PATCH or DELETE, and SHALL show after it that data may have been created, replaced, updated or removed.
Data: Operation.method

#### Scenario: Testing a write operation
- **WHEN** an administrator tests a POST operation
- **THEN** a confirmation is asked first and the result says that data may have been created

### Requirement: Learn the output from a test
The system SHALL offer to record the response structure of a test as the output schema of the operation.
Data: Operation.response_schema

#### Scenario: Recording the output
- **WHEN** an administrator accepts the offer after a successful test
- **THEN** the response schema of the operation is updated

### Requirement: The same test in both products
The system SHALL offer the operation test through the shared components, so IQVigilant and the Integration Hub show the same inputs, the same confirmation for write methods and the same result.
Data: Operation.method

#### Scenario: Test in IQVigilant
- **WHEN** an administrator tests an operation from IQVigilant's API tools
- **THEN** the same test panel as in the Integration Hub is used
