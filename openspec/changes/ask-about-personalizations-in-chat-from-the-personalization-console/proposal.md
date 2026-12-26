**Status: proposed on 2026-12-26, not approved. Nothing is implemented.**

Phase 2 of 4 of the Personalization Console plan.

## Why

The Personalization Console lists what the application does with a model, grouped by element type. A user who wants a plain answer about that behaviour has to find the model and read the elements one by one. This change offers the console's inventory to the chat, so the user can ask.

## What Changes

- The Personalization Console inventory is offered as a read-only API tool.
- A link in the console opens the chat for the chosen model.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `capabilities/personalization_console/personalization-console`: gains the feature `features/ask-about-personalizations-of-the-personalization-console-in-chat`.

## Impact

VeloIQ gets the read-only endpoint; IQVigilant, which has the chat and the API tools, needs its own change to register and enable it.
