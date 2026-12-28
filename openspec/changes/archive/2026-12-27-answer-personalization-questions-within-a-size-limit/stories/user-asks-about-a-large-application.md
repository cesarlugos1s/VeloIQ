---
name: user-asks-about-a-large-application
type: story
epic: questions-fit-the-language-model
change: answer-personalization-questions-within-a-size-limit
created: '2026-12-27'
design:
- high-level-design
---
## User story

As a user of the Personalization Console, I want to ask about a large application, so that I get an answer instead of a failure.

## Acceptance criteria

- Given more details than the size limit allows, when the user asks about the whole application, then an answer is shown.

## Specification elements this story changes

- features/ask-questions-about-personalizations-in-the-personalization-console
