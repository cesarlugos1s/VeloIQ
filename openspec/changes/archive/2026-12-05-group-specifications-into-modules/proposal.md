## Why

Capabilities, changes and entity definitions are listed flat. Large applications have many modules, and a reader or author cannot see what belongs to which.

## What Changes

- A Module is an OpenSpec area: an area folder for capabilities and entity definitions, and `affected_areas` for changes.
- Features and other elements take their module from their capability or change.
- The documentation site lists modules first.

## Capabilities

### New Capabilities

- `capabilities/organize-specifications-into-modules`: grouping by module
- `features/record-modules-as-openspec-areas`: grouping by module
- `features/browse-documentation-site-by-module`: grouping by module

### Modified Capabilities

- none

## Impact

The whole documentation workflow of `veloiq_framework` (scaffold, validate, apply, index, help, site) and its documentation. Specifications without a module keep their place and behaviour. Extension packages and host applications can then add modules.
