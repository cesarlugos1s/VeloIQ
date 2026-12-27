## Overview

The personalization map places its levels from top to bottom.

## Components and interfaces

`build_personalization_map` gives each node its position and returns the chart's minimum width with the chart. `PersonalizationMapView` gives the chart that width and scrolls sideways when the page is narrower.

## Decisions

- The builder places the nodes itself, so the `orientation` parameter of `add_nodes_to_cause_effect_elements` alone would not change the picture. It is set to "top to bottom" to match.
- Each element type has its own column, and a module group sits in the middle of the columns of its element types.
- The element types of one side share a height, long names wrap, and the distance between two levels follows the number of lines of the names between them, so that the map needs little height.
