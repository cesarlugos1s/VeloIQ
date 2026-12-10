---
name: developer-reads-the-registry-specification-in-the-framework
type: story
epic: specify-the-registry-where-it-is-built
change: specify-the-shared-connection-and-operation-registry
created: '2026-12-10'
design:
- high-level-design
---
## User story

As a developer of the VeloIQ framework or of a product built on it, I want the registry specified in the framework, so that I find what it must do where I change it.

## Acceptance criteria

- Given the framework's documentation site, when I open the capability of the registry, then I see its features and data.
- Given a requirement about an extension package's own behaviour, when I look for it, then it is in that package's specification.

## Specification elements this story changes

- capabilities/shared-connection-and-operation-registry
- features/discover-an-operation-from-a-url
- features/import-and-record-api-operations
- features/import-api-operations-through-a-guided-wizard
- features/test-an-operation-from-the-registry
- features/manage-connections-with-secrets-and-a-connection-test
- features/select-shared-items-per-usage
- features/authenticate-a-rest-connection
- entity-definitions/Connection
- entity-definitions/ConnectionSecret
- entity-definitions/DatabaseConnectionSettings
- entity-definitions/FileConnectionSettings
- entity-definitions/InboundApiEndpointSettings
- entity-definitions/Operation
- entity-definitions/RestConnectionSettings
- entity-definitions/UsageSelection
- entity-definitions/WebhookEndpointSettings
