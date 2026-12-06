## Why

On the documentation site, the pages of a change show their title above the properties table, but the pages of specification elements, such as capabilities and features, show it below. Readers have to look for the title in a different place on each kind of page.

## What Changes

- The pages of specification elements show their title above the properties table, like the pages of a change.

## Capabilities

### New Capabilities

- `features/show-element-title-above-properties-table`: title first on element pages

### Modified Capabilities

- `capabilities/read-specifications-on-documentation-site`: pages share one layout

## Impact

The documentation site builder in `veloiq_framework/documentation_workflow`, its tests and the changelog. The specification files are not changed. The capability is created by `collapse-documentation-site-panels`, which is applied first.
