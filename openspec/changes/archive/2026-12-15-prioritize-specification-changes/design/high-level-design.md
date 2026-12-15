## Overview

The Priority is one more key of the change's `.openspec.yaml`, next to `created` and `affected_areas`. No new file is added. The kanban board reads it with the other change metadata and filters in the browser, like its other filters.

## Components and interfaces

- `find_specification_elements_in_modules.py` pattern: a read and a write function for the Priority that keep the other metadata (in a module with an explicit name for change metadata).
- `workflow_constants.py`: the ordered list of the five Priority values and their labels. It is the only list; the CLI choice list, validation and the board take it from there.
- `cli/docs.py`: `--priority` on `change new`; new `change priority` command.
- `validate_documentation_change.py`: reports an unknown value.
- `build_specification_kanban_board.py`: reads `priority`, shows a badge, adds the Priority filter (multi-select).

## Decisions

- The default is high, applied when reading: a change with no recorded Priority is high, so older changes need no migration.
- Labels shown on the board go through the application's i18n like the rest of the board text, when the board has such a mechanism; otherwise they are the English labels, as the rest of the board.
- Archived changes can be prioritized so that the history of the board can be filtered too.
