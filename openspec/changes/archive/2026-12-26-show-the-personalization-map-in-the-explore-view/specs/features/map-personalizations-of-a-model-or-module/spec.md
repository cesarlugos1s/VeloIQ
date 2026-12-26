---
name: map-personalizations-of-a-model-or-module
type: features
stories:
- user-opens-lists-from-the-map
---
## Purpose

Show how one model or module is shaped, as a cause and effect chart.

## ADDED Requirements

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

## MODIFIED Requirements

### Requirement: Personalization map
The map SHALL draw the chosen model or module in the centre with the framework's cause and effect chart, with the element types on each side grouped as the feature group-personalization-element-types-by-module-group states.

#### Scenario: Opening the map
- **WHEN** a user chooses a model and opens the Map section
- **THEN** the model is in the centre with the module groups and their element types on both sides

## REMOVED Requirements

### Requirement: Individual elements
**Reason**: The lists below the map show the elements.
**Migration**: Click the element type on the map.

### Requirement: Large groups
**Reason**: The map no longer draws single elements.
**Migration**: The type's list pages its elements.
