## Overview

The console page of `packages/ui` and its map endpoint.

## Components and interfaces

- `PersonalizationConsolePage`: the three views as tabs; the chosen scope, view and open group are in the URL, so links can point to them.
- `PersonalizationScopePanel` (left), `PersonalizationElementGroups` (centre), `PersonalizationElementDetailPanel` (right), inside resizable `CollapsibleSidePanel`s.
- Each open group renders `DynamicList` on `veloiq_personalization_elements` with `filters[...]` for the scope and type.
- The Coverage view renders the crosstab view type on `veloiq_personalization_coverage`.
- `GET /api/veloiq/personalization-console/map`: the chart HTML built by `build_personalization_map.py` with `add_nodes_to_cause_effect_elements` and `plot_cause_effect_chart` (`navigate_on_click=True`). Expanding a type requests the chart again with that type expanded.
- The maximum of element nodes of a type is a configuration setting, not a constant.
- The Explore dialog of the record page gets the link to the console.

## Decisions

- Texts go through `_()` with entries in the `.po` files and the JSON catalogs, without duplicates.
- Nothing is loaded from the internet.
