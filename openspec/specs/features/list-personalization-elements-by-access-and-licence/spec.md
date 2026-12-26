---
name: list-personalization-elements-by-access-and-licence
type: feature
capability: personalization-console
data-not-applicable: changes how the listing is collected; stores no data of its own
created: '2026-12-25'
created-in-version: unreleased
last-changed: '2026-12-26'
last-changed-in-version: unreleased
origin:
  changes:
  - add-personalization-console
  - collect-only-the-element-type-a-list-asks-for
  epics:
  - administrators-see-and-grow-personalizations-in-one-console
  - administrators-open-element-lists-quickly
  stories:
  - user-sees-only-personalizations-they-may-read
  - administrator-opens-one-element-type
implemented-by:
  functions:
  - backend/veloiq_framework/personalization_console/personalization_console_non_model_data_resources.py::_load_personalization_coverage_rows
  - backend/veloiq_framework/personalization_console/personalization_console_non_model_data_resources.py::_load_personalization_element_rows
implementation-status: implemented
implemented-in-version: unreleased
---
# features/list-personalization-elements-by-access-and-licence Specification

## Purpose

Serve the Personalization Elements as data that every view of the Personalization Console reads, already limited to what the user may see.

## Requirements

### Requirement: Personalization Elements as non-model data
The system SHALL serve the Personalization Elements as a read-only non-model data resource, with their name, Personalization Element Type, lane, models, modules and status, that can be searched, filtered, sorted and paged.

#### Scenario: Filter by model and type
- **WHEN** a view asks for the Personalization Elements of one model and one Personalization Element Type
- **THEN** only those Personalization Elements are returned, in pages

### Requirement: Coverage rows
The system SHALL serve a read-only non-model data resource with one row for each pair of model and Personalization Element Type, with the number of Personalization Elements as a number field, including the pairs with zero.

#### Scenario: Model without personalizations
- **WHEN** a model has no Personalization Element
- **THEN** it has one row for each Personalization Element Type with the number zero

### Requirement: Server-side limits
The system SHALL apply the business rule personalization-elements-follow-read-access-and-licence in the back end to every row and number it serves.

#### Scenario: Direct request
- **WHEN** a user requests the resource without using the page
- **THEN** the answer holds no more than the page shows that user

### Requirement: A list collects only its type
A list of one Personalization Element Type SHALL run only the provider of that type.

#### Scenario: Opening a group
- **WHEN** a user opens the group of a type
- **THEN** only the Personalization Elements of that type are collected
