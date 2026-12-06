## Overview

The search box works when the site is opened from disk, with no internet access.

## Components and interfaces

- `documentation_workflow/build_documentation_site.py`: enable the theme's `search` and `offline` plugins in `mkdocs.yml`.
- A bundled copy of the `iframe-worker` shim (package data, with its licence) listed in `extra.polyfills`, so the offline plugin does not add the unpkg.com address.
- Tests: the staged configuration names the local shim and no network address; browser check from disk.

## Decisions

- Use the theme's offline support instead of writing a search.
- The shim is downloaded once, when implementing, at a fixed version.
