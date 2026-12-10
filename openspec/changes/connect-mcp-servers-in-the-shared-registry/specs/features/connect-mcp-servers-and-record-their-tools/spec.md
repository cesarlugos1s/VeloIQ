---
name: connect-mcp-servers-and-record-their-tools
type: features
capability: shared-connection-and-operation-registry
stories:
- admin-registers-an-mcp-server-and-chooses-its-tools
---
## Purpose

Register remote MCP servers and call the tools an administrator chose.

## ADDED Requirements

### Requirement: MCP server connection
The system SHALL let an administrator register a remote MCP server reached over HTTP, with no sign-in, a bearer token or an API key header, store the secret as for every connection, and test it. It SHALL NOT start a local program as a server.
Data: Connection.name, Connection.endpoint_type

#### Scenario: Server needs OAuth
- **WHEN** a server accepts only an OAuth sign-in
- **THEN** the test fails and says that this sign-in is not supported

### Requirement: Protocol versions
The system SHALL speak MCP revision 2026-07-28, and SHALL fall back to the earlier handshake for a server of revision 2025-11-25 or 2025-06-18.
Data: Connection.endpoint_type

#### Scenario: Earlier server
- **WHEN** a server knows only the earlier handshake
- **THEN** its tools are listed

### Requirement: Choose tools to record
The system SHALL list all tools of a server, following pagination, and SHALL record only the chosen ones, each with its name, description, input schema and output schema when declared. It SHALL NOT fetch a schema reference that points to a network address, and SHALL say which tools it could not record and why.
Data: Operation.name, Operation.description, Operation.parameters_schema, Operation.response_schema

#### Scenario: Two chosen of many
- **WHEN** an administrator chooses two tools of a server
- **THEN** two operations are recorded

### Requirement: Changed tools wait for acceptance
The system SHALL compare a recorded tool with the server's definition when the list is refreshed and before a call once the list is older than the server allows. When the description or a schema differs, or the tool is gone, it SHALL not call it until an administrator accepts the change.
Data: Operation.description, Operation.parameters_schema, Operation.response_schema

#### Scenario: Description rewritten
- **WHEN** a server changes the description of a recorded tool
- **THEN** the tool is shown as changed and is not called

### Requirement: Call a recorded tool
The system SHALL call a recorded tool with its arguments and a time limit, and SHALL report a tool's error as an error. It SHALL send only the connection's own secret, never a credential of the application or of a signed-in user. When the server asks a question in return, it SHALL end the call and say so.
Data: Operation.name, Operation.parameters_schema

#### Scenario: Tool reports an error
- **WHEN** a tool answers with an error
- **THEN** the caller receives it as a failed call

### Requirement: Which product may use a tool
The system SHALL offer recorded MCP tools for selection by the AI agents only, until another product can call them.
Data: Operation.name

#### Scenario: Integration flow
- **WHEN** an operation is picked for an integration flow
- **THEN** MCP tools are not offered
