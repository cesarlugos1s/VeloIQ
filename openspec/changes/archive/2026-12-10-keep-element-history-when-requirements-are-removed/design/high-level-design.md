## Overview

Before the archive, compare the requirements a delta removes with those the applied element has. Only an element left with none is prepared for retirement.

## Components and interfaces

- `apply_documentation_change.py`, `prepare_change_for_archive`: strips the front matter, and sets `retire_capabilities`, only for elements whose every applied requirement is named in the `## REMOVED Requirements` section and whose delta adds, modifies and renames nothing.
- `stamp_specification_metadata` needs no change: an element that keeps its front matter is already stamped and reported as modified.

## Decisions

- **Decide from the requirement names**, which OpenSpec itself matches on, not from the section headings of the delta.
