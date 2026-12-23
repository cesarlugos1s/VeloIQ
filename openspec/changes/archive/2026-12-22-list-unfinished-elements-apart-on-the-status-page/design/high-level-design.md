## Overview

The status page is split by status when the site is staged.

## Components and interfaces

- The indexer records the missing requirements or features of a partially implemented element in its front matter, because the site cannot scan the code markers of an extension package when it is built.
- `documentation_site_tables.py`, `render_status_view`: one table for each status.

## Decisions

- The generated file `openspec/reverse-views/implementation-status-by-epic.md` keeps its format.
