## Why

`veloiq docs` runs the OpenSpec tool with `npx --yes @fission-ai/openspec@2.2.0`, which downloads it from the npm registry when it is not in the machine's cache. All features must work with no internet access.

## What Changes

- The documentation commands run an OpenSpec tool that is installed with the framework, and never download it.

## Capabilities

### New Capabilities

- `capabilities/write-specifications-without-internet`: The documentation commands run an OpenSpec tool that is installed with the framework, and never download it.
- `features/run-documentation-commands-without-network`: The documentation commands run an OpenSpec tool that is installed with the framework, and never download it.

### Modified Capabilities

- none

## Impact

The documentation workflow of `veloiq_framework`, its tests and documentation.
