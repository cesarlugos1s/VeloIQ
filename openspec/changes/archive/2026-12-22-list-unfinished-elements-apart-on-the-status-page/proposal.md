## Why

The implementation status page lists partially implemented elements in the same table as the implemented ones, and does not say what is missing, so developers do not notice them.

## What Changes

- The status page has one table for the partially implemented elements, one for the planned ones, one for the implemented ones and one for the elements of pending changes.
- The table of partially implemented elements names the missing requirements or features.

## Capabilities

### New Capabilities

- `features/list-unfinished-elements-apart`: unfinished elements are listed apart

### Modified Capabilities

- None

## Impact

- `documentation_site_tables.py` and `build_documentation_site.py` of `veloiq docs`, their tests, `docs/documentation-workflow.md` and `CHANGELOG.md`. It applies to the site of every project that uses `veloiq docs`.
