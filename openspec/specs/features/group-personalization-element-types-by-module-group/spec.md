---
name: group-personalization-element-types-by-module-group
type: feature
capability: personalization-console
data-not-applicable: colors follow the declarations of the providers; nothing is stored
created: '2026-12-26'
created-in-version: unreleased
last-changed: '2026-12-26'
last-changed-in-version: unreleased
origin:
  changes:
  - group-personalization-element-types-by-module-group
  - show-the-personalization-map-in-the-explore-view
  - color-code-the-personalization-map-by-module-group
  epics:
  - administrators-browse-personalizations-by-module-group
  - users-see-the-map-beside-the-lists
  - users-read-the-personalization-map-at-a-glance
  stories:
  - user-groups-element-types-by-module-group
  - user-opens-lists-from-the-map
  - user-tells-module-groups-apart-on-the-map
implemented-by:
  functions:
  - backend/veloiq_framework/personalization_console/build_personalization_map.py::_colors_of_module_groups
  - backend/veloiq_framework/personalization_console/build_personalization_map.py::_spread_out_the_map
  - backend/veloiq_framework/personalization_console/build_personalization_map.py::build_personalization_map
  - backend/veloiq_framework/personalization_console/personalization_console_non_model_data_resources.py::build_personalization_console_non_model_data_resources
  - backend/veloiq_framework/personalization_console/veloiq_personalization_element_providers.py::PAGES_AND_NAVIGATION_GROUP
  components:
  - packages/ui/src/pages/personalization/PersonalizationElementGroups.tsx::PersonalizationElementGroups
implementation-status: implemented
implemented-in-version: unreleased
---
# features/group-personalization-element-types-by-module-group Specification

## Purpose

Let a user of the Personalization Console see the element types grouped by the licence module group of the package that provides them.

## Requirements

### Requirement: Grouped by module group
The Explore tab of the Personalization Console SHALL group element types by the licence module group of the module that provides each, with the name its package gives that group, and SHALL put VeloIQ's own types, which need no licence, under Data and Access (Named queries, Role access policies) or Pages and Navigation (Dashboard cells, Global search, Saved views, Banners, Help pages, Portals). A group with no element type to show SHALL not be shown. There SHALL be no choice of grouping.

#### Scenario: Exact groups
- **WHEN** Advanced Development and Integration Hub are installed
- **THEN** Business Rules, Webhooks and Integration flows are each in their own package's group

### Requirement: Two levels on each side of the map
The map SHALL have two levels on each side of the chosen model or module: next to the centre one node for each module group with the number of its elements on that side, and beyond it one node for each of its element types with that type's count. Element types of the User Interface kind SHALL be on the right and all others on the left; a module group with types of both SHALL appear on both sides.

#### Scenario: Counts
- **WHEN** a model has two Actions and one Exception Definition
- **THEN** the left side shows Exception Management (3), then Actions (2) and Exception Definitions (1)

#### Scenario: Group on both sides
- **WHEN** a module group provides Journeys and Page Configurations
- **THEN** it appears on the left with Journeys and on the right with Page Configurations

### Requirement: Only what differs in the lists
The element lists of the Explore tab SHALL not show a Type, Lane or Module group column, since each list holds one element type and its group is the heading above it.

#### Scenario: Reading a list
- **WHEN** a user opens the Actions group
- **THEN** its table shows the name, models, modules and status, and no Type, Lane or Module group column

### Requirement: No empty types on the map
The map SHALL not show an element type that has no element for the chosen model or module, and SHALL not show a module group left with none.

#### Scenario: Model without mechanisms
- **WHEN** a model has Actions and no Mechanism
- **THEN** the map shows Actions and no Mechanisms node

### Requirement: Readable spacing on the map
The map SHALL give each node its own room, so that no two nodes are drawn over each other: the chart SHALL grow taller with the number of element types, and long names SHALL wrap.

#### Scenario: Opening a type with many elements
- **WHEN** a model has an element type with nine elements, among many types
- **THEN** the map shows one node for that type with its count, and no node covers another

### Requirement: One color for each module group on the map
The map SHALL draw each module group node in the color of its module group, taken from the framework's chart palette, and each element type node in the color of its module group. A module group SHALL have the same color on both sides of the map and for every chosen model or module. The node of the chosen model or module SHALL be in a neutral color.

#### Scenario: Element types match their module group
- **WHEN** a model has Actions and Exception Definitions of the module group Exception Management and Business Rules of another module group
- **THEN** the Exception Management, Actions and Exception Definitions nodes share one color and the Business Rules node has the color of its own module group

#### Scenario: Module group on both sides
- **WHEN** a module group provides Journeys and Page Configurations
- **THEN** its nodes on the left and on the right have the same color

#### Scenario: Another choice
- **WHEN** a user chooses another model that has elements of the same module group
- **THEN** that module group keeps its color
