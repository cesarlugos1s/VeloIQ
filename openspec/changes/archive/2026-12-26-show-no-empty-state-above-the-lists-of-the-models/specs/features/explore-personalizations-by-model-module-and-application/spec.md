---
name: explore-personalizations-by-model-module-and-application
type: features
capability: personalization-console
stories:
- administrator-reads-the-groups-of-a-module
data-not-applicable: changes how the page behaves; uses no data of its own
---
## Purpose

Show, for a chosen model, module or the whole application, every Personalization Element grouped by lane and Personalization Element Type, each navigable.

## ADDED Requirements

### Requirement: No empty state above the lists of the models
On a module, a group whose elements all belong to the models of the module SHALL show only the list "In its models", with no empty state above it.

#### Scenario: Elements only in the models
- **WHEN** a user opens, on a module, a group with elements of its models and none of its own
- **THEN** the group shows the list of the models and no empty state
