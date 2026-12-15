---
name: author-change-metadata-passes-openspec-validation
type: story
epic: keep-openspec-metadata-warning-free
change: rename-change-priority-key-for-openspec
created: '2026-12-15'
design:
- high-level-design
---
## User story

As a specification author, I want the Priority of a change to be recorded in a way OpenSpec accepts, so that validation shows no warning about it.

## Acceptance criteria

- Given a change with a Priority, when I validate it, then OpenSpec raises no warning about its metadata.
- Given a change recorded with the earlier `priority` key, then its Priority is still read.

## Specification elements this story changes

- features/record-priority-of-a-change
