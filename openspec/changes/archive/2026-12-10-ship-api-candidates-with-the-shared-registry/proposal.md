## Why

IQVigilant ships a catalog of ready-made API operations, shown as "API Tool Candidates". The Integration Hub and applications without IQVigilant cannot use it, although the connections and operations it describes belong to the registry they all share.

## What Changes

- The framework ships the catalog: the entries that call an external API, 45 of today's 49.
- The registry can list, filter and search the candidates, and record one as an operation.
- The operation import wizard offers candidates as a source, so every product with the wizard gets them.
- The 4 entries that run code inside IQVigilant stay there.

## Capabilities

### New Capabilities

- `features/add-operations-from-api-candidates`

### Modified Capabilities

None.

## Impact

- VeloIQ framework: the catalog file, a module that reads it, endpoints and the wizard.
- This repository is public, so the catalog becomes public. It holds public addresses, placeholders for tenant addresses and no secrets.
- IQVigilant adopts the shared catalog in its own change request, keeping promotion to API tools as it works today.
