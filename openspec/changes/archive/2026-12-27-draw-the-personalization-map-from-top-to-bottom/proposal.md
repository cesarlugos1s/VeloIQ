## Why

The personalization map is drawn from left to right. The users asked to read it from top to bottom, with what changes the User Interface at the top.

## What Changes

- The personalization map is drawn from top to bottom: the User Interface element types at the top, then their module groups, the chosen model or module, the other module groups and the other element types.
- Element types are placed side by side, and the Map section scrolls sideways when the page is too narrow for them.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `features/group-personalization-element-types-by-module-group`: the levels of the map are placed from top to bottom.

## Impact

The backend builder of the personalization map and the page component that shows it. The shared cause and effect chart does not change.
