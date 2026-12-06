## Overview

A light and dark switch in the site header, starting from the preference of the reader's system and remembered by the browser.

## Components and interfaces

- `documentation_workflow/build_documentation_site.py`: add the theme's `palette` with two schemes, their system preference media queries and toggle icons to `mkdocs.yml`.
- The name of the switch, for its tooltip and screen readers, comes from project settings `[documentation]` in `veloiq.toml`; without it the switch shows its icon only.
- Browser check of both modes.

## Decisions

- Use the theme's palette support.
- No words in code: the theme has no translation for the switch's name.
