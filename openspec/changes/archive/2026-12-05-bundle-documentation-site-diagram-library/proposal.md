## Why

The theme of the documentation site loads the Mermaid diagram library from unpkg.com. Without internet access, diagrams are not drawn, and on a page with a diagram opened from disk the search stays initializing. This was observed on the documentation site of IQVigilant.

## What Changes

- The diagram library is part of the built site, so diagrams are drawn and search works without internet access.

## Capabilities

### New Capabilities

- `features/show-documentation-site-diagrams-offline`: diagrams without internet access

### Modified Capabilities

- none

## Impact

The documentation site builder in `veloiq_framework/documentation_workflow`, a bundled third-party script (about 3 MB, MIT licence) in the package data, its tests, `docs/documentation-workflow.md` and the changelog. Extension packages and host applications get it on their next site build.
