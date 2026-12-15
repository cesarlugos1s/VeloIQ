---
name: record-priority-of-a-change
type: features
stories:
- author-change-metadata-passes-openspec-validation
---
## Purpose

Record, change and validate the Priority of a change with the documentation commands.

## MODIFIED Requirements

### Requirement: Record the Priority in the change metadata
The Priority of a change SHALL be recorded as `x-priority` in its `.openspec.yaml`, with one of the values `critical`, `high`, `medium`, `low` or `very-low`, keeping the rest of the metadata. The `x-` prefix is the one OpenSpec reserves for tool-specific keys, so that validation raises no warning. A change that records the earlier key `priority` SHALL be read with that Priority, and writing a Priority SHALL replace that key with `x-priority`.

#### Scenario: Stored value
- **WHEN** a Priority is set on a change
- **THEN** `.openspec.yaml` holds `x-priority` with that value and keeps `created` and `affected_areas`

#### Scenario: Change recorded with the earlier key
- **WHEN** a change holds `priority: low` and its Priority is read
- **THEN** its Priority is low and OpenSpec validation is not affected
