---
name: administrator-explores-personalizations
type: story
epic: administrators-see-and-grow-personalizations-in-one-console
change: add-personalization-console
created: '2026-12-25'
design:
- high-level-design
- low-level-design/personalization-console-page
---
## User story

As an administrator, I want to see every personalization of a model, a module or the whole application and open each one, so that I can maintain them without knowing which page holds each.

## Acceptance criteria

- Given a model, when I choose it, then I see its groups by lane and type.
- Given a large group, when I open it, then I can search, filter and page it.

## Specification elements this story changes

- features/explore-personalizations-by-model-module-and-application
