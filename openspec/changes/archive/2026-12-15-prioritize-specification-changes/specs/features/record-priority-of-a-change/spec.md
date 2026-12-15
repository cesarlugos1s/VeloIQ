---
name: record-priority-of-a-change
type: features
capability: prioritize-specification-changes
stories:
- author-sets-change-priority
data-not-applicable: priority is stored in the change metadata file; no stored data
---
## Purpose

Record, change and validate the Priority of a change with the documentation commands.

## ADDED Requirements

### Requirement: Record the Priority in the change metadata
The Priority of a change SHALL be recorded as `priority` in its `.openspec.yaml`, with one of the values `critical`, `high`, `medium`, `low` or `very-low`, keeping the rest of the metadata.

#### Scenario: Stored value
- **WHEN** a Priority is set on a change
- **THEN** `.openspec.yaml` holds `priority` with that value and keeps `created` and `affected_areas`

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
