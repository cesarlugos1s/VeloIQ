---
name: administrator-finds-coverage-gaps
type: story
epic: administrators-see-and-grow-personalizations-in-one-console
change: add-personalization-console
created: '2026-12-25'
design:
- high-level-design
- low-level-design/personalization-console-page
---
## User story

As an administrator, I want one table of models and Personalization Element Types, so that I find what is still missing.

## Acceptance criteria

- Given the Coverage view, when a model has nothing of a type, then its cell shows zero and offers to add it.
- Given a cell with a number, when I activate it, then those elements are listed.

## Specification elements this story changes

- features/show-personalization-coverage-in-a-crosstab
