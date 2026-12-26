**Status: requested by the requester on 2026-12-26.**

## Why

Groups left open were opened again on each load, and each loads its list, which made the page slow.

## What Changes

- Which groups are open is no longer stored in the browser.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `features/explore-personalizations-by-model-module-and-application`: one requirement modified.

## Impact

The `@juicemantics/veloiq-ui` package and host applications have to be rebuilt.
