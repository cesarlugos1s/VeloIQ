---
name: authenticate-a-rest-connection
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
  - backend/veloiq_framework/shared_connection_registry/operation_test_call.py::build_authentication
  - backend/veloiq_framework/shared_connection_registry/rest_authentication_resolution.py::resolve_rest_authentication
  - backend/veloiq_framework/shared_connection_registry/rest_login_token.py::obtain_login_token
implementation-status: implemented
implemented-in-version: unreleased
requirements-marked-by-hand: 1
marked-by-hand-in: []
---
# features/authenticate-a-rest-connection Specification

## Purpose

Authenticate the calls of a REST connection of the registry.

## Requirements

### Requirement: Authentication choices
The system SHALL let an administrator choose how a REST connection authenticates from the allowed choices.
Data: RestConnectionSettings.authentication, RestConnectionSettings.oauth_token_url, RestConnectionSettings.oauth_client_id, RestConnectionSettings.oauth_scope

#### Scenario: Authentication choices
- **WHEN** an administrator chooses OAuth 2.0 client credentials
- **THEN** the connection asks for the token address, client identifier, client secret and optional scope

### Requirement: Basic and API-key authentication
The system SHALL authenticate a call with basic authentication, from the user name of the connection and its password secret, and with an API key, from its api key secret sent in the header or the query parameter the connection names.
Data: RestConnectionSettings.user_name, RestConnectionSettings.api_key_header_name, RestConnectionSettings.api_key_query_parameter_name

#### Scenario: Basic authentication
- **WHEN** a connection uses basic authentication and holds a user name and a password secret
- **THEN** each call carries them as a basic authorization header

#### Scenario: API key in a header
- **WHEN** a connection sends its API key in a header named X-Token
- **THEN** each call has the header X-Token with the key

#### Scenario: Missing user name or secret
- **WHEN** a connection uses basic authentication and has no user name or no password secret
- **THEN** the call is refused with a message that names what is missing

### Requirement: Login-token authentication
The system SHALL authenticate a call with a token it gets by calling the login path of the connection with the user name and the password secret, reading the token from the answer at the path the connection names, sending it as a bearer token, keeping it until a call is refused with 401, and then logging in again once.
Data: RestConnectionSettings.login_path, RestConnectionSettings.login_user_field, RestConnectionSettings.login_password_field, RestConnectionSettings.login_token_path, RestConnectionSettings.user_name

#### Scenario: Login
- **WHEN** a call is made on a connection with the login-token authentication and no token is held
- **THEN** the login is called first and the call carries the token it returned

#### Scenario: Refused token
- **WHEN** a call is refused with 401 because the token has expired
- **THEN** the system logs in again and repeats the call once

#### Scenario: Missing settings
- **WHEN** an administrator saves a connection with the login-token authentication and no login path
- **THEN** the save is refused and the message names what is missing
