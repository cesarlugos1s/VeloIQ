---
name: reader-sees-pending-changes-in-the-status-summary
type: story
epic: authors-trace-each-change-from-proposal-to-release
change: trace-specification-changes-from-proposal-to-release
created: '2026-12-13'
design:
- high-level-design
---
## User story

As a reader of the documentation site, I want the status summary to count the elements of Pending Changes and to show the epic of each, so that a change that is written but not applied is visibly pending and not missing.

## Acceptance criteria

- Given a repository with a Pending Change, when I open the page implementation-status-by-epic, then the summary lists the number of pending elements next to Implemented, Partial and Planned.
- Given a pending capability or entity definition, when I read the pending table, then its Epic cell names the epics of the stories of its change.

## Specification elements this story changes

- capabilities/trace-specification-changes-by-release
- features/show-pending-changes-in-status-summary
