---
name: user-tells-module-groups-apart-on-the-map
type: story
epic: users-read-the-personalization-map-at-a-glance
change: color-code-the-personalization-map-by-module-group
created: '2026-12-26'
design:
- high-level-design
---
## User story

As a user of the Personalization Console, I want each module group and its element types in one colour, so that I see which element types belong together.

## Acceptance criteria

- Given a map with two module groups, when I look at it, then the two module groups have different colours and each element type node has the colour of its module group.
- Given a module group on both sides of the map, when I look at it, then both of its sides have the same colour.

## Specification elements this story changes

- features/group-personalization-element-types-by-module-group
