# Development standard for view types

Follow this when adding or changing a view type. Every list of view types, in the backend and the frontend, comes from one catalog
file. Adding a view type means adding one entry there, wiring it to the shared view controls, and checking each selector that
offers it.

UI paths below are relative to `packages/ui/src/components/DynamicResource/`.

## The single source of truth

- **The catalog is `backend/veloiq_framework/view_types.json`.** The Python backend reads it through
  `veloiq_framework.view_types`. The UI package reads the same file through `utils/viewTypeCatalog.ts`.
- **Never write a list of view type tokens anywhere else.** This applies to the framework, extension packages and host apps. If you
  need a list, call one of the catalog functions below.
- **Every entry has:** `token`, `label` (the msgid), `aliases` (other spellings configurations accept), `offeredIn` (the selectors
  that offer it) and, when the model's fields decide it, `requires`.
- **Entry order is the order of every dropdown.** Place the new entry where users should see it.

## When a new view type is added

1. **Add one entry to `view_types.json`.**
    - `offeredIn` lists the selectors that offer it: `list-page`, `relation-show`, `relation-edit`, `kanban-column`,
      `default-setting` (the default view type settings in System Configuration). The context `configuration`, which stands for
      every entry, is implicit. A view type that users should not switch to for now gets `"offeredIn": []`.
    - `requires` is one of `image-source`, `number-field`, `date-field`, `split-field`. A view type that depends on the model's
      fields must declare it, so the dropdown shows it only for models and named queries where it applies. For a new kind of
      requirement, add the rule to `modelMeetsRequirement` in `utils/applicableViewTypes.ts`, and add the name to
      `ViewTypeFieldRequirement` in `utils/viewTypeCatalog.ts`.
    - Add the label to `messages.po` in English and Spanish.
2. **Check every selector that must now offer it.** Do not add the token to a selector by hand. If a selector does not show it, fix
   the catalog entry or the selector's call, never the selector's list.
    - The temporary view type selector of list pages.
    - The temporary view type selector of related models on show and edit pages.
    - The view type selector of the kanban view.
    - The view type of dashboard cells.
    - The default view type options in System Configuration.
    - When the Advanced Development extension is enabled: its Page Configuration Tool, Template Builder and Portal Builder pages.
3. **Give it the standard view configuration UI.** Filters, advanced filter, sort, field sequence, field summarization functions,
   Analyze section settings and any other view configuration use the shared reusable configuration UI elements and their logic,
   for every control that applies to the new view type.
    - Declare what the view type supports in `viewState/viewTypeCapabilities.ts`. The shared controls render only what is declared.
    - Keep the view's settings in the shared view state of its page block. Do not keep private component state for settings the
      shared state already holds.
    - Do not build a view-specific copy of a shared control. If a shared control cannot do what the view needs, extend it.
4. **Wire the rendering.** Render the new token in the list page and in the relation blocks, and update the hand-written type unions
   in `types.ts` (`RelationViewType`, `listViewType`). Where the backend renders the view type as HTML, handle it in
   `resolve_dashboard_view_type`.
5. **Test.** Run the UI tests and `backend/tests/test_view_types_catalog.py`. Add a test for any new requirement rule. Rebuild
   `packages/ui/dist`.
6. **Release.** The PyPI and npm packages are published in lockstep, because extensions read the catalog from both.

## The shared functions that must be reused

| Need | Use |
| --- | --- |
| The applicable view types for a model or named query in a selector | `getSelectableViewTypes(context, model)` |
| The view types a configuration tool can assign, without a model | `getViewTypesForContext("configuration")` |
| Every known token | `getAllViewTypes()` |
| The translated label of a token | `getViewTypeLabel(token)` or `buildViewTypeLabels()` |
| The token behind a stored spelling | `resolveViewTypeToken(raw)` |
| One view type applies to a model? | `isViewTypeApplicable(token, model)` |
| Python: tokens of a selector or setting | `get_view_types_for_context(context)` |
| Python: token behind a spelling | `resolve_view_type_token(raw)` |

All the UI functions are exported from `@juicemantics/veloiq-ui`, so extension pages import them from there.

## What not to do with view types

- Do not copy a list of view types into a component, a setting, a validator, a template or a test fixture.
- Do not derive a view type from field names.
- Do not give a selector a label of its own for a view type. The label comes from the catalog.
- Non-model data reuses the existing view types used for model data, and only adds new data sources to them, so it shares their
  single implementation.
- Any new generic view type has one shared implementation, built on what React and AntD already provide, whose behavior can change
  in one place without changing every page that uses it.
