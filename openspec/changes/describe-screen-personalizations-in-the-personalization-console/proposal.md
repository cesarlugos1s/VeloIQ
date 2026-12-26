**Status: proposed on 2026-12-26, not approved. Nothing is implemented.**

Phase 3 of 4 of the Personalization Console plan.

## Why

The Personalization Console's Describe what you want box does not draft Page Configurations, Page Configuration Templates, dashboard cells, saved views, help pages and Journey steps. This change adds them.

## What Changes

- Describe what you want in the Personalization Console drafts Page Configurations, Page Configuration Templates, dashboard cells, saved views, help pages and Journey steps.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `capabilities/personalization_console/personalization-console`: gains the feature `features/describe-a-personalization-in-the-personalization-console`.

## Impact

Each extension that owns one of these types needs its own change to draft it. Depends on the first phase of Describe what you want.
