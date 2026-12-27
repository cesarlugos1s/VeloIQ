---
name: manage-connections-with-secrets-and-a-connection-test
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
  - backend/veloiq_framework/shared_connection_registry/connection_registry_router.py::test_connection
  - backend/veloiq_framework/shared_connection_registry/connection_registry_store.py::connection_to_dict
  - backend/veloiq_framework/shared_connection_registry/connection_registry_store.py::create_connection
  - backend/veloiq_framework/shared_connection_registry/connection_registry_store.py::set_connection_secret
  - backend/veloiq_framework/shared_connection_registry/connection_secret_encryption.py::decrypt_secret
  - backend/veloiq_framework/shared_connection_registry/connection_secret_encryption.py::encrypt_secret
  - backend/veloiq_framework/shared_connection_registry/connection_test_call.py::test_rest_connection
  - backend/veloiq_framework/shared_connection_registry/database_connection_access.py::test_database_connection
  - backend/veloiq_framework/shared_connection_registry/registry_extension_endpoint_types.py::register_extension_endpoint_type
  - backend/veloiq_framework/shared_connection_registry/registry_item_in_use_checks.py::ensure_item_is_not_in_use
implementation-status: implemented
implemented-in-version: unreleased
requirements-marked-by-hand: 3
marked-by-hand-in: []
---
# features/manage-connections-with-secrets-and-a-connection-test Specification

## Purpose

Create, edit and test connections with their credentials.

## Requirements

### Requirement: Secrets handling
The system SHALL store credentials as secrets, SHALL show them masked, and SHALL never return them in API responses.
Data: ConnectionSecret.key, ConnectionSecret.value
Relation: Connection > connection_has_connection_secret > ConnectionSecret

#### Scenario: Secrets handling
- **WHEN** an administrator views a connection
- **THEN** the credentials are masked

### Requirement: Connection settings
The system SHALL keep for each connection its name, its endpoint type, the settings of that type, its secrets, and whether it is enabled.
Data: Connection.name, Connection.endpoint_type, Connection.is_enabled

#### Scenario: Connection settings
- **WHEN** an administrator saves a connection
- **THEN** it is stored with those five parts and its name is unique

### Requirement: Connection test
The system SHALL let an administrator test a connection and show the result.

#### Scenario: Connection test
- **WHEN** an administrator runs the test
- **THEN** it shows success or the reason for failure

### Requirement: One registry page in the configuration menu
The system SHALL offer Connections and Operations in the configuration menu of the VeloIQ Framework for every product that uses the registry and for administrators only, SHALL show each as the standard list with the selected record's panel and record page, and SHALL show the operations, secrets and usage of a connection as tabs of its record page.
Data: Connection.name, Connection.endpoint_type, Connection.is_enabled

#### Scenario: Opening the page
- **WHEN** an administrator opens Connections in the configuration menu
- **THEN** the connections are listed with search, sort and filters, and opening one shows its settings and its operations, secrets and usage

#### Scenario: Other users
- **WHEN** a user who is not an administrator looks at the configuration menu
- **THEN** the entries are not offered and the lists refuse the request

### Requirement: Secrets are written, never read
The system SHALL let an administrator set, replace and remove each secret of a connection on its page, SHALL show each secret as present and masked, SHALL never show a stored value, and SHALL say that a key must be configured when none is.
Data: ConnectionSecret.key

#### Scenario: Setting a secret
- **WHEN** an administrator sets a token
- **THEN** the secret is shown as present with its value masked

#### Scenario: No key configured
- **WHEN** no encryption key is configured and an administrator sets a secret
- **THEN** the secret is not stored and the message says a key must be configured

### Requirement: Test a REST connection
The system SHALL let an administrator test a REST connection by sending a GET request to its base address with its authentication, SHALL show whether the system answered, the status, the time it took and the server named in the answer, SHALL count a status of 404 or 405 on the base address as reachable because many APIs have nothing at their root, and SHALL show a status of 401 or 403 as a failure that says the credentials were not accepted.
Data: RestConnectionSettings.base_url, RestConnectionSettings.authentication

#### Scenario: Reachable
- **WHEN** an administrator tests a connection and the system answers with status 200
- **THEN** the test is shown as successful with the status and the time

#### Scenario: Credentials refused
- **WHEN** the system answers with status 401
- **THEN** the test is shown as failed and says the credentials were not accepted

#### Scenario: Unreachable
- **WHEN** the system cannot be reached
- **THEN** the test is shown as failed and names the address and the problem

### Requirement: Test a database connection
The system SHALL test a database connection by connecting with its settings and its password secret and running a trivial read, and SHALL show whether the database could be reached, how long it took, and whether the connection is read only.
Data: DatabaseConnectionSettings.host, DatabaseConnectionSettings.database_name

#### Scenario: Reachable database
- **WHEN** an administrator tests a database connection that can be reached
- **THEN** the result is a success with the time it took

#### Scenario: Unreachable database
- **WHEN** an administrator tests a connection whose database cannot be reached or whose driver is not installed
- **THEN** the result is an error that says why

### Requirement: Endpoint types of extension packages
The system SHALL let an extension package register an endpoint type with the fields of its settings, their allowed values and an optional check of the whole settings, SHALL keep the settings of a connection of that type as one object checked against it, SHALL offer the type on the connection pages, and SHALL refuse a type that reuses a name.
Data: Connection.endpoint_type

#### Scenario: A type is registered
- **WHEN** an extension registers the endpoint type messaging
- **THEN** a connection of that type can be created with settings that fit it and is refused with the reason when they do not

#### Scenario: Name already used
- **WHEN** an extension registers a type that has the name of an existing type
- **THEN** the registration is refused

### Requirement: Refuse to delete a used item
The system SHALL let an extension package or a host application say that it uses a connection or an operation, and SHALL then refuse to delete that item and SHALL name what uses it.
Data: Connection.name, Operation.name

#### Scenario: Item in use
- **WHEN** an administrator deletes an operation that an extension package says it uses
- **THEN** the delete is refused and the message names what uses it

#### Scenario: Item not in use
- **WHEN** an administrator deletes an operation nothing says it uses
- **THEN** it is deleted
