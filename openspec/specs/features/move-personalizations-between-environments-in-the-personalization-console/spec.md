---
name: move-personalizations-between-environments-in-the-personalization-console
type: feature
capability: personalization-console
data-not-applicable: the exported file holds the definitions the element types already
  store
created: '2026-12-26'
created-in-version: unreleased
last-changed: '2026-12-26'
last-changed-in-version: unreleased
origin:
  changes:
  - move-personalizations-between-environments-in-the-personalization-console
  epics:
  - administrators-carry-personalizations-to-production
  stories:
  - administrator-moves-personalizations-to-production
implemented-by:
  functions:
  - backend/veloiq_framework/personalization_console/manage_personalization_transfer.py::import_elements
  - backend/veloiq_framework/personalization_console/manage_personalization_transfer.py::list_exportable
  - backend/veloiq_framework/personalization_console/manage_personalization_transfer.py::preview_import
  components:
  - packages/ui/src/pages/personalization/PersonalizationTransferPanel.tsx::PersonalizationTransferPanel
implementation-status: implemented
implemented-in-version: unreleased
---
# features/move-personalizations-between-environments-in-the-personalization-console Specification

## Purpose

Export personalizations from the Personalization Console of one environment and import them into another.

## Requirements

### Requirement: Export from the Personalization Console
Administrators SHALL be able to export the personalizations of a model, a module or the whole application, chosen by element, into one file that holds no secret.

UI sample with example data; the text above decides:

<div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;font-size:.75rem"><b>Personalization Console › Move between environments</b><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">Export: module Recruitment, 14 elements</div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">Import preview: 11 new, 2 changed, 1 refused (missing field)</div><span style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;display:inline-block;padding:1px 8px">Export</span> <span style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;display:inline-block;padding:1px 8px">Import</span></div>

#### Scenario: Export a module
- **WHEN** an administrator exports a module
- **THEN** the file holds its chosen elements and names the element types it could not export

### Requirement: Preview before import
Before an import changes anything, the Personalization Console SHALL show for each element whether it will be added, changed or refused, and why.

#### Scenario: Missing model
- **WHEN** an element names a model the application does not have
- **THEN** it is shown as refused with that reason

### Requirement: Import through the element types
An import SHALL store each element with the same validation and permissions as its own page, only after confirmation, and SHALL report the result per element. An element that already exists SHALL be overwritten only when the administrator selects it in the preview.

#### Scenario: Partial failure
- **WHEN** one element fails to import
- **THEN** the others are imported and the failure is reported
