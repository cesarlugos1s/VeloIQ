---
name: list-personalization-elements-by-access-and-licence
type: features
capability: personalization-console
stories:
- administrator-opens-one-element-type
data-not-applicable: changes how the listing is collected; stores no data of its own
---
## Purpose

Serve the Personalization Elements as data that every view of the Personalization Console reads, already limited to what the user may see.

## ADDED Requirements

### Requirement: A list collects only its type
A list of one Personalization Element Type SHALL run only the provider of that type.

#### Scenario: Opening a group
- **WHEN** a user opens the group of a type
- **THEN** only the Personalization Elements of that type are collected
