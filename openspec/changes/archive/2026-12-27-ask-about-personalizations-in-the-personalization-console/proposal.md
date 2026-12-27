**Status: revised on 2026-12-27, awaiting approval. The chat version approved earlier that day is replaced.**

Phase 2 of 4 of the Personalization Console plan.

## Why

The Personalization Console lists what the application does with a model, grouped by element type. A user who wants a plain answer about that behaviour has to open the groups and read them one by one. This change lets the user ask in the console and read the answer there.

## What Changes

- A chosen model or module, and the whole application, have a question box, with the answer under it.
- Each element type can say what its elements do, and the answer is made from that too.
- The language model that Describe what you want already uses answers from the console's inventory.
- No Chat, Sentence or Deterministic Plan is created, and no chat is opened.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `capabilities/personalization_console/personalization-console`: gains the feature `features/ask-questions-about-personalizations-in-the-personalization-console`.

## Impact

VeloIQ adds the question box and the way a type gives details. IQVigilant already registers the language model; its change `describe-iqvigilant-personalizations-for-questions` gives the details of Exception Definitions and Actions, and the Advanced Development change `describe-advanced-development-personalizations-for-questions` those of its seven types. VeloIQ's own types and those of the other packages give none yet.
