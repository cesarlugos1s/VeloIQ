---
name: register-personalization-element-providers
type: feature
capability: personalization-console
data-not-applicable: The rows are non-model data built when requested from the registered
  providers; no model is added or changed
created: '2026-12-25'
created-in-version: unreleased
last-changed: '2026-12-25'
last-changed-in-version: unreleased
origin:
  changes:
  - add-personalization-console
  epics:
  - administrators-see-and-grow-personalizations-in-one-console
  stories:
  - developer-registers-the-elements-of-an-extension
implemented-by:
  functions:
  - backend/veloiq_framework/personalization_console/filter_personalization_elements_by_access.py::list_readable_personalization_element_types
  - backend/veloiq_framework/personalization_console/personalization_element_scopes.py::scopes_of_element
  - backend/veloiq_framework/personalization_console/register_personalization_element_providers.py::collect_code_set_protection_badges
  - backend/veloiq_framework/personalization_console/register_personalization_element_providers.py::collect_personalization_element_providers
  classes:
  - backend/veloiq_framework/personalization_console/personalization_element_provider.py::PersonalizationElement
  - backend/veloiq_framework/personalization_console/personalization_element_provider.py::PersonalizationElementProvider
implementation-status: implemented
implemented-in-version: unreleased
---
# features/register-personalization-element-providers Specification

## Purpose

Let each installed package contribute its Personalization Element Types to the Personalization Console without the VeloIQ framework knowing that package.

```mermaid
flowchart LR
  M[Extension manifest] --> R[Provider registry]
  V[VeloIQ providers] --> R
  R --> F{Licence and read access}
  F --> D[Non-model data resources]
  D --> E[Explore view]
  D --> C[Coverage view]
  D --> P[Map view]
```

## Requirements

### Requirement: Provider declaration in the extension manifest
An extension package SHALL be able to declare Personalization Element Providers in its manifest, in `personalization_element_providers`. The VeloIQ framework SHALL declare its own providers the same way, and SHALL NOT import any extension package.

#### Scenario: Extension not installed
- **WHEN** an extension package is not installed
- **THEN** none of its Personalization Element Types appears anywhere in the Personalization Console

### Requirement: Content of a provider
A Personalization Element Provider SHALL declare its Personalization Element Type with: a unique key, a translated label, its lane (Behaviour, User Interface, Answers and data, or Access), the licensed module it belongs to, whether it is visible to administrators only, a function that lists the Personalization Elements, and optionally a function that returns the address of the page that creates one for a model, a module or the whole application.

#### Scenario: Provider without a creation page
- **WHEN** a provider returns no creation address for a model
- **THEN** the Personalization Console shows no add control for that Personalization Element Type on that model

### Requirement: Content of a Personalization Element
Each Personalization Element listed by a provider SHALL have a key, a name, a status, the models it is attached to, the modules it is attached to and the address that opens it. A Personalization Element attached to no model and no module belongs to the whole application.

#### Scenario: Element of several models
- **WHEN** a Personalization Element is attached to two models
- **THEN** it is listed on both models and counted once in the total of their module

### Requirement: Elements that are records of a model
A Personalization Element Provider SHALL be able to name the model whose records are its Personalization Elements. Choosing that model or its module SHALL list, count and answer questions from every Personalization Element of the type that the user may see, in addition to the models and modules each one is attached to. Naming the model SHALL NOT change which Personalization Elements belong to the whole application.

#### Scenario: Model that stores the elements
- **WHEN** a user chooses the model that stores a type's records, and a Personalization Element of that type is attached to another model
- **THEN** the Personalization Element is listed on both models

### Requirement: Elements of removed models or modules
The system SHALL list a Personalization Element attached to a model or a module that no longer exists under a group of the whole application named Needs attention.

#### Scenario: Model removed by a developer
- **WHEN** a developer removes a model that a Personalization Element names
- **THEN** the Personalization Element is listed under Needs attention

### Requirement: Failing provider
When a Personalization Element Provider fails, the system SHALL log the failure with `jm_log`, show that its Personalization Element Type could not be listed, and keep listing every other Personalization Element Type.

#### Scenario: One provider raises an error
- **WHEN** one provider raises an error while listing
- **THEN** the Personalization Console shows the other Personalization Element Types and a message for the failed one

### Requirement: Code-set protection badges
An extension package SHALL be able to declare the protections that developers set in code on a model, such as revision history, masked fields or tenant isolation, each with a translated label. The VeloIQ framework SHALL treat them as read-only information.

#### Scenario: Model with revision history
- **WHEN** an installed package declares revision history on a model
- **THEN** the Personalization Console shows that badge on the model, with no control to change it
