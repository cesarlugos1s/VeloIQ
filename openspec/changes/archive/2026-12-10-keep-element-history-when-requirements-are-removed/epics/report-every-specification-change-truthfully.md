---
name: report-every-specification-change-truthfully
type: epic
change: keep-element-history-when-requirements-are-removed
created: '2026-12-10'
---
## Goal

Keep the history of a specification element, and report it correctly, whatever a change does to its requirements.

## Business value

The properties of an element and the changelog can be trusted to say when it was introduced and what changed it.

## User stories

- author-removes-some-requirements-of-an-element

## Out of scope

- Restoring history that was lost before this change. The four Integration Hub elements affected by it were repaired by hand.
- The documentation site's reading of a pending change that modifies an existing entity definition.
