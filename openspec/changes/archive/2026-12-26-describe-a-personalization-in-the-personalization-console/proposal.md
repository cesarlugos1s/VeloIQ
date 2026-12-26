**Status: proposed on 2026-12-26, not approved. Nothing is implemented.**

Phase 1 of 4 of the Personalization Console plan.

## Why

The Personalization Console lets an administrator add a personalization by choosing an element type and pressing Add. That assumes the administrator already knows which types exist, what each one does and which of them have to be combined to get the result they need. This change lets them state the need in their own words in the Personalization Console, which proposes the elements and drafts them for review.

For example, warning someone when a record breaks a limit takes two elements: an exception definition that finds the records and an action that sends the warning.

## What Changes

- A sentence box, Describe what you want, in the Personalization Console.
- A language model turns the sentence into a plan of elements, which the administrator reviews, changes and accepts.
- Each item is then drafted into its own page, in dependency order; saving it there is the approval.
- An incomplete plan is made known to its administrator, who continues it, keeps it as it is or rolls it back.
- Unfinished plans with nothing saved are deleted after 30 days.
- Rolling back deletes elements from the console, so this change modifies its requirement 'No own change of personalizations'.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `capabilities/personalization_console/personalization-console`: gains the feature `features/describe-a-personalization-in-the-personalization-console`.
- `capabilities/personalization-console`: 

## Impact

VeloIQ gets the box and two contracts (language model connection, drafting per element type). VeloIQ has no language model client today, so the connection comes from Advanced Development or IQVigilant. Advanced Development and IQVigilant need their own changes to draft their types.
