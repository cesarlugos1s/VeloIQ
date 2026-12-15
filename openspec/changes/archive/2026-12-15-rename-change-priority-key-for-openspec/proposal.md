## Why

OpenSpec warns on every change whose `.openspec.yaml` has an unknown key, and `priority` is not one of its keys. It accepts tool-specific keys that start with `x-`, so the Priority must be recorded as `x-priority` to keep validation free of warnings.

## What Changes

- The Priority of a change is recorded as `x-priority`; the earlier `priority` key is still read, and replaced when the Priority is written.

## Capabilities

### New Capabilities

- none

### Modified Capabilities

- `features/record-priority-of-a-change`: the metadata key of the Priority is `x-priority`.

## Impact

`record_priority_of_a_change.py`, change validation, the kanban board and their tests.
