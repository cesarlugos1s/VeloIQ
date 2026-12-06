## Overview

The site builder writes the name bar at the top of each element page and change page when it stages the site, and a style keeps it under the header.

## Components and interfaces

- `documentation_workflow/build_documentation_site.py`: one function renders the name bar from the element type and name, or the change name and page title, with HTML escaping; element pages and change pages start with it.
- `documentation_workflow/site_panel_assets/page_name_bar.css`: `position: sticky` under the theme's header, theme colour variables for the background and text, wrapping, and a larger `scroll-margin-top` for headings on pages with a name bar.
- `build_documentation_site.py` lists the style in `extra_css`.
- `docs/documentation-workflow.md`, `CHANGELOG.md` and `backend/tests/test_documentation_workflow.py`.

## Decisions

- The name bar is written when the site is staged, not by a script, so it needs no scripting and no words in code.
- It is in the content column only, so it does not move the side panels.
- Printed pages show it once, not sticky.
