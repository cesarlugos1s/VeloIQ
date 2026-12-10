---
name: author-removes-some-requirements-of-an-element
type: story
epic: report-every-specification-change-truthfully
change: keep-element-history-when-requirements-are-removed
created: '2026-12-10'
design:
- high-level-design
---
## User story

As a specification author, I want to remove some requirements of an element and keep its history, so that I do not have to repair it by hand.

## Acceptance criteria

- Given an element with two requirements, when I apply a change that removes one, then its creation date and earlier changes are kept and the change is added to them.
- Given the same change, when it is applied, then the changelog lists the element as modified.
- Given a change that removes every requirement of an element, when it is applied, then the element is removed and listed as removed.

## Specification elements this story changes

- capabilities/keep-the-history-of-specification-elements
- features/keep-history-when-requirements-are-removed
