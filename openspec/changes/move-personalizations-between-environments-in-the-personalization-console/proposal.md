**Status: proposed on 2026-12-26, not approved. Nothing is implemented.**

Phase 3 of 4 of the Personalization Console plan.

## Why

The Personalization Console shows the personalizations of one environment only. They are stored in different files and database rows, so taking tested ones to another environment means rebuilding them by hand. This change lets an administrator export them from the Personalization Console and import them elsewhere.

## What Changes

- Export of chosen personalizations to one file.
- Import with a preview of what will be added, changed or refused.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `capabilities/personalization_console/personalization-console`: its requirement 'No own change of personalizations' is modified and it gains the feature `features/move-personalizations-between-environments-in-the-personalization-console`.
- `capabilities/personalization-console`: 

## Impact

The Personalization Console stores elements on import, so this change modifies its requirement 'No own change of personalizations'. Extensions provide export and import for their types.
