---
name: author-specifies-existing-names
type: story
epic: specify-code-that-predates-the-naming-conventions
change: accept-names-that-already-exist-in-code
created: '2026-12-05'
design:
- high-level-design
---
## User story

As a specification author, I want to describe existing relations and fields with their names in the code, so that the specification and the code agree.

## Acceptance criteria

- Given a relation name declared as existing, when I validate a change that defines and references it, then it is accepted.
- Given a field name declared as existing, when I validate, then the prefix or suffix its type would require is not demanded.
- Given a name that does not follow the conventions and is not declared, when I validate, then it is rejected as today.
- Given a declaration that is not `Entity.name`, when I validate, then I am told which entry is wrong.

## Specification elements this story changes

- capabilities/specify-software-with-data-it-already-has
- features/accept-declared-existing-names-in-entity-definitions
