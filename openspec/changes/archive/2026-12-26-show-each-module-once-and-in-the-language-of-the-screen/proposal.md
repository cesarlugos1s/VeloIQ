**Status: reported by the requester on 2026-12-26.**

## Why

Some modules appeared twice, and some texts were in the browser language instead of that of the screen.

## What Changes

- Modules are merged by name; the page records its language and requests use it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `features/explore-personalizations-by-model-module-and-application`: one requirement added.

## Impact

The `@juicemantics/veloiq-ui` package and host applications have to be rebuilt.
