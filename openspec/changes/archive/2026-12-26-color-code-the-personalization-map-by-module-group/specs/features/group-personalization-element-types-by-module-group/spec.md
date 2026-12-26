---
name: group-personalization-element-types-by-module-group
type: features
capability: personalization-console
stories:
- user-tells-module-groups-apart-on-the-map
data-not-applicable: colors follow the declarations of the providers; nothing is stored
---
## Purpose

Let a user of the Personalization Console see the element types grouped by the licence module group of the package that provides them.

## ADDED Requirements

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
