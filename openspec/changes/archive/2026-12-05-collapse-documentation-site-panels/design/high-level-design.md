## Overview

A script and a style, shipped as package data and copied into every staged site, like the ones that sort and filter the tables of the list pages. The site's layout comes from the MkDocs Material theme (not from OpenSpec), and the theme has no collapsible side panels of its own.

## Components and interfaces

- `documentation_workflow/site_panel_assets/collapse_side_panels.js`: adds a collapse button and a narrow column to `.md-sidebar--primary` and `.md-sidebar--secondary`, and toggles one class per side panel on the document root. It reads each panel's name from the `aria-label` of the theme's navigation element, so no words are written in the code. Storage keys: `veloiq-documentation-left-menu-collapsed` and `veloiq-documentation-table-of-contents-collapsed`.
- `documentation_workflow/site_panel_assets/collapse_side_panels.css`: the narrow column, the vertical name, the hidden state and the lifted `.md-grid` width cap. Colours come from the theme's CSS variables.
- `build_documentation_site.py`: copies both files into the staged site and lists them in `extra_css` and `extra_javascript` of `mkdocs.yml`.
- Package data of `backend/pyproject.toml`: include the new folder.
- `docs/documentation-workflow.md`: mention the side panel controls.
- `backend/tests/test_documentation_workflow.py`: the staged site has the assets and lists them.

## Decisions

- The collapse and hidden rules apply only inside the theme's own breakpoints: from 76.25em for the left menu and from 60em for the table of contents.
- No theme override templates: they would have to follow every theme release. The script relies only on the theme's class names and `aria-label`, and does nothing when they are missing.
- The width cap is lifted on every page, whether or not a side panel is collapsed.
- The components of `@juicemantics/veloiq-ui` are React components and are not used in the static site.
