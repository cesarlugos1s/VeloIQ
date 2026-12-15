---
name: record-priority-of-a-change
type: feature
capability: prioritize-specification-changes
data-not-applicable: priority is stored in the change metadata file; no stored data
created: '2026-12-15'
created-in-version: unreleased
last-changed: '2026-12-15'
last-changed-in-version: unreleased
origin:
  changes:
  - prioritize-specification-changes
  - rename-change-priority-key-for-openspec
  epics:
  - prioritize-changes-by-urgency
  - keep-openspec-metadata-warning-free
  stories:
  - author-sets-change-priority
  - author-change-metadata-passes-openspec-validation
implemented-by:
  functions:
  - backend/veloiq_framework/cli/docs.py::create_change
  - backend/veloiq_framework/cli/docs.py::set_change_priority
  - backend/veloiq_framework/documentation_workflow/record_priority_of_a_change.py::check_priority_value
  - backend/veloiq_framework/documentation_workflow/record_priority_of_a_change.py::find_pending_or_archived_change_folder
  - backend/veloiq_framework/documentation_workflow/record_priority_of_a_change.py::record_priority_of_change
  - backend/veloiq_framework/documentation_workflow/record_priority_of_a_change.py::recorded_priority_of_change
  - backend/veloiq_framework/documentation_workflow/validate_documentation_change.py::_priority_problems
implementation-status: implemented
implemented-in-version: unreleased
---
# features/record-priority-of-a-change Specification

## Purpose

Record, change and validate the Priority of a change with the documentation commands.

## Requirements

### Requirement: Record the Priority in the change metadata
The Priority of a change SHALL be recorded as `x-priority` in its `.openspec.yaml`, with one of the values `critical`, `high`, `medium`, `low` or `very-low`, keeping the rest of the metadata. The `x-` prefix is the one OpenSpec reserves for tool-specific keys, so that validation raises no warning. A change that records the earlier key `priority` SHALL be read with that Priority, and writing a Priority SHALL replace that key with `x-priority`.

#### Scenario: Stored value
- **WHEN** a Priority is set on a change
- **THEN** `.openspec.yaml` holds `x-priority` with that value and keeps `created` and `affected_areas`

#### Scenario: Change recorded with the earlier key
- **WHEN** a change holds `priority: low` and its Priority is read
- **THEN** its Priority is low and OpenSpec validation is not affected

### Requirement: Set the Priority when creating a change
`veloiq docs change new` SHALL accept `--priority`. When it is omitted, the change SHALL be created with Priority high.

#### Scenario: New change without Priority
- **WHEN** an author runs `veloiq docs change new <name>`
- **THEN** the change records Priority high

#### Scenario: New change with Priority
- **WHEN** an author runs `veloiq docs change new <name> --priority critical`
- **THEN** the change records Priority critical

### Requirement: Set the Priority of an existing change
`veloiq docs change priority <change-name> <priority>` SHALL set or replace the Priority of a pending or archived change.

#### Scenario: Raise the Priority
- **WHEN** an author sets Priority high on a change that has Priority low
- **THEN** the change records Priority high

### Requirement: Refuse an unknown Priority
A documentation command SHALL refuse a Priority that is not one of the five and SHALL name the valid ones. Validation SHALL report an unknown `priority` value found in a change.

#### Scenario: Misspelled Priority
- **WHEN** an author sets Priority urgent
- **THEN** the command fails and lists critical, high, medium, low and very-low
