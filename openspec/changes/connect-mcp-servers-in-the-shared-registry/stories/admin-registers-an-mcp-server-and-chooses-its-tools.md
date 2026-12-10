---
name: admin-registers-an-mcp-server-and-chooses-its-tools
type: story
epic: products-use-the-tools-of-mcp-servers
change: connect-mcp-servers-in-the-shared-registry
created: '2026-12-10'
design:
- high-level-design
---
## User story

As an application manager, I want to register an MCP server and choose which of its tools are used, so that my products can call them without trusting everything the server offers.

## Acceptance criteria

- Given a server address and its sign-in, when I test the connection, then I learn whether it answers.
- Given a connected server, when I list its tools, then I choose which ones are recorded.
- Given a recorded tool whose inputs changed on the server, when it would be called, then it is not called until I accept the change.

## Specification elements this story changes

- features/connect-mcp-servers-and-record-their-tools
