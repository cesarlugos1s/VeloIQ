---
name: admin-sees-that-a-description-is-being-read
type: story
epic: listing-a-large-description-is-understandable
change: keep-the-import-list-readable-while-and-after-reading
created: '2026-12-10'
design:
- high-level-design
---
## User story

As an administrator, I want to see that a description is being read, so that I wait instead of reloading.

## Acceptance criteria

- Given a large description, when I read it, then a message says it is being read until the list appears.
- Given the list, when it appears, then it has no analysis chart beside it.

## Specification elements this story changes

- features/import-from-a-listed-vendor-description
