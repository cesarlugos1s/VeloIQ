**Status: reported by the requester on 2026-12-26.**

## Why

On a module, a group with elements only in its models shows "no data" above their table.

## What Changes

- The empty list of the module is left out when the list of its models has elements.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `features/explore-personalizations-by-model-module-and-application`: one requirement added.

## Impact

The `@juicemantics/veloiq-ui` package and host applications have to be rebuilt.
