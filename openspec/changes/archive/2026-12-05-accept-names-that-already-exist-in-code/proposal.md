## Why

The documentation workflow asks for existing models to be described with the names they have in the code, but `veloiq docs change validate` rejects any relation or field name that does not follow the naming conventions. Code written before the conventions cannot be specified faithfully: its relations are left out of requirements, or listed under names that do not exist.

## What Changes

- A project declares the relation and field names that already exist in its code; validation accepts them as they are.
- Names that are not declared are validated as today.

## Capabilities

### New Capabilities

- `capabilities/specify-software-with-data-it-already-has`: specify code whose names predate the conventions
- `features/accept-declared-existing-names-in-entity-definitions`: declared names in entity definitions

### Modified Capabilities

- none

## Impact

`veloiq_framework/documentation_workflow` (settings, data specification tables, change validation) and `docs/documentation-workflow.md`. No change to the framework's runtime, and projects without the new setting behave as today.
