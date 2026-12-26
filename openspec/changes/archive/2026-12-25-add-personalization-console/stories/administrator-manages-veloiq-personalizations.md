---
name: administrator-manages-veloiq-personalizations
type: story
epic: administrators-see-and-grow-personalizations-in-one-console
change: add-personalization-console
created: '2026-12-25'
design:
- high-level-design
- low-level-design/personalization-console-page
---
## User story

As an administrator, I want the personalizations of VeloIQ itself listed with the others, so that nothing configured without code is out of sight.

## Acceptance criteria

- Given an application without extensions, when I open the console, then I see its dashboard cells, search entries, saved views, named queries, banners, help pages, role access policies and portals.

## Specification elements this story changes

- features/register-veloiq-personalization-element-types
