---
name: personalization-elements-follow-read-access-and-licence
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
  - backend/veloiq_framework/personalization_console/filter_personalization_elements_by_access.py::_may_read_element
  - backend/veloiq_framework/personalization_console/filter_personalization_elements_by_access.py::list_readable_personalization_element_types
implementation-status: implemented
implemented-in-version: unreleased
---
# business-rules/personalization_console/personalization-elements-follow-read-access-and-licence Specification

## Purpose

A user learns nothing from the Personalization Console that the application would not already let them read.

## Requirements

### Requirement: Read access
The system SHALL show a Personalization Element only when the user may read every model and module it is attached to, and SHALL show a model or module only when the user may read it.

#### Scenario: Element of a hidden model
- **WHEN** a Personalization Element is attached to two models and the user may read only one
- **THEN** the Personalization Element is not listed or counted for that user

### Requirement: Licence
The system SHALL list a Personalization Element Type only when its licensed module is licensed, and while the licence is in its grace period SHALL offer no add button for it.

#### Scenario: Grace period
- **WHEN** a licensed module is in its grace period
- **THEN** its elements are listed and cannot be added
