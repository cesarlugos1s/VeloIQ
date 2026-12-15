## Why

The specification changes of an application have no order of importance, so the kanban board of `veloiq docs board` shows a critical fix and a nice-to-have idea side by side, and the team cannot filter what to work on first. Each change needs a priority that is recorded with it and can be used to filter the board.

## What Changes

- Each change has a Priority: critical, high, medium, low or very low, recorded in its `.openspec.yaml`. The default is high, for new changes and for every existing change that records none.
- `veloiq docs change new` accepts `--priority`, and a new `veloiq docs change priority` command sets or changes the Priority of an existing change, pending or archived.
- The kanban board shows the Priority on each change card and filters the cards by Priority.

## Capabilities

### New Capabilities

- `capabilities/prioritize-specification-changes`: Each change has a Priority that the documentation tools record and the kanban board filters by.
- `features/record-priority-of-a-change`: Create, set and validate the Priority of a change.
- `features/filter-kanban-board-by-priority`: Show the Priority on each card and filter the board by Priority.

### Modified Capabilities

- none

## Impact

The documentation workflow of `veloiq_framework` (`veloiq docs change new`, a new `veloiq docs change priority`, change validation, the kanban board builder), its tests, `docs/documentation-workflow.md` and the specification workflow documents.
