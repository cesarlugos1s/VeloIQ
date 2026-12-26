---
name: administrator-adds-a-personalization
type: story
epic: administrators-see-and-grow-personalizations-in-one-console
change: add-personalization-console
created: '2026-12-25'
design:
- high-level-design
- low-level-design/personalization-console-page
---
## User story

As an administrator, I want to add a personalization from where it is missing, so that I configure the application without looking for the right page.

## Acceptance criteria

- Given an empty group of a model, when I press add, then the configuration page of that type opens for that model.

## Specification elements this story changes

- features/add-personalizations-from-the-console
- business-rules/only-administrators-add-personalizations
