## Overview

The documentation site loads nothing from the network, including fonts.

## Components and interfaces

- `documentation_workflow/build_documentation_site.py`: set the theme option `font: false` in `mkdocs.yml`, so the theme uses system fonts.
- Tests, and a browser check that records every network request on every page.

## Decisions

- System fonts need no bundled files; bundling Roboto was the alternative.
