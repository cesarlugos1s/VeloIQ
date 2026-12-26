---
name: PersonalizationRevision
type: entity-definition
created: '2026-12-26'
created-in-version: unreleased
last-changed: '2026-12-26'
last-changed-in-version: unreleased
origin:
  changes:
  - keep-history-and-roll-back-in-the-personalization-console
  epics:
  - administrators-undo-a-personalization
  stories:
  - administrator-restores-a-personalization
implemented-by:
  classes:
  - backend/veloiq_framework/personalization_console/personalization_revision_models.py::PersonalizationRevision
implementation-status: implemented
implemented-in-version: unreleased
---
# entity-definitions/PersonalizationRevision Specification

## Purpose

One state of a Personalization Element, kept so that it can be compared and restored.

## Requirements

### Requirement: Entity definition
The system SHALL keep PersonalizationRevision with the fields and relations defined in definition.md.

#### Scenario: Entity is stored
- **WHEN** a PersonalizationRevision is saved
- **THEN** it has the fields and relations of its definition
