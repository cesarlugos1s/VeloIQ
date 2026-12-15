---
name: filter-kanban-board-by-priority
type: feature
capability: prioritize-specification-changes
data-not-applicable: read-only board generated from change metadata; no stored data
created: '2026-12-15'
created-in-version: unreleased
last-changed: '2026-12-15'
last-changed-in-version: unreleased
origin:
  changes:
  - prioritize-specification-changes
  epics:
  - prioritize-changes-by-urgency
  stories:
  - reader-filters-board-by-priority
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/build_specification_kanban_board.py::board_for_repo
implementation-status: implemented
implemented-in-version: unreleased
---
# features/filter-kanban-board-by-priority Specification

## Purpose

Show the Priority of each change on the kanban board of `veloiq docs board` and filter the board by it.

## Requirements

### Requirement: Priority on each card
Each change card of the board SHALL show its Priority as a labeled badge. A change that records no Priority SHALL show High.

#### Scenario: Card of a critical change
- **WHEN** a change has Priority critical
- **THEN** its card shows the badge "Critical"

### Requirement: Priority filter
The board SHALL offer a Priority filter listing critical, high, medium, low and very low, in that order, where one or more can be selected. With none selected, no card SHALL be hidden by it. The selection SHALL be kept in the browser like the other filters of the board.

#### Scenario: Critical and high only
- **WHEN** a reader selects critical and high
- **THEN** only the cards with Priority critical or high are shown, in every column

### Requirement: Combine with other filters
The Priority filter SHALL combine with the module, text, progress and date filters: a card is shown only when it satisfies all of them.

#### Scenario: Priority and module
- **WHEN** a reader selects Priority high and the module documentation_workflow
- **THEN** only high-priority changes of that module are shown
