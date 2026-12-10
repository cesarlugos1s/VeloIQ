## Overview

An MCP server is a connection; each chosen tool is an operation of it.

## Components and interfaces

- `registry_choice_values.py`: endpoint type `mcp_server`, operation method `TOOL` (the tool name is the path) and source `mcp_discovery`.
- A settings entity for the server's address and sign-in type, with its data definition.
- A new client module `mcp_server_tool_calls.py` with public functions to list tools and call one, used by the connection test, the screens and the products.
- Registry code that assumes HTTP (operation test, call functions, pickers) handles `TOOL` or excludes it.
- Screens: "list tools and choose" for an MCP connection, and accepting a changed tool.
- The MCP library is an optional dependency; without it the connection type says what to install. Nothing is contacted when the application starts.

## Decisions

- **Registry type in the framework,** not an extension's endpoint type: several products share it.
- **The official Python SDK,** if it covers both revisions needed; otherwise a small client for listing and calling.
- **Server annotations are not recorded as facts.** The specification requires treating them as untrusted.

## To verify before building

- The SDK version and its support for earlier servers.
- The earlier handshake, from the 2025-11-25 and 2025-06-18 specifications.
- The rules for mirroring inputs into headers (`x-mcp-header`), which the specification requires of clients.
