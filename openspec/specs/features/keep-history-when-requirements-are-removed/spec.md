---
name: keep-history-when-requirements-are-removed
type: feature
capability: keep-the-history-of-specification-elements
data-not-applicable: apply step of the documentation workflow; no stored data
created: '2026-12-10'
created-in-version: v0.9.10
last-changed: '2026-12-10'
last-changed-in-version: v0.9.10
origin:
  changes:
  - keep-element-history-when-requirements-are-removed
  epics:
  - report-every-specification-change-truthfully
  stories:
  - author-removes-some-requirements-of-an-element
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/apply_documentation_change.py::_removes_whole_element
  - backend/veloiq_framework/documentation_workflow/apply_documentation_change.py::prepare_change_for_archive
implementation-status: implemented
implemented-in-version: unreleased
---
# features/keep-history-when-requirements-are-removed Specification

## Purpose

Apply the removal of some requirements of an element without treating the element as removed.

## Requirements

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
