---
name: group-personalization-element-types-by-module-group
type: features
capability: personalization-console
stories:
- user-reads-the-user-interface-at-the-top-of-the-map
data-not-applicable: only the placement of the map's nodes changes; nothing is stored
---
## Purpose

Let a user of the Personalization Console see the element types grouped by the licence module group of the package that provides them.

## MODIFIED Requirements

### Requirement: Two levels on each side of the map
The map SHALL be drawn from top to bottom with two levels above and two levels below the chosen model or module: next to the centre one node for each module group with the number of its elements on that side, and beyond it one node for each of its element types with that type's count. Element types of the User Interface kind and their module groups SHALL be above the centre and all others below it; a module group with types of both SHALL appear on both sides.

#### Scenario: Order of the levels
- **WHEN** a model has Saved views and Business Rules
- **THEN** from top to bottom the map shows Saved views, its module group, the model, the module group of Business Rules and Business Rules

#### Scenario: Counts
- **WHEN** a model has two Actions and one Exception Definition
- **THEN** below the model the map shows Exception Management (3), and below it Actions (2) and Exception Definitions (1)

#### Scenario: Group on both sides
- **WHEN** a module group provides Journeys and Page Configurations
- **THEN** it appears below the model with Journeys and above it with Page Configurations

### Requirement: Readable spacing on the map
The map SHALL give each node its own room, so that no two nodes or names are drawn over each other: the chart SHALL grow wider with the number of element types, the Map section SHALL scroll sideways when the page is narrower than the chart, and long names SHALL wrap.

#### Scenario: Many element types on a narrow page
- **WHEN** a model has more element types on one side than fit across the page
- **THEN** the Map section scrolls sideways and no node covers another

#### Scenario: Opening a type with many elements
- **WHEN** a model has an element type with nine elements, among many types
- **THEN** the map shows one node for that type with its count, and no node covers another
