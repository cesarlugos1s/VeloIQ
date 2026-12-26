---
name: list-personalization-elements-by-access-and-licence
type: features
capability: personalization-console
stories:
- user-sees-only-personalizations-they-may-read
data-not-applicable: The rows are non-model data built when requested from the registered
  providers; no model is added or changed
---
## Purpose

Serve the Personalization Elements as data that every view of the Personalization Console reads, already limited to what the user may see.

## ADDED Requirements

### Requirement: Personalization Elements as non-model data
The system SHALL serve the Personalization Elements as a read-only non-model data resource, with their name, Personalization Element Type, lane, models, modules and status, that can be searched, filtered, sorted and paged.

#### Scenario: Filter by model and type
- **WHEN** a view asks for the Personalization Elements of one model and one Personalization Element Type
- **THEN** only those Personalization Elements are returned, in pages

### Requirement: Coverage rows
The system SHALL serve a read-only non-model data resource with one row for each pair of model and Personalization Element Type, with the number of Personalization Elements as a number field, including the pairs with zero.

#### Scenario: Model without personalizations
- **WHEN** a model has no Personalization Element
- **THEN** it has one row for each Personalization Element Type with the number zero

### Requirement: Server-side limits
The system SHALL apply the business rule personalization-elements-follow-read-access-and-licence in the back end to every row and number it serves.

#### Scenario: Direct request
- **WHEN** a user requests the resource without using the page
- **THEN** the answer holds no more than the page shows that user
