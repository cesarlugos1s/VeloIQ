---
name: explore-personalizations-by-model-module-and-application
type: features
stories:
- user-groups-element-types-by-module-group
---
## Purpose

Show, for a chosen model, module or the whole application, every Personalization Element grouped by lane and Personalization Element Type, each navigable.

## RENAMED Requirements

- FROM: `### Requirement: Groups by lane and type`
- TO: `### Requirement: Groups by module group and type`

## MODIFIED Requirements

### Requirement: Groups by module group and type
For a chosen model, module or the whole application, the Explore view SHALL show each Personalization Element Type as a group with its count, under the module group of its package. A group SHALL open and fold, SHALL be folded each time the page loads, and SHALL load its list only when it is open.

#### Scenario: Choosing a model
- **WHEN** a user chooses a model
- **THEN** its element types are shown under their module groups, each with its count

#### Scenario: Folded group
- **WHEN** a group is folded
- **THEN** its number is shown and its list is not loaded

#### Scenario: Page loaded again
- **WHEN** a user opens a group and loads the page again
- **THEN** every group is folded
