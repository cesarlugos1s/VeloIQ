---
name: explore-personalizations-by-model-module-and-application
type: features
capability: personalization-console
stories:
- administrator-scans-the-element-types
data-not-applicable: changes how the page behaves; uses no data of its own
---
## Purpose

Show, for a chosen model, module or the whole application, every Personalization Element grouped by lane and Personalization Element Type, each navigable.

## ADDED Requirements

### Requirement: Group cards in the color scheme
Each Personalization Element Type SHALL be shown as its own card, with its header band, title, border and shadow in the color scheme of the system configuration, in light and dark mode.

#### Scenario: Another color scheme
- **WHEN** the administrator changes the color scheme
- **THEN** the cards of the Personalization Element Types take its colors
