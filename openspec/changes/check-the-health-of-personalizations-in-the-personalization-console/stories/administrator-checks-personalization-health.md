---
name: administrator-checks-personalization-health
type: story
epic: administrators-find-broken-or-idle-personalizations
change: check-the-health-of-personalizations-in-the-personalization-console
created: '2026-12-26'
design:
- high-level-design
- low-level-design/check-the-health-of-personalizations-in-the-personalization-console-design
---
## User story

As an administrator, I want the Personalization Console to list what is broken or idle, so that I fix it.

## Acceptance criteria

- When a rule names a removed field, then the Health view lists it.
- When I press Open, then the element's page opens in a new tab.

## Specification elements this story changes

- features/check-the-health-of-personalizations-in-the-personalization-console
