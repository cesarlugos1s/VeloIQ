## Why

Every node of the personalization map has the same colour. A user has to follow the lines to see which element types belong to which module group.

## What Changes

- Each module group has its own colour on the personalization map.
- Each element type node, whose label shows its element count, has the colour of its module group.
- A module group keeps its colour on both sides of the map and for every chosen model or module.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `features/group-personalization-element-types-by-module-group`: the map colours nodes by module group.

## Impact

Only the backend builder of the personalization map changes. The map endpoint, the page and the shared cause and effect chart do not change.
