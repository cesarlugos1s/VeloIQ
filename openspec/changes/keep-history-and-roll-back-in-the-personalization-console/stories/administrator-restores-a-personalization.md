---
name: administrator-restores-a-personalization
type: story
epic: administrators-undo-a-personalization
change: keep-history-and-roll-back-in-the-personalization-console
created: '2026-12-26'
design:
- high-level-design
- low-level-design/keep-history-and-roll-back-in-the-personalization-console-design
---
## User story

As an administrator, I want to see and restore earlier versions in the Personalization Console, so that I undo a mistake.

## Acceptance criteria

- When I change a rule, then a revision is kept.
- When I restore it, then the rule is as before and the restore appears in the history.

## Specification elements this story changes

- capabilities/personalization_console/personalization-console
- features/keep-history-and-roll-back-personalizations-in-the-personalization-console
