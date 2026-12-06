## Why

On the documentation site, the name of the element being read scrolls out of view. Capability and feature pages show it only below the properties table, and the proposal, design and tasks pages of a change do not show the change's name at all.

## What Changes

- Every page of a specification element or of a change shows a name bar under the site header that stays visible while scrolling.
- The name bar says the element type and name, or the change name and the page title.

## Capabilities

### New Capabilities

- `features/keep-element-name-visible-while-reading`: sticky name bar on element and change pages

### Modified Capabilities

- `capabilities/read-specifications-on-documentation-site`: the reader always sees what is being read

## Impact

The documentation site builder in `veloiq_framework/documentation_workflow`, a style among its package data, its tests and `docs/documentation-workflow.md`. No change to the framework's runtime. The capability is created by `collapse-documentation-site-panels`, which is applied first.
