**Status: approved on 2026-12-26. Built in VeloIQ and the extensions, which each have their own change.**

Phase 2 of 4 of the Personalization Console plan.

## Why

The Personalization Console shows each personalization as it is now. When one is changed or deleted by mistake, there is no record of what it was and no way to bring it back. This change adds its history and restore to the Personalization Console.

## What Changes

- A revision is kept at each save or deletion of an element.
- The Personalization Console lists revisions and restores one.

## Capabilities

### New Capabilities

None.
- `entity-definitions/PersonalizationRevision`: 

### Modified Capabilities

- `capabilities/personalization_console/personalization-console`: its requirement 'No own change of personalizations' is modified and it gains the feature `features/keep-history-and-roll-back-personalizations-in-the-personalization-console`.

## Impact

Each place that saves a personalization, in VeloIQ and the extensions, has to record a revision. The console stores an element on restore, so this change modifies its requirement 'No own change of personalizations'. History is free, in VeloIQ.
