---
name: administrator-reads-the-groups-of-a-module
type: story
epic: administrators-read-module-groups-without-confusion
change: show-no-empty-state-above-the-lists-of-the-models
created: '2026-12-26'
design:
- high-level-design
---
## User story

As an administrator, I want a module group to show only the lists that have elements, so that I do not read it as empty.

## Acceptance criteria

- When a group of a module has elements only in its models, then no empty state is shown.

## Specification elements this story changes

- features/explore-personalizations-by-model-module-and-application
