---
name: read-a-code-marker-wherever-it-is-written
type: feature
capability: compute-implementation-status-from-code
data-not-applicable: source files and specification files; no stored data
created: '2026-12-22'
created-in-version: unreleased
last-changed: '2026-12-22'
last-changed-in-version: unreleased
origin:
  changes:
  - report-and-read-every-code-marker
  epics:
  - trust-the-implementation-status
  stories:
  - developer-writes-a-marker-where-the-requirement-is
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/index_code_markers_for_specifications.py::_attach_marker_in_python
  - backend/veloiq_framework/documentation_workflow/index_code_markers_for_specifications.py::_scan_file
implementation-status: implemented
implemented-in-version: unreleased
---
# features/read-a-code-marker-wherever-it-is-written Specification

## Purpose

Read a code marker where the developer naturally writes it, not only directly above a function, class or component.

## Requirements

### Requirement: A code marker above a definition
The system SHALL attach a code marker to the definition that follows it, skipping blank lines, other comments and decorators of any number of lines, with no limit on the number of lines between the code marker and the definition. In TypeScript an `interface`, a `type` and an `enum` are definitions.

#### Scenario: Long decorator
- **WHEN** a code marker is above a route decorator written over three lines
- **THEN** it is attached to the route function

#### Scenario: Many stacked code markers
- **WHEN** ten code markers are stacked above one function
- **THEN** all ten are attached to that function

#### Scenario: TypeScript interface
- **WHEN** a code marker is above an `interface`
- **THEN** it is attached to that `interface`

### Requirement: A code marker inside a definition
The system SHALL attach a code marker that is written inside the body of a definition, and is not above another definition, to the innermost definition that contains it.

#### Scenario: Field of a model
- **WHEN** a code marker is above a field of a model class
- **THEN** it is attached to the model class

#### Scenario: Statement in a function
- **WHEN** a code marker is above a statement in a function body
- **THEN** it is attached to that function

#### Scenario: Statement in a component
- **WHEN** a code marker is above a statement in a TypeScript component
- **THEN** it is attached to that component

### Requirement: A code marker above a module-level assignment
The system SHALL attach a code marker that is outside any definition and above an assignment to the assigned name.

#### Scenario: Module constant
- **WHEN** a code marker is above a constant of a Python module
- **THEN** the code reference names the module file and the constant
