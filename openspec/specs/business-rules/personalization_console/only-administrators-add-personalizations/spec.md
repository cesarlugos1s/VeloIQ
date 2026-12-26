---
name: only-administrators-add-personalizations
type: business-rule
created: '2026-12-25'
created-in-version: unreleased
last-changed: '2026-12-25'
last-changed-in-version: unreleased
origin:
  changes:
  - add-personalization-console
  epics: []
  stories: []
implemented-by:
  functions:
  - backend/veloiq_framework/personalization_console/filter_personalization_elements_by_access.py::list_readable_personalization_element_types
implementation-status: implemented
implemented-in-version: unreleased
---
# business-rules/personalization_console/only-administrators-add-personalizations Specification

## Purpose

Keep the controls that change an application for administrators.

## Requirements

### Requirement: Add controls
The system SHALL show the add and edit controls of the Personalization Console only to users with the Admin role.

#### Scenario: User without the Admin role
- **WHEN** a user who does not have the Admin role views a group
- **THEN** no add button and no Edit action is shown

### Requirement: Access lane
The system SHALL show the Access lane only to users with the Admin role.

#### Scenario: Role access policies
- **WHEN** a user who does not have the Admin role views a model
- **THEN** no role access policy is listed or counted
