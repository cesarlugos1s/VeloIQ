---
name: explore-personalizations-by-model-module-and-application
type: features
capability: personalization-console
stories:
- administrator-loads-the-console-with-groups-folded
data-not-applicable: changes how the page behaves; uses no data of its own
---
## Purpose

Show, for a chosen model, module or the whole application, every Personalization Element grouped by lane and Personalization Element Type, each navigable.

## MODIFIED Requirements

### Requirement: Groups by lane and type
The centre SHALL group by lane and then by Personalization Element Type, using the label User Interface for that lane. A group SHALL open and fold, SHALL be folded each time the page loads, and SHALL load its list only when it is open.

#### Scenario: Folded group
- **WHEN** a group is folded
- **THEN** its number is shown and its list is not loaded

#### Scenario: Page loaded again
- **WHEN** a user opens a group and loads the page again
- **THEN** every group is folded
