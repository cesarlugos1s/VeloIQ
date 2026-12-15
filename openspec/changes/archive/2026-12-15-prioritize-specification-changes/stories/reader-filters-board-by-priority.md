---
name: reader-filters-board-by-priority
type: story
epic: prioritize-changes-by-urgency
change: prioritize-specification-changes
created: '2026-12-15'
design:
- high-level-design
---
## User story

As a team member reading the kanban board, I want to filter the changes by Priority, so that I see only the changes that matter now.

## Acceptance criteria

- Given the board, then each change card shows its Priority.
- Given the Priority filter, when I select one or more Priorities, then the board shows only the changes with those Priorities.
- Given a change that records no Priority, then the board treats it as high.
- Given the filter is combined with the module, text, progress and date filters, then a card must satisfy all of them.

## Specification elements this story changes

- features/filter-kanban-board-by-priority
