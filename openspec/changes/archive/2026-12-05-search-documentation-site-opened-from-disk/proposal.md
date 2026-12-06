## Why

The documentation site is read by opening its files, but the theme hides the search box then, so a reader cannot search the specifications unless someone serves the site.

## What Changes

- The search box works when the site is opened from disk, with no internet access.

## Capabilities

### New Capabilities

- `features/search-documentation-site-from-disk`: The search box works when the site is opened from disk, with no internet access.

### Modified Capabilities

- `capabilities/read-specifications-on-documentation-site`: reader can search the site

## Impact

The documentation site builder in `veloiq_framework/documentation_workflow`, its tests, `docs/documentation-workflow.md` and the changelog. The capability is created by `collapse-documentation-site-panels`, which is applied first.
