---
name: import-and-record-api-operations
type: features
stories:
- admin-imports-a-large-vendor-description
- admin-imports-operations-with-all-their-inputs
---
## Purpose

Record operations by importing an OpenAPI description or by hand.

## MODIFIED Requirements

### Requirement: Operation import
The system SHALL import operations from an OpenAPI description given as an address or an uploaded file, listing all its operations for the administrator to choose from, SHALL read the parameter and output schema of the operations the administrator chooses, and SHALL allow operations to be added by hand with method, path and parameter and output schema.
Data: Operation.name, Operation.method, Operation.path, Operation.parameters_schema, Operation.response_schema, Operation.source, Operation.description
Relation: Connection > connection_has_operation > Operation

#### Scenario: Operation import
- **WHEN** an OpenAPI file is imported
- **THEN** its chosen operations are recorded under the connection with their schemas

## ADDED Requirements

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
