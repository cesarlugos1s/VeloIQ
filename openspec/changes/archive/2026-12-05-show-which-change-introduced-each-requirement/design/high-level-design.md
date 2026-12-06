## Overview

A new module reads, for one element, the `### Requirement:` headings under the `## ADDED` and `## MODIFIED Requirements` sections of that element's delta specification in each archived change, oldest first. The site builder then adds a line under each matching requirement heading of the applied element page.

## Components and interfaces

- `list_changes_of_each_requirement.py`: given the openspec folder, an element type and name, returns the requirement names with the ordered list of changes that added or modified them.
- `build_documentation_site.py`: inserts the line under each requirement heading, linking to the change pages.

## Decisions

- The delta specifications of the archive are the source, so no specification file or format changes and existing projects get the line without migration.
- Archived changes are ordered by their archive folder name, which starts with the date; changes of the same day are ordered by name.
- Pending changes are not listed on applied pages, because they are already marked pending on their own pages.
