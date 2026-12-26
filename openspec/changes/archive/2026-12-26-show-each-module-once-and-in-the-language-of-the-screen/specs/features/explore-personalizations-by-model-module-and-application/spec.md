---
name: explore-personalizations-by-model-module-and-application
type: features
capability: personalization-console
stories:
- administrator-reads-module-names-once
data-not-applicable: changes how the page behaves; uses no data of its own
---
## Purpose

Show, for a chosen model, module or the whole application, every Personalization Element grouped by lane and Personalization Element Type, each navigable.

## ADDED Requirements

### Requirement: One entry per module name
Modules that share a folder name SHALL be shown as one entry with all their models, and the console SHALL show its texts in the language of the screen.

#### Scenario: Two packages, one name
- **WHEN** two installed packages have a module of the same folder name
- **THEN** the left panel lists it once
