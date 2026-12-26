---
name: explore-personalizations-by-model-module-and-application
type: features
capability: personalization-console
stories:
- administrator-keeps-the-console-while-working-on-an-element
data-not-applicable: changes how the page behaves; uses no data of its own
---
## Purpose

Show, for a chosen model, module or the whole application, every Personalization Element grouped by lane and Personalization Element Type, each navigable.

## ADDED Requirements

### Requirement: Open and Edit in a new tab
Open and Edit of a Personalization Element, in its list and in the right panel, SHALL open the page in a new browser tab, so that the Personalization Console keeps the chosen model or module and its open groups.

#### Scenario: Open from a list
- **WHEN** a user presses Open on a Personalization Element
- **THEN** its page opens in a new tab and the Personalization Console stays as it was

### Requirement: Modules collapsed by default
The left panel SHALL show every module collapsed when the Personalization Console opens, except the module of a model the console was opened on.

#### Scenario: Opening the console
- **WHEN** a user opens the Personalization Console without choosing a model
- **THEN** the left panel lists the modules with none expanded
