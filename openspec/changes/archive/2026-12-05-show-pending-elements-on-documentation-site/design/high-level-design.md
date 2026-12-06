## Overview

The site builder stages the element deltas under `specs/` of each pending change as pages, and adds the new ones to the type sections of the menu.

## Components and interfaces

- `documentation_workflow/build_documentation_site.py`: one function stages the deltas of a pending change to `changes/<change>/elements/<element type>/<element name>.md`, reusing the page rendering of applied elements; link targets and entity definitions include the new pending elements.
- Tests, `docs/documentation-workflow.md`, `CHANGELOG.md`.

## Decisions

- One page per element and change: two pending changes of one element are not merged.
- Delta headings such as `## ADDED Requirements` are shown as written, so the reader sees what the change does.
- The word marking a page is the one the menu already uses for pending changes.
