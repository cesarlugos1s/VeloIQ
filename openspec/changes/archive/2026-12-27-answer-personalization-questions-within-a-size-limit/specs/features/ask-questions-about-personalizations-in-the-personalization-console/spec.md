---
name: ask-questions-about-personalizations-in-the-personalization-console
type: features
capability: personalization-console
stories:
- user-asks-about-a-large-application
data-not-applicable: it reads what the console already lists and stores nothing of
  its own
---
## ADDED Requirements

### Requirement: Size of the inventory
The system SHALL keep the inventory it sends with a question within a configurable number of characters. Over that number, it SHALL leave out the details of one Personalization Element Type at a time, starting with the type whose details have the most text, until the inventory fits or no details are left. It SHALL keep the type, name and status of every Personalization Element, and SHALL tell the language model which types have no details because of the size, so that the answer can suggest choosing a model or a module.

#### Scenario: Large application
- **WHEN** the details of the whole application are over the number
- **THEN** the question is answered with every name, without the details of the largest types

#### Scenario: Small inventory
- **WHEN** the inventory is within the number
- **THEN** it is sent with all its details
