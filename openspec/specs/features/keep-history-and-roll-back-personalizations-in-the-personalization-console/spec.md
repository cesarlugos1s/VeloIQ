---
name: keep-history-and-roll-back-personalizations-in-the-personalization-console
type: feature
capability: personalization-console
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
  functions:
  - backend/veloiq_framework/access/store.py::_record_policy_revisions
  - backend/veloiq_framework/personalization_console/manage_personalization_history.py::list_elements_with_history
  - backend/veloiq_framework/personalization_console/manage_personalization_history.py::providers_with_history
  - backend/veloiq_framework/personalization_console/manage_personalization_history.py::restore_revision
  - backend/veloiq_framework/personalization_console/manage_personalization_plans.py::_mark_revision_as_drafted
  - backend/veloiq_framework/personalization_console/record_personalization_revisions.py::add_revisions
  - backend/veloiq_framework/personalization_console/record_veloiq_personalization_revisions.py::record_view_preference_changes
  components:
  - packages/ui/src/pages/personalization/PersonalizationHistory.tsx::PersonalizationHistoryModal
  - packages/ui/src/pages/personalization/PersonalizationHistory.tsx::PersonalizationHistoryPanel
implementation-status: implemented
implemented-in-version: unreleased
---
# features/keep-history-and-roll-back-personalizations-in-the-personalization-console Specification

## Purpose

Show in the Personalization Console how each personalization changed, and restore an earlier version.

## Requirements

### Requirement: Revisions of personalizations
When a personalization is created, changed or deleted in the application, the system SHALL keep a revision with its definition, the user, the time and whether it was drafted by a language model, and no secret. It SHALL keep the latest 50 revisions of each element, a number an administrator can change.

UI sample with example data; the text above decides:

<div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;font-size:.75rem"><b>Personalization Console › History of &#x27;Credit limit&#x27;</b><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">Today 10:02, Ana: condition changed</div><div style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0">Yesterday 16:40, Ana: created from a description</div><span style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;display:inline-block;padding:1px 8px">Compare</span> <span style="border:1px solid var(--md-default-fg-color--lighter);border-radius:6px;padding:8px;margin:6px 0;display:inline-block;padding:1px 8px">Restore</span></div>

Data: PersonalizationRevision.element_type_key, PersonalizationRevision.element_key, PersonalizationRevision.element_name, PersonalizationRevision.operation, PersonalizationRevision.definition_json, PersonalizationRevision.model_names_json, PersonalizationRevision.field_names_json, PersonalizationRevision.user_name, PersonalizationRevision.is_drafted_by_language_model, PersonalizationRevision.created_at

#### Scenario: Deletion
- **WHEN** an administrator deletes a rule
- **THEN** its last definition is kept as a revision

### Requirement: Part of the free console
History and restore SHALL be part of VeloIQ and need no license of their own. The history of an element type that needs a license SHALL follow that license.

#### Scenario: No extension installed
- **WHEN** no extension package is installed
- **THEN** history and restore work for VeloIQ's element types

### Requirement: History in the Personalization Console
Administrators SHALL be able to open the history of a Personalization Element, deleted ones included, and compare a revision with the current definition.

#### Scenario: Deleted element
- **WHEN** an element was deleted
- **THEN** it is still listed in the history of its model

### Requirement: Restore a revision
Restoring a revision SHALL ask for confirmation, apply the same validation as the element's own page, and be recorded as a new revision.

#### Scenario: Invalid now
- **WHEN** the revision names a removed field
- **THEN** the restore is refused with the reason
