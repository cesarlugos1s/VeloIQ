## Overview

The personalization map gives each node the colour of its module group.

## Components and interfaces

`build_personalization_map` sets the `color` value of each node, which the shared cause and effect chart already draws as the marker colour.

## Decisions

- Colours come from the framework's chart palette, so the map matches the other charts.
- A module group takes its colour from its position among all module groups the user may read, not only those on the map, so it does not change between models and modules. The colours repeat above ten module groups.
- The node of the chosen model or module is grey, because it belongs to no module group.
- Node shapes stay (hexagon for a module group, circle for an element type), so the two levels do not rely on colour.
