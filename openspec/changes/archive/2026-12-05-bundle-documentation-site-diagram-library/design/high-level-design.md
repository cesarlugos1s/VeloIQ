## Overview

The site lists a bundled copy of Mermaid in `extra_javascript`; the theme then uses it instead of loading one from unpkg.com.

## Components and interfaces

- `documentation_workflow/site_diagram_assets/`: `mermaid.min.js` of a fixed version 11 release of the npm package `mermaid`, unchanged, and its licence; downloaded once, when implementing.
- `documentation_workflow/build_documentation_site.py`: when a staged page has a `mermaid` block, copy the folder and list the script in `mkdocs.yml`.
- Package data of `backend/pyproject.toml`, tests, `docs/documentation-workflow.md`, `CHANGELOG.md`.
- Browser check, with the network blocked, on a site with diagrams, including search.

## Decisions

- Bundling follows the rule that applications do not depend on internet access to start.
- That the failed load is what stops the search is inferred from the pages affected; the browser check confirms it.
