**Status: proposed only. Not to be implemented until the requester asks for it.**

## Why

Services increasingly offer their functions through Model Context Protocol (MCP) servers, which describe each tool and its inputs for language models. The shared registry knows only HTTP operations and similar endpoints, so no product can use them.

## What Changes

- A new connection type for a remote MCP server, with a connection test.
- Its tools are listed and the chosen ones recorded as operations.
- A recorded tool whose definition changes is marked changed and not called until accepted.
- One public function calls a recorded tool, for products to use.

## Capabilities

### New Capabilities

- `features/connect-mcp-servers-and-record-their-tools`

### Modified Capabilities

None.

## Impact

- VeloIQ framework: the registry's model, allowed values, screens and a new client module. The registry's rule that every operation has an HTTP method and path changes.
- IQVigilant uses it in its change `use-mcp-tools-as-agent-tools`. The Integration Hub does not use MCP tools in this change.

## Not covered

- Local servers that the application starts as a program (stdio).
- OAuth sign-in, with or without a user's consent. A server that accepts only OAuth cannot be connected.
- MCP resources, prompts and questions a server asks during a call.
- Offering a VeloIQ application as an MCP server.
