---
name: administrator-moves-personalizations-to-production
type: story
epic: administrators-carry-personalizations-to-production
change: move-personalizations-between-environments-in-the-personalization-console
created: '2026-12-26'
design:
- high-level-design
- low-level-design/move-personalizations-between-environments-in-the-personalization-console-design
---
## User story

As an administrator, I want to export and import personalizations in the Personalization Console, so that production gets what I tested.

## Acceptance criteria

- When I import a file, then I see the preview before anything changes.
- When I confirm, then I get a result for each element.

## Specification elements this story changes

- capabilities/personalization_console/personalization-console
- features/move-personalizations-between-environments-in-the-personalization-console
