---
name: register-personalization-element-providers
type: features
capability: personalization-console
stories:
- developer-registers-the-elements-of-an-extension
data-not-applicable: The rows are non-model data built when requested from the registered
  providers; no model is added or changed
---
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

## ADDED Requirements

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
