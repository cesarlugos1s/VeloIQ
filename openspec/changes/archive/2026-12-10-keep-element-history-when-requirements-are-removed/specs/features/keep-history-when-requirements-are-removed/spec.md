---
name: keep-history-when-requirements-are-removed
type: features
capability: keep-the-history-of-specification-elements
stories:
- author-removes-some-requirements-of-an-element
data-not-applicable: apply step of the documentation workflow; no stored data
---
## Purpose

Apply the removal of some requirements of an element without treating the element as removed.

## ADDED Requirements

### Requirement: Removing some requirements keeps the element
Applying a change that removes some, but not all, requirements of an element SHALL keep the element's creation date, creation version, earlier changes, epics and user stories, and SHALL add the applied change to them.

#### Scenario: One of two requirements removed
- **WHEN** a change that removes one of an element's two requirements is applied
- **THEN** the element keeps its creation date and names both the earlier change and this one

### Requirement: Report a trimmed element as modified
The changelog and the result of applying SHALL list an element that keeps requirements after a removal as modified, never as added or removed.

#### Scenario: Changelog
- **WHEN** a change that only removes some requirements of an element is applied
- **THEN** the changelog lists the element as modified

### Requirement: Retire an element only when nothing remains
The documentation workflow SHALL treat an element as removed only when the change removes every requirement it has, and adds, modifies and renames none.

#### Scenario: Every requirement removed
- **WHEN** a change removes all requirements of an element
- **THEN** the element is retired and listed as removed
