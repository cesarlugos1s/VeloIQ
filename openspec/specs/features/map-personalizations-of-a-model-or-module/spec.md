---
name: map-personalizations-of-a-model-or-module
type: feature
capability: personalization-console
data-not-applicable: The rows are non-model data built when requested from the registered
  providers; no model is added or changed
created: '2026-12-25'
created-in-version: unreleased
last-changed: '2026-12-26'
last-changed-in-version: unreleased
origin:
  changes:
  - add-personalization-console
  - group-personalization-element-types-by-module-group
  - show-the-personalization-map-in-the-explore-view
  epics:
  - administrators-see-and-grow-personalizations-in-one-console
  - administrators-browse-personalizations-by-module-group
  - users-see-the-map-beside-the-lists
  stories:
  - administrator-views-the-personalization-map
  - user-groups-element-types-by-module-group
  - user-opens-lists-from-the-map
implemented-by:
  functions:
  - backend/veloiq_framework/personalization_console/build_personalization_map.py::build_personalization_map
  components:
  - packages/ui/src/pages/personalization/PersonalizationConsolePage.tsx::PersonalizationConsolePage
  - packages/ui/src/pages/personalization/PersonalizationMapView.tsx::PersonalizationMapView
implementation-status: implemented
implemented-in-version: unreleased
---
# features/map-personalizations-of-a-model-or-module Specification

## Purpose

Show how one model or module is shaped, as a cause and effect chart.

## Requirements

### Requirement: Personalization map
The map SHALL draw the chosen model or module in the centre with the framework's cause and effect chart, with the element types on each side grouped as the feature group-personalization-element-types-by-module-group states.

#### Scenario: Opening the map
- **WHEN** a user chooses a model and opens the Map section
- **THEN** the model is in the centre with the module groups and their element types on both sides

### Requirement: Map section of the Explore view
The Explore view SHALL show the map in a foldable Map section above the module groups, for a chosen model or module, and SHALL not show the section for the whole application. The section SHALL open or stay folded as the user last left it and SHALL draw the map only when open. The console SHALL have no Map tab.

#### Scenario: Folded section
- **WHEN** a user chooses a model with the Map section folded
- **THEN** no map is requested

#### Scenario: Old link
- **WHEN** a user follows a link to the former Map view
- **THEN** the Explore view opens with the Map section open

### Requirement: An element type opens its list
A click on an element type node of the map SHALL open that type's list below and bring it into view. The map SHALL have no nodes for single elements.

#### Scenario: Clicking a type
- **WHEN** a user clicks Business Rules on the map
- **THEN** the Business Rules list opens and is scrolled into view
