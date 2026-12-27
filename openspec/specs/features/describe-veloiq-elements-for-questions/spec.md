---
name: describe-veloiq-elements-for-questions
type: feature
capability: personalization-console
data-not-applicable: reads what is already stored; defines no data of its own
created: '2026-12-27'
created-in-version: unreleased
last-changed: '2026-12-27'
last-changed-in-version: unreleased
origin:
  changes:
  - describe-veloiq-personalizations-for-questions
  epics:
  - users-ask-how-the-application-is-set-up
  stories:
  - administrator-asks-who-sees-what-and-what-a-page-shows
implemented-by:
  functions:
  - backend/veloiq_framework/personalization_console/describe_veloiq_personalizations.py::describe_dashboard_cells
  - backend/veloiq_framework/personalization_console/describe_veloiq_personalizations.py::describe_named_queries
  - backend/veloiq_framework/personalization_console/describe_veloiq_personalizations.py::describe_role_access_policies
  - backend/veloiq_framework/personalization_console/describe_veloiq_personalizations.py::describe_saved_views
implementation-status: implemented
implemented-in-version: unreleased
---
# features/describe-veloiq-elements-for-questions Specification

## Purpose

Say what VeloIQ's own elements do, so that a question in the Personalization Console can be answered.

## Requirements

### Requirement: Details of dashboard cells and saved views
VeloIQ SHALL give as details of a dashboard cell and of a saved view the resource, the view type and the columns, filters, sorting, grouping and chart settings it keeps.

#### Scenario: Filtered view
- **WHEN** a saved view filters by status
- **THEN** its details hold that filter

### Requirement: Details of named queries
VeloIQ SHALL give as details of a named query its label, its description, its model and the fields, filters and ordering it is defined with, and no row it returns.

#### Scenario: Declared query
- **WHEN** a named query keeps only open orders
- **THEN** its details hold that condition

### Requirement: Details of role access policies
VeloIQ SHALL give as details of a role access policy entry the role, whether it is an allowlist or a blocklist, the model or module and what it allows or blocks, and no user.

#### Scenario: Blocklist
- **WHEN** a role is blocked from a model
- **THEN** its details say the role is blocked and for which operations

### Requirement: Only for who may read
The details SHALL be given only for elements the user may read, and SHALL hold no credential and no row of data.

#### Scenario: Administrator only
- **WHEN** a user who is not an administrator asks about access
- **THEN** no role access policy detail is sent
