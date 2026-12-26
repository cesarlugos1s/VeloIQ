---
name: user-sees-only-personalizations-they-may-read
type: story
epic: administrators-see-and-grow-personalizations-in-one-console
change: add-personalization-console
created: '2026-12-25'
design:
- high-level-design
- low-level-design/personalization-element-provider-registry
---
## User story

As a user of the application, I want to browse personalizations limited to what I may read, so that I understand the application without seeing what is not for me.

## Acceptance criteria

- Given a model I may not read, when I open the console, then neither the model nor its elements appear.
- Given I am not an administrator, when I view a group, then I see no add button.

## Specification elements this story changes

- features/list-personalization-elements-by-access-and-licence
- business-rules/personalization-elements-follow-read-access-and-licence
