---
name: specify-software-with-data-it-already-has
type: capability
created: '2026-12-05'
created-in-version: v0.9.10
last-changed: '2026-12-05'
last-changed-in-version: v0.9.10
origin:
  changes:
  - accept-names-that-already-exist-in-code
  epics:
  - specify-code-that-predates-the-naming-conventions
  stories:
  - author-specifies-existing-names
implementation-status: implemented
implemented-in-version: unreleased
---
# capabilities/specify-software-with-data-it-already-has Specification

## Purpose

Specify software whose data was named before the naming conventions, without renaming it.

## Requirements

### Requirement: Names as in the code
The documentation workflow SHALL let a project describe its existing relations and fields under the names its code uses, and SHALL keep applying the naming conventions to new ones.

#### Scenario: Existing relation
- **WHEN** a project specifies a requirement that relies on a relation its code already has
- **THEN** the requirement points to it by its name in the code
