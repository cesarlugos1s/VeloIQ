## Why

A question in the console cannot say who may see a model or what a dashboard cell, saved view or named query shows.

The box that creates personalizations is named Describe what you want, which does not say what it produces.

## What Changes

- Dashboard cells, saved views, named queries and role access policies say what they do, for the questions of the console.
- The box is renamed to Describe the personalization to create.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `capabilities/personalization_console/personalization-console`: gains the feature `features/describe-veloiq-elements-for-questions`.

## Impact

Definitions, including filter values written in a view or cell, are sent to the language model when a user asks. The other VeloIQ types stay named only.
