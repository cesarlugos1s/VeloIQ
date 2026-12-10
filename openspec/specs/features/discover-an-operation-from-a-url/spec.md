---
name: discover-an-operation-from-a-url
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
  - backend/veloiq_framework/shared_connection_registry/connection_registry_router.py::discover_operation
  - backend/veloiq_framework/shared_connection_registry/operation_discovery_from_url.py::analyse_url
  - backend/veloiq_framework/shared_connection_registry/operation_discovery_from_url.py::discover_operation_from_url
implementation-status: implemented
implemented-in-version: unreleased
requirements-marked-by-hand: 2
marked-by-hand-in: []
---
# features/discover-an-operation-from-a-url Specification

## Purpose

Let an administrator give the URL of an API and have the registry work out the operation: its method, parameters and output. Both IQVigilant and the hub use it.

## Requirements

### Requirement: Discovery from a URL
The system SHALL take a URL and an optional HTTP method and SHALL work out the path, the parameters and the output of the operation, trying four strategies in order.
Data: Operation.method, Operation.path, Operation.parameters_schema, Operation.response_schema, Operation.source
Relation: Connection > connection_has_operation > Operation

#### Scenario: Order of the strategies
- **WHEN** an administrator discovers a URL
- **THEN** the system tries analysis of the URL to turn path and query values into parameters, then an OpenAPI or Swagger description at the base address, then an `OPTIONS` request, then the real request with the structure of its response

#### Scenario: URL with an identifier
- **WHEN** an administrator gives a URL whose path holds a numeric identifier
- **THEN** the operation proposed has that identifier as a path parameter

#### Scenario: Description found
- **WHEN** an OpenAPI description exists at the base address
- **THEN** the parameters and output come from it before the real request is tried

### Requirement: Review before saving
The system SHALL show the discovered operation for the administrator to change before it is recorded, and SHALL record it with the source url_discovery.
Data: Operation.name, Operation.source

#### Scenario: Saving a discovered operation
- **WHEN** an administrator confirms a discovered operation
- **THEN** it is recorded under the connection with the source url_discovery

### Requirement: Unreachable URL
The system SHALL show a message when the URL cannot be reached, and SHALL let the administrator enter the operation by hand.

#### Scenario: Address without internet access
- **WHEN** the URL cannot be reached
- **THEN** the message says the feature needs access to that address and manual entry is offered

### Requirement: Fields filled automatically
The system SHALL fill the method, the path, the input parameters, the description and the output of a discovered or imported operation, as far as the address or the description gives them, and SHALL leave each field changeable before the operation is recorded.
Data: Operation.method, Operation.path, Operation.parameters_schema, Operation.response_schema, Operation.description

#### Scenario: Fields come filled
- **WHEN** an administrator discovers an operation from a URL or picks one from an OpenAPI description
- **THEN** its method, path, parameters, description and output are already filled in for review

### Requirement: Identifiers are recognised by their shape
The system SHALL treat a segment of the path of a URL as an identifier, and turn it into a path parameter, only when it is a number, a UUID, a date or text that contains a digit, SHALL treat a version segment such as v1 as part of the path, SHALL keep every other segment as part of the path, and SHALL use no list of words to decide.
Data: Operation.path, Operation.parameters_schema

#### Scenario: Resource names stay in the path
- **WHEN** an administrator discovers the URL https://example.org/invoices/2024/lines
- **THEN** the path is /invoices/{id}/lines and only the number is a parameter

#### Scenario: Version segment
- **WHEN** the URL path starts with v1
- **THEN** v1 stays in the path

#### Scenario: Identifier made only of letters
- **WHEN** a URL has an identifier made only of letters, such as /vendors/Bonafont
- **THEN** it stays in the path, and the administrator can change it into a parameter in the review

### Requirement: Query values become parameters
The system SHALL turn each query value of the URL into a query parameter with its name, a type from its value and the value as its default.
Data: Operation.parameters_schema

#### Scenario: Query parameters
- **WHEN** an administrator discovers a URL with ?page=2&q=abc
- **THEN** the operation has the query parameters page, of type integer, and q, of type string
