## Why

The pages of the documentation site keep a left menu and a right table of contents beside the text, and the theme caps the width of the whole page. Specifications with wide tables and diagrams are read in a narrow middle column, with no way to give it more room.

## What Changes

- On the documentation site, the left menu and the right table of contents can each be collapsed to a narrow column and expanded again.
- The browser remembers the state of each side panel.
- The middle content takes the freed width, and the theme's page width cap is lifted so it can use the full window.

## Capabilities

### New Capabilities

- `capabilities/read-specifications-on-documentation-site`: read the specifications comfortably on the documentation site
- `features/collapse-documentation-site-side-panels`: collapsible left menu and right table of contents

### Modified Capabilities

- none

## Impact

The documentation site builder in `veloiq_framework/documentation_workflow`, new package data (a script and a style), its tests and `docs/documentation-workflow.md`. No change to the framework's runtime. Every project that builds its site with `veloiq docs site build` gets the side panel controls on its next build.
