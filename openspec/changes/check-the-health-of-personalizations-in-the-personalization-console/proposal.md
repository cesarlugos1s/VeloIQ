**Status: proposed on 2026-12-26, not approved. Nothing is implemented.**

Phase 2 of 4 of the Personalization Console plan.

## Why

The Personalization Console lists what was personalized, but not whether it works. A personalization can name a model or field that no longer exists, lack a part it needs, or never run, and nothing reports it. This change makes the Personalization Console show those problems.

## What Changes

- A Health view in the Personalization Console listing findings.
- Each element type reports its own findings.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `capabilities/personalization_console/personalization-console`: gains the feature `features/check-the-health-of-personalizations-in-the-personalization-console`.

## Impact

VeloIQ gets the view and a findings function on providers; extensions report their findings in their own changes.
