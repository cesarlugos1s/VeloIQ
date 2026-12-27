---
name: user-reads-the-user-interface-at-the-top-of-the-map
type: story
epic: users-read-the-personalization-map-from-top-to-bottom
change: draw-the-personalization-map-from-top-to-bottom
created: '2026-12-27'
design:
- high-level-design
---
## User story

As a user of the Personalization Console, I want the personalization map drawn from top to bottom with the User Interface at the top, so that I read first what changes the screens.

## Acceptance criteria

- Given a model with User Interface and other personalizations, when I open the Map section, then the User Interface element types are at the top, their module groups below them, then the model, then the other module groups and their element types.
- Given many element types, when I look at the map, then no node or name covers another.

## Specification elements this story changes

- features/group-personalization-element-types-by-module-group
