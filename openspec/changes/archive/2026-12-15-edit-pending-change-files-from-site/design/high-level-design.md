## Overview

The link builder of the pending element pages is reused. `_stage_change_pages` already knows the source file and whether the change is pending for each page it writes.

## Components and interfaces

- `build_documentation_site.py`: the Edit link function takes the file and the first line to open, so element pages pass their first requirement line and change pages pass line 1. `_stage_change_pages` receives the editor link template and adds the button, after the page title, for pending changes only.

## Decisions

- Applied changes get no button: editing history is not part of the workflow.
