---
name: keep-the-history-of-specification-elements
type: capability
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
implementation-status: implemented
implemented-in-version: unreleased
---
# capabilities/documentation_workflow/keep-the-history-of-specification-elements Specification

## Purpose

Keep a truthful record of when each specification element was introduced and what changed it.

## Requirements

### Requirement: History survives changes
The documentation workflow SHALL keep the history of a specification element for as long as the element exists.

#### Scenario: Element changed by several changes
- **WHEN** a reader opens an element that several changes have altered
- **THEN** its properties name all of them
