---
name: openapi-import-stays-within-bounded-memory
type: non-functional-requirement
created: '2026-12-10'
created-in-version: v0.9.10
last-changed: '2026-12-10'
last-changed-in-version: v0.9.10
origin:
  changes:
  - complete-the-openapi-operation-import
  epics:
  - import-vendor-api-descriptions-reliably
  stories:
  - admin-imports-a-large-vendor-description
implemented-by:
  functions:
  - backend/veloiq_framework/shared_connection_registry/openapi_description_reading.py::_refuse_if_too_large
  - backend/veloiq_framework/shared_connection_registry/openapi_operation_import.py::preview_openapi_content
  - backend/veloiq_framework/shared_connection_registry/openapi_schema_expansion.py::expand_schema_within_budget
implementation-status: implemented
implemented-in-version: unreleased
---
# non-functional-requirements/shared_connection_registry/openapi-import-stays-within-bounded-memory Specification

## Purpose

Keep one import from taking the application down.

## Requirements

### Requirement: Bounded schemas
The system SHALL keep each stored parameter schema and output schema of an imported operation within 100,000 characters, and SHALL replace what would exceed it with the name of the referred schema.

#### Scenario: Deeply referring schema
- **WHEN** an operation's schema refers to schemas that refer to many others
- **THEN** the stored schema stays within the limit and names what was not expanded

### Requirement: Bounded preview
The system SHALL list the operations of a description of up to 50 MB using at most 2 GB of additional memory and 120 seconds, and SHALL refuse a description over 100 MB with a message that says so.

#### Scenario: Very large description
- **WHEN** an administrator previews a 45 MB description
- **THEN** its operations are listed within those limits

#### Scenario: Too large
- **WHEN** an administrator supplies a description over 100 MB
- **THEN** it is refused with the reason
