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
  - complete-the-openapi-operation-import
  epics:
  - specify-the-registry-where-it-is-built
  - import-vendor-api-descriptions-reliably
  stories:
  - developer-reads-the-registry-specification-in-the-framework
  - admin-imports-a-large-vendor-description
  - admin-imports-operations-with-all-their-inputs
implemented-by:
  functions:
  - backend/veloiq_framework/shared_connection_registry/connection_registry_router.py::describe_openapi_operations
  - backend/veloiq_framework/shared_connection_registry/connection_registry_store.py::add_operation
  - backend/veloiq_framework/shared_connection_registry/openapi_connection_suggestions.py::suggest_connection_settings
  - backend/veloiq_framework/shared_connection_registry/openapi_operation_import.py::_described_parameter
  - backend/veloiq_framework/shared_connection_registry/openapi_operation_import.py::_request_body
  - backend/veloiq_framework/shared_connection_registry/openapi_operation_import.py::list_operations_of_description
  - backend/veloiq_framework/shared_connection_registry/openapi_operation_import.py::preview_openapi_content
  classes:
  - backend/veloiq_framework/shared_connection_registry/openapi_description_reading.py::_DescriptionYamlLoader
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
The system SHALL import operations from an OpenAPI description given as an address or an uploaded file, listing all its operations for the administrator to choose from, SHALL read the parameter and output schema of the operations the administrator chooses, and SHALL allow operations to be added by hand with method, path and parameter and output schema.
Data: Operation.name, Operation.method, Operation.path, Operation.parameters_schema, Operation.response_schema, Operation.source, Operation.description
Relation: Connection > connection_has_operation > Operation

#### Scenario: Operation import
- **WHEN** an OpenAPI file is imported
- **THEN** its chosen operations are recorded under the connection with their schemas

### Requirement: Fallback to URL discovery
The system SHALL treat an address that is not an OpenAPI description as the URL of a single endpoint and discover the operation from it.
Data: Operation.source

#### Scenario: Fallback
- **WHEN** an administrator gives an address that is not an OpenAPI description
- **THEN** the operation is discovered from that URL and shown for review

### Requirement: Every request body is recorded
The system SHALL record the request body of an imported operation however the description declares it: an OpenAPI 3 request body of any content type, and a Swagger 2 body or form parameter. It SHALL record the content type with the body, preferring JSON when several are declared.
Data: Operation.parameters_schema

#### Scenario: Swagger 2 body
- **WHEN** an operation of a Swagger 2 description declares a body parameter
- **THEN** the recorded operation has that body

#### Scenario: Form-encoded body
- **WHEN** an operation declares only a form-encoded body
- **THEN** the recorded operation has the body and says it is form-encoded

### Requirement: Allowed values and full descriptions are kept
The system SHALL record the allowed values a description gives for a parameter, and SHALL take the description of an operation from its full description, using its summary only when there is none.
Data: Operation.parameters_schema, Operation.description

#### Scenario: Parameter with allowed values
- **WHEN** a query parameter allows only open and closed
- **THEN** the recorded parameter lists those two values

### Requirement: Read what vendors publish
The system SHALL read a YAML description that holds dates or a lone equals sign as ordinary text, and SHALL NOT fail the whole description because one operation cannot be read.
Data: Operation.name

#### Scenario: Date in an example
- **WHEN** a YAML description has an unquoted date in an example
- **THEN** its operations are listed

### Requirement: Say what was left out
The system SHALL show the administrator, with the list of operations, each thing that was left out or shortened and why, including an operation that could not be read, a schema that was cut short and a reference to another file, and SHALL say why when no operation was found.
Data: Operation.name

#### Scenario: Reference to another file
- **WHEN** a path of a description refers to another file
- **THEN** the preview says that path was not read

### Requirement: Suggest the server address and the authentication
The system SHALL show the server address and the authentication choices a description declares as suggestions for the connection, SHALL name a declared authentication the registry does not support, and SHALL NOT change a connection without the administrator's confirmation.
Data: RestConnectionSettings.base_url, RestConnectionSettings.authentication

#### Scenario: Unsupported authentication
- **WHEN** a description declares only OAuth with a user's consent
- **THEN** the preview says the registry does not support it
