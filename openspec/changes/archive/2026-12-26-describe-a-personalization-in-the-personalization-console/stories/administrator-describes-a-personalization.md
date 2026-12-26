---
name: administrator-describes-a-personalization
type: story
epic: administrators-personalize-by-describing-it
change: describe-a-personalization-in-the-personalization-console
created: '2026-12-26'
design:
- high-level-design
- low-level-design/describe-a-personalization-in-the-personalization-console-design
---
## User story

As an administrator, I want to describe what I need in the Personalization Console, so that I get drafts without knowing the element types.

## Acceptance criteria

- When I write a sentence, then I see which elements would be created.
- When I open one, then its page shows the draft and saves nothing by itself.

## Specification elements this story changes

- capabilities/personalization_console/personalization-console
- features/describe-a-personalization-in-the-personalization-console
