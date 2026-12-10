---
name: import-api-operations-through-a-guided-wizard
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
  - backend/veloiq_framework/shared_connection_registry/connection_registry_router.py::preview_openapi_description
  - backend/veloiq_framework/shared_connection_registry/connection_registry_router.py::preview_operation_import
implementation-status: implemented
implemented-in-version: unreleased
requirements-marked-by-hand: 2
marked-by-hand-in: []
---
# features/import-api-operations-through-a-guided-wizard Specification

## Purpose

Guide an administrator through importing operations from an OpenAPI description into the registry.

## Requirements

### Requirement: Import wizard
The system SHALL guide the administrator through choosing a connection, supplying an OpenAPI file, an OpenAPI address or the URL of a single endpoint, reviewing the operations found, choosing which to import and confirming, and SHALL record the chosen operations under the connection. After recording, the wizard SHALL offer to test an operation.
Data: Operation.name, Operation.method, Operation.path, Operation.source
Relation: Connection > connection_has_operation > Operation

#### Scenario: Choosing operations
- **WHEN** an administrator supplies an OpenAPI file with twenty operations and chooses five
- **THEN** the five are recorded under the connection and the others are not

#### Scenario: Single endpoint URL
- **WHEN** an administrator supplies the URL of one endpoint
- **THEN** the wizard shows the discovered operation for review before recording it

### Requirement: Unreachable address
The system SHALL show a message when an OpenAPI address cannot be reached, and SHALL still allow a file to be supplied instead.

#### Scenario: Address without internet access
- **WHEN** the address cannot be reached
- **THEN** the wizard says the feature needs access to that address and offers the file upload

### Requirement: One shared operation interface
The system SHALL provide the import wizard, the review of what is found and the test of an operation as reusable components of the VeloIQ Framework UI package, taken from the screens IQVigilant has today for the same actions and keeping their behaviour, and SHALL use the same components in the Integration Hub and in IQVigilant, so an administrator has the same steps and the same automatically filled fields in either.
Data: Operation.name, Operation.method, Operation.path, Operation.parameters_schema, Operation.response_schema, Operation.description

#### Scenario: Same steps in both products
- **WHEN** an administrator adds API operations in IQVigilant or in the Integration Hub
- **THEN** the steps, the fields filled automatically and the buttons are the same in both

#### Scenario: Behaviour kept
- **WHEN** an administrator imports from an OpenAPI description, discovers from a URL or tests an API after the move
- **THEN** it behaves as it does in IQVigilant today, including the confirmation before a write call

### Requirement: Operations are managed on the connection's page
The system SHALL let an administrator, on the page of a connection, add an operation by hand, import operations from an OpenAPI description, discover an operation from a URL and review it before it is recorded, test an operation, change it and delete it, using the shared operation interface.
Data: Operation.name, Operation.method, Operation.path, Operation.source

#### Scenario: Import from the page
- **WHEN** an administrator imports operations from an OpenAPI description on a connection's page
- **THEN** the chosen operations are recorded under that connection with the source openapi_import

#### Scenario: Discovered operation
- **WHEN** an administrator discovers an operation from a URL
- **THEN** it is shown for review, and recording it gives it the source url_discovery
