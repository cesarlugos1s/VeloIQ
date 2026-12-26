**Status: proposed only. Not to be implemented until the requester approves it.**

## Why

An application built with VeloIQ and its extension packages can be personalized without code in many ways, each on its own page. Nobody can see what a model or a module already has, or what it still lacks.

## What Changes

- A Personalization Console with three views: Explore (models, modules and the whole application), Coverage (a crosstab of models and Personalization Element Types) and Map (a cause and effect chart).
- A registry where each installed package declares its Personalization Element Types in its manifest.
- VeloIQ's own Personalization Element Types are registered.
- The shared collapsible side panel becomes optionally resizable.
- The crosstab view type gets two optional abilities: activating a cell, and a button in an empty cell.

## UI mockups

The UI samples are in the requirements of `capabilities/personalization-console` and of the Explore, add, coverage, map, record page link and crosstab features.

## Capabilities

### New Capabilities

- `capabilities/personalization-console`: One place to see and grow what was personalized without code in an application, by model, by module and for the whole application.
- `features/register-personalization-element-providers`: Let each installed package contribute its Personalization Element Types to the Personalization Console without the VeloIQ framework knowing that package.
- `features/list-personalization-elements-by-access-and-licence`: Serve the Personalization Elements as data that every view of the Personalization Console reads, already limited to what the user may see.
- `features/explore-personalizations-by-model-module-and-application`: Show, for a chosen model, module or the whole application, every Personalization Element grouped by lane and Personalization Element Type, each navigable.
- `features/add-personalizations-from-the-console`: Let an administrator start a new Personalization Element from where it is missing, using the configuration page that already creates it.
- `features/show-personalization-coverage-in-a-crosstab`: Show on one screen which models have which Personalization Element Types, and what is missing.
- `features/map-personalizations-of-a-model-or-module`: Show how one model or module is shaped, as a cause and effect chart.
- `features/open-the-console-from-a-record-page`: Reach the Personalization Console from the page where a user is working.
- `features/register-veloiq-personalization-element-types`: List in the Personalization Console what the VeloIQ framework itself lets an administrator personalize.
- `features/resize-collapsible-side-panels`: Let every tool page resize its side panels with one shared component.
- `features/drill-down-and-act-on-crosstab-cells`: Let any page that uses the standard crosstab view type react to its cells.
- `business-rules/personalization-elements-follow-read-access-and-licence`: A user learns nothing from the Personalization Console that the application would not already let them read.
- `business-rules/only-administrators-add-personalizations`: Keep the controls that change an application for administrators.

### Modified Capabilities

None.

## Impact

- VeloIQ framework back end: a new `personalization_console` package, one new attribute of the extension manifest and two non-model data resources.
- VeloIQ user interface package: the console page, a resizable option of the shared side panel, two options of the crosstab view type, a link in the Explore dialog. It has to be rebuilt, and host applications regenerated.
- Extension packages: nothing changes until each adds its own change. Advanced Development, IQVigilant, Integration Hub and Enterprise follow.

## Not covered

See "Out of scope" in the epic.
