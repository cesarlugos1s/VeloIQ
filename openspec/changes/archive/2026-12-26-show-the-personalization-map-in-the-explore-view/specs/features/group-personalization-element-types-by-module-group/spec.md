---
name: group-personalization-element-types-by-module-group
type: features
stories:
- user-opens-lists-from-the-map
---
## Purpose

Let a user of the Personalization Console see the element types grouped by the licence module group of the package that provides them.

## MODIFIED Requirements

### Requirement: Two levels on each side of the map
The map SHALL have two levels on each side of the chosen model or module: next to the centre one node for each module group with the number of its elements on that side, and beyond it one node for each of its element types with that type's count. Element types of the User Interface kind SHALL be on the right and all others on the left; a module group with types of both SHALL appear on both sides.

#### Scenario: Counts
- **WHEN** a model has two Actions and one Exception Definition
- **THEN** the left side shows Exception Management (3), then Actions (2) and Exception Definitions (1)

#### Scenario: Group on both sides
- **WHEN** a module group provides Journeys and Page Configurations
- **THEN** it appears on the left with Journeys and on the right with Page Configurations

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
