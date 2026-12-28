## Why

A question about a whole application with thousands of Personalization Elements sends every name and detail to the language model. The request becomes larger than the language model accepts, and the question fails with a message about internet access.

## What Changes

- The inventory sent with a question has a configurable size limit.
- Over the limit, the details of the Personalization Element Types with the most text are left out, and the language model is told which.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `features/ask-questions-about-personalizations-in-the-personalization-console`: the inventory is kept within a size limit.

## Impact

VeloIQ only. Answers about the details of the left out Personalization Element Types are less precise for a whole application; choosing a model or a module sends less and keeps them.
