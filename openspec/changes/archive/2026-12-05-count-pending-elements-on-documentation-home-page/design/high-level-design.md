## Overview

The home page also counts the new elements of pending changes, in their own column.

## Components and interfaces

- `documentation_workflow/documentation_site_tables.py` (`render_home_page`) and `build_documentation_site.py`: pass the pending count of each element type.
- Tests and `CHANGELOG.md`.

## Decisions

- Keep the change small and within the existing page rendering.
