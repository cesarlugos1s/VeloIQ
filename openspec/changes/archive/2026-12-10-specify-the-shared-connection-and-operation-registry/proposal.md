## Why

The shared connection and operation registry is built in the VeloIQ framework, but it was specified in the Integration Hub's founding change and its specification stayed there. A change to the registry code has to be specified in another repository.

## What Changes

- The capability of the registry, seven features and nine entity definitions are added to the framework's specification, with the requirement text of the Integration Hub.
- A new feature gathers the three requirements about REST authentication.
- The requirement about deleting an item that a flow uses is written for the framework in general terms, as `Refuse to delete a used item`; the flow rule stays in the Integration Hub.
- The Integration Hub's change `move-the-registry-specification-to-the-framework` removes what moves. This change is applied first.
- Relations from `Connection` and `Operation` to Integration Hub entities are left out of the framework's definitions; the Integration Hub's entities list their side.

## Capabilities

### New Capabilities

- `capabilities/shared-connection-and-operation-registry`: moved from the Integration Hub
- `features/discover-an-operation-from-a-url`: moved from the Integration Hub
- `features/import-and-record-api-operations`: moved from the Integration Hub
- `features/import-api-operations-through-a-guided-wizard`: moved from the Integration Hub
- `features/test-an-operation-from-the-registry`: moved from the Integration Hub
- `features/manage-connections-with-secrets-and-a-connection-test`: moved from the Integration Hub
- `features/select-shared-items-per-usage`: moved from the Integration Hub
- `features/authenticate-a-rest-connection`: requirements moved from `connect-to-rest-and-openapi-apis`
- `entity-definitions/Connection`: moved from the Integration Hub
- `entity-definitions/ConnectionSecret`: moved from the Integration Hub
- `entity-definitions/DatabaseConnectionSettings`: moved from the Integration Hub
- `entity-definitions/FileConnectionSettings`: moved from the Integration Hub
- `entity-definitions/InboundApiEndpointSettings`: moved from the Integration Hub
- `entity-definitions/Operation`: moved from the Integration Hub
- `entity-definitions/RestConnectionSettings`: moved from the Integration Hub
- `entity-definitions/UsageSelection`: moved from the Integration Hub
- `entity-definitions/WebhookEndpointSettings`: moved from the Integration Hub

### Modified Capabilities

None.

## Impact

- The moved text becomes public with the framework's repository. It names the Integration Hub and IQVigilant, and describes none of their internals.
- No behaviour changes. Code changes are limited to `# spec:` markers.
- The history of each element (the changes that introduced and modified it) stays in the Integration Hub's archive.
