---
name: show-the-change-of-each-requirement-on-element-pages
type: feature
capability: read-specifications-on-documentation-site
data-not-applicable: layout of the generated documentation site; no stored data
created: '2026-12-05'
created-in-version: v0.9.10
last-changed: '2026-12-05'
last-changed-in-version: v0.9.10
origin:
  changes:
  - show-which-change-introduced-each-requirement
  epics:
  - know-which-change-introduced-each-requirement
  stories:
  - reader-sees-the-change-of-each-requirement
implemented-by:
  functions:
  - backend/veloiq_framework/documentation_workflow/build_documentation_site.py::_show_changes_of_requirements
  - backend/veloiq_framework/documentation_workflow/list_changes_of_each_requirement.py::list_changes_of_each_requirement
implementation-status: partial
requirements-implemented: 1
requirements-total: 2
requirements-missing:
- Stages of one element
---
# features/show-the-change-of-each-requirement-on-element-pages Specification

## Purpose

Show, under each requirement of an element page, the change that added it and the changes that modified it.

## Requirements

### Requirement: Change of each requirement
Under the heading of each requirement, the element page SHALL show the change that added the requirement and the changes that modified it, in the order they were applied, each linking to the page of the change. The information SHALL be read from the delta specifications of the archived changes, and no specification file SHALL be changed for it. A requirement that no archived change lists SHALL show no such line.

#### Scenario: Added and modified
- **WHEN** one change added a requirement and a later change modified it
- **THEN** its element page shows the first change as the one that added it and the later as one that modified it

#### Scenario: Only added
- **WHEN** no later change modified the requirement
- **THEN** only the change that added it is shown

#### Scenario: No archived change lists it
- **WHEN** a requirement is in no archived change, as when the project's specifications were written before changes were recorded
- **THEN** no line is shown

### Requirement: Stages of one element
When an element's requirements come from several changes, the element page SHALL let the reader tell each requirement's change, so that the requirements of one change can be told from those of another.

#### Scenario: Two stages in one element
- **WHEN** one element holds requirements added by two changes
- **THEN** each requirement shows its own change
