## Overview

```mermaid
flowchart LR
  subgraph Extension packages
    X[personalization_element_providers in the manifest]
  end
  subgraph VeloIQ framework
    R[Provider registry] --> N[Non-model data resources]
    N --> U[Personalization Console page]
  end
  X --> R
```

No model and no database table is added. The Personalization Elements are read from where each package already keeps them.

## Reuse of existing components

**The development standards are mandatory here: reuse the shared components, and do not write a second version of one.** The side panels follow the panel pattern of the extension packages' tool pages: resizable and collapsible on the left and on the right.

| Need | Reused |
| --- | --- |
| Left and right panels, collapsed column, remembered state | `CollapsibleSidePanel`, `CollapsedSpine`, `useRememberedFlag` |
| Resizing the panels | `CollapsibleSidePanel` with its new resizable option, built on `react-resizable-panels`, already a dependency. The drag handlers written inside single pages of extension packages are not copied |
| Page colours in light and dark mode | `TonedPage` with the seed `module:personalization_console` |
| Every list of Personalization Elements | the standard table view type (`DynamicList`), with `RowActionDef` row actions and URL filters |
| Coverage | the standard crosstab view type |
| Rows that are not models | non-model data resources |
| Map | the framework's cause and effect chart and `InlinePlotlyHtml` |
| Access and licence | `can_access`, `aggregate_license_pool` |

Moving the existing pages of extension packages to the resizable shared panel is not part of this change.

## Components and interfaces

- `veloiq_framework/personalization_console/`: the provider contract and registry, the non-model data resources, the map and VeloIQ's providers.
- `packages/ui`: the console page and the two generic additions.

## Decisions

- The registry lives in VeloIQ because extension packages never depend on each other.
- A Personalization Element attached to several models is shown only to a user who may read all of them, so nothing leaks through a shared element.
- The console never creates or deletes. It opens the configuration page that does.
- Coverage uses rows with zeros, so that empty rows and columns do not disappear from the crosstab.

## Open points

- A language model connection for later drafting: VeloIQ has no client of its own.
- Hiding buttons does not protect the configuration pages. The administrator checks of the business rule, journey and action modules and of the revision history endpoints are to be tested with a user who does not have the Admin role, and reported, before the extension changes are approved.
- To verify while building: several standard tables on one page keeping separate URL filters, and selecting a row to fill the right panel.

## UI samples

They are part of the requirements of the capability and features, so that they stay in the specification: the Explore views, the add buttons, the Coverage view and the Map view.
